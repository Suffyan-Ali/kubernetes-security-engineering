#!/usr/bin/env python3
"""Parse tracked Bash files and fenced Bash examples without executing them."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
files = 0
blocks = 0
for path in sorted(ROOT.rglob('*')):
    if not path.is_file() or any(part in {'.git', '.private', '.state', '__pycache__', 'dist'} for part in path.relative_to(ROOT).parts):
        continue
    try:
        text = path.read_text()
    except UnicodeDecodeError:
        continue
    if text.startswith('#!/usr/bin/env bash') or path.suffix == '.sh':
        subprocess.run(['bash', '-n', str(path)], check=True)
        files += 1
    if path.suffix == '.md':
        for code in re.findall(r'(?m)^[ ]{0,3}```bash[ \t]*\n(.*?)^[ ]{0,3}```[ \t]*$', text, flags=re.S):
            result = subprocess.run(['bash', '-n'], input=code, text=True, capture_output=True)
            if result.returncode:
                raise SystemExit(f'{path.relative_to(ROOT)}: {result.stderr}')
            blocks += 1
print(f'PASS Bash syntax: {files} scripts, {blocks} fenced examples')
