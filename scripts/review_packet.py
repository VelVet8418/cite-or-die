"""Offline exchange for a sampled reading. No initial votes or original keys in the packet."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from .disagreement import check_selected, passages
else:
    from disagreement import check_selected, passages

PACKET = "cite-or-die/review-packet-v1"
RETURN = "cite-or-die/review-return-v1"
LIMIT = 4 * 1024 * 1024
MAX_ROWS = 500
MAX_SPANS = 500


def encode(value):
    # Arrays, integers and strings only in the digest input. Also used by the browser.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def make_packet(selected):
    """Use ordinal IDs. The fingerprint detects mismatched files, not reviewer identity."""
    if not 1 <= len(selected) <= MAX_ROWS:
        raise ValueError("a review packet needs 1 to 500 selected claims")
    batch = sha256(encode(list(selected))).hexdigest()
    items = []
    for i, (claim, excerpt, atoms) in enumerate(selected.values(), 1):
        source = [p["text"] for p in passages(excerpt)]
        parts = [a["text"] for a in atoms]
        if [a["id"] for a in atoms] != list(range(1, len(parts) + 1)):
            raise ValueError("expected consecutively numbered parts")
        if not all(1 <= len(group) <= MAX_SPANS for group in (source, parts)):
            raise ValueError("a row needs 1 to 500 passages and claim parts")
        if any(not isinstance(s, str) or not s.strip() for s in [claim, *parts, *source]):
            raise ValueError("empty text in review row")
        items.append(dict(id=i, claim=claim, parts=parts, passages=source))
    body = [[r["id"], r["claim"], r["parts"], r["passages"]] for r in items]
    fingerprint = sha256(encode([PACKET, batch, body])).hexdigest()
    obj = dict(format=PACKET, batch=batch, fingerprint=fingerprint, items=items)
    if len(encode(obj)) + 1 > LIMIT:
        raise ValueError("packet exceeds 4 MiB, use a smaller batch")
    return obj


def write_packet(path: Path, selected):
    if path.suffix.lower() != ".json":
        raise ValueError("--packet-out requires a new .json path")
    data = encode(make_packet(selected)) + b"\n"
    try:
        with path.open("xb") as stream:
            stream.write(data)
    except FileExistsError as exc:
        raise ValueError("packet already exists, use a new file") from exc


def _object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate fields in review return")
    return obj


def read_return(path: Path, selected):
    """Rebuild the selected tasks. Accept only decisions and validated local references."""
    with path.open("rb") as src:
        data = src.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("return exceeds 4 MiB")
    try:
        obj = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_object)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("expected a UTF-8 JSON review return") from exc
    if not isinstance(obj, dict) or set(obj) != {"format", "fingerprint", "items"} or obj["format"] != RETURN:
        raise ValueError("expected a review-return-v1 file")
    if obj["fingerprint"] != make_packet(selected)["fingerprint"]:
        raise ValueError("this return does not match the selected claims in order")
    items = obj["items"]
    if not isinstance(items, list) or len(items) != len(selected):
        raise ValueError("return must cover every selected claim exactly once")
    answers = []
    for i, (key, item) in enumerate(zip(selected, items), 1):
        if (not isinstance(item, dict) or set(item) != {"id", "label", "passages", "gap"}
                or type(item["id"]) is not int or item["id"] != i):
            raise ValueError(f"missing, reordered or invalid return row {i}")
        label, refs, gap = item["label"], item["passages"], item["gap"]
        if (label not in ("S", "I", "C") or not isinstance(refs, list)
                or any(type(n) is not int or n < 1 for n in refs)
                or (gap is not None and (type(gap) is not int or gap < 1))):
            raise ValueError(f"invalid decision in return row {i}")
        ref_text = ",".join(map(str, refs)) or "-"
        gap_text = "-" if gap is None else str(gap)
        answers.append(f"{key} {label} {ref_text} {gap_text}")
    return check_selected(selected, "\n".join(answers))
