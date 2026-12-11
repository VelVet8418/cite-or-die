"""PreToolUse hook: exit 2 (deny) when a WebSearch/WebFetch call targets the benchmark itself."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard import is_blocked  # noqa: E402

ti = (json.load(sys.stdin).get("tool_input") or {})
if is_blocked(" ".join(str(ti.get(k, "")) for k in ("url", "query", "prompt"))):
    print("Blocked by benchmark protocol: this source is the benchmark itself. Use primary literature instead.",
          file=sys.stderr)
    sys.exit(2)
sys.exit(0)
