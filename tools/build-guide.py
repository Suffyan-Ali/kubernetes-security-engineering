#!/usr/bin/env python3
"""Build a self-contained HTML reader from the current maintained text sources."""
from pathlib import Path
import html
import re
import shutil
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {'.git', '.private', '.state', '__pycache__', 'dist', '.venv'}
if not shutil.which('pandoc'):
    raise SystemExit('Install pandoc first: sudo apt install -y pandoc')
paths = [p for p in sorted(ROOT.rglob('*')) if p.is_file()
         and not any(x in EXCLUDED for x in p.relative_to(ROOT).parts)]
paths.sort(key=lambda p: (p.name != 'README.md' or p.parent != ROOT, str(p.relative_to(ROOT))))

def file_id(path):
    return 'file-' + path.relative_to(ROOT).as_posix().encode().hex()

available = set(paths)
nav = []
sections = []
for p in paths:
    rel = p.relative_to(ROOT).as_posix()
    try:
        source = p.read_text()
    except UnicodeDecodeError:
        continue
    key = file_id(p)
    nav.append(f'<li><a href="#{key}">{html.escape(rel)}</a></li>')
    if p.suffix == '.md':
        output = subprocess.run(['pandoc', '--from=gfm', '--to=html5', '--id-prefix=' + key + '--'],
                                input=source, text=True, capture_output=True, check=True).stdout
        def rewrite_link(match):
            target = html.unescape(match.group(1))
            u = urlsplit(target)
            if u.scheme or u.netloc:
                return match.group(0)
            location = (p.parent / unquote(u.path)).resolve() if u.path else p
            if location.is_dir():
                location = location / 'README.md'
            if location in available:
                # Navigate to a file section; avoid renderer-dependent heading slugs.
                return 'href="#' + file_id(location) + '"'
            return match.group(0)
        output = re.sub(r'href="([^"]+)"', rewrite_link, output)
        # The reader is self-contained; omit remotely hosted badge images.
        output = re.sub(r'<img\b[^>]*src="https?://[^>]*>', '', output)
    else:
        output = '<pre><code>' + html.escape(source) + '</code></pre>'
    sections.append(f'<section id="{key}"><div class="file">{html.escape(rel)}</div>{output}</section>')
page = '''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kubernetes Security Engineering — Suffyan Ali</title>
<style>
:root{color-scheme:light;--nav:#102437;--ink:#15334a;--accent:#007d93}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:#f4f7fa;font:16px/1.65 system-ui,sans-serif}
header{background:var(--nav);color:white;padding:2rem 3rem}header p{max-width:75ch;color:#c7dce5}
nav{position:fixed;top:0;bottom:0;width:280px;overflow:auto;background:var(--nav);color:white;padding:1.3rem;font-size:12px}
nav h2{font-size:16px}nav ul{padding:0;list-style:none}nav a{color:#c7e5ee;overflow-wrap:anywhere}
main{margin-left:280px}article{max-width:1200px;margin:auto;padding:1.5rem}section{background:white;border:1px solid #dbe5ec;border-radius:8px;padding:2rem;margin-bottom:1.5rem;overflow-wrap:anywhere}
.file{font:13px ui-monospace,monospace;color:var(--accent);border-bottom:1px solid #dbe5ec;padding-bottom:.8rem}
h1,h2,h3{line-height:1.25;color:#122d43}header h1{color:white}a{color:#006f87}pre{background:#112638;color:#dceef5;padding:1rem;border-radius:6px;overflow:auto;font-size:13px;line-height:1.6}
code{font-family:ui-monospace,monospace}table{border-collapse:collapse;width:100%;display:block;overflow:auto;font-size:14px}th,td{border:1px solid #d8e3eb;padding:9px;text-align:left}th{background:#eaf1f6}
blockquote{border-left:4px solid var(--accent);padding-left:1rem;margin-left:0}section{scroll-margin-top:1rem}
@media(max-width:850px){nav{position:static;width:auto;max-height:260px}main{margin:0}header,section{padding:1.2rem}article{padding:.6rem}}
@media print{nav{display:none}main{margin:0}body{background:white}section{break-before:page;border:0;padding:0}pre{white-space:pre-wrap;color:black;background:#f2f2f2}a{color:inherit}}
</style></head><body><nav><h2>Source navigator</h2><ul>'''
page += ''.join(nav) + '''</ul></nav><main><header><h1>Kubernetes Security Engineering</h1>
<p>A self-contained reader generated from the maintained repository. Use browser search to find concepts or filenames. Code and configuration contents are included. Mermaid definitions are shown as source; GitHub renders the diagrams.</p></header><article>'''
page += ''.join(sections) + '</article></main></body></html>'
out = ROOT / 'dist' / 'kubernetes-security-engineering-guide.html'
out.parent.mkdir(exist_ok=True)
out.write_text(page)
print(f'Built {out.relative_to(ROOT)} from {len(sections)} source files ({out.stat().st_size:,} bytes)')
