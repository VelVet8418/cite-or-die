"""The release packager's one job that matters: refusing to ship an unscrubbed file.

Transcripts are the rawest artifact here and an upload cannot be taken back, so
the gate is tested rather than trusted. `unclean()` re-reads each file's actual
bytes; it does not trust that a directory-level scrub pass ran earlier.
"""
from bench.lib.release_logs import unclean


def _write(p, text):
    p.write_text(text, encoding="utf-8", newline="\n")
    return p


def test_a_clean_log_passes(tmp_path):
    p = _write(tmp_path / "a.stream.jsonl", '{"text":"fetched https://example.org/paper.pdf"}\n')
    assert unclean([p]) == []


def test_a_log_holding_a_project_slug_is_refused(tmp_path):
    p = _write(tmp_path / "b.stream.jsonl",
               r'{"description":"Reading ~\.claude\projects\C--Users-alice-Desktop------proj\x.json"}')
    assert unclean([p]) == [p]


def test_a_log_holding_a_windows_path_is_refused(tmp_path):
    p = _write(tmp_path / "c.stream.jsonl", '{"cwd":"C:\\\\Users\\\\alice\\\\Desktop\\\\proj"}')
    assert unclean([p]) == [p]


def test_a_log_holding_a_presigned_url_is_refused(tmp_path):
    p = _write(tmp_path / "d.stream.jsonl",
               '{"url":"https://s3.example.com/r.pdf?X-Amz-Signature=deadbeef&X-Amz-Expires=60"}')
    assert unclean([p]) == [p]


def test_an_undecodable_file_is_refused_not_skipped(tmp_path):
    """If its contents cannot be checked, it does not ship."""
    p = tmp_path / "e.stream.jsonl"
    p.write_bytes(b"\xff\xfe\x00broken")
    assert unclean([p]) == [p]


def test_only_the_dirty_files_come_back(tmp_path):
    good = _write(tmp_path / "ok.stream.jsonl", '{"text":"nothing personal here"}\n')
    bad = _write(tmp_path / "bad.stream.jsonl", '{"cwd":"D:/Users/bob/x"}')
    assert unclean([good, bad]) == [bad]
