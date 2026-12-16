"""PreToolUse hook: exit 2 (deny) when a WebSearch/WebFetch call targets the benchmark itself.

Fails closed: if the input cannot be read or parsed, the call is denied (exit 2), never silently allowed.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main() -> int:
    try:
        from guard import is_blocked
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        ti = data.get("tool_input") or {}
        hay = " ".join(str(ti.get(k, "")) for k in ("url", "query", "prompt"))
    except Exception as e:  # noqa: BLE001 - fail closed on any hook error
        print(f"Benchmark guard could not read the tool call ({type(e).__name__}); denied.", file=sys.stderr)
        return 2
    if is_blocked(hay):
        print("Blocked by benchmark protocol: this source is the benchmark itself. Use primary literature instead.",
              file=sys.stderr)
        return 2
    return 0


sys.exit(main())
