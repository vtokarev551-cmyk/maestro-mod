#!/usr/bin/env python3
"""Apply the minimal MAESTRO MOD identity patch to a Telegram Android checkout."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
strings = root / "TMessagesProj/src/main/res/values/strings.xml"
if not strings.is_file():
    raise SystemExit(f"Telegram strings resource not found: {strings}")

text = strings.read_text(encoding="utf-8")
updated, count = re.subn(
    r'(<string\s+name="AppName"\s*>).*?(</string>)',
    r'\1MAESTRO MOD\2',
    text,
    count=1,
    flags=re.DOTALL,
)
if count != 1:
    raise SystemExit("Expected exactly one AppName resource; refusing an unsafe patch.")
strings.write_text(updated, encoding="utf-8")
print("Applied MAESTRO MOD app label.")
