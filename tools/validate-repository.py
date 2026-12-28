#!/usr/bin/env python3
"""Check local Markdown destinations, duplicate YAML keys and obvious credential patterns."""
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote, urlsplit
import yaml

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE = {'.git', '.private', '.state', '__pycache__', 'dist', '.venv'}
errors = []
links = 0
yamls = 0
files = []

def no_code(text):
    return re.sub(r'(?m)^[ ]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ ]{0,3}\1[ \t]*$', '', text, flags=re.S)

def anchors(text):
    result = set(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)', text))
    seen = {}
    for heading in re.findall(r'^#{1,6}\s+(.*?)\s*#*$', no_code(text), re.M):
        heading = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', heading)
        heading = heading.replace('`', '').replace('*', '').replace('_', '')
        slug = ''.join(c for c in heading.lower() if c.isalnum() or c in ' -_').replace(' ', '-')
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        result.add(slug if n == 0 else f'{slug}-{n}')
    return result

class UniqueLoader(yaml.SafeLoader):
    pass

def construct(loader, node, deep=False):
    out = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in out:
            raise ValueError(f'duplicate YAML key: {key}')
        out[key] = loader.construct_object(value_node, deep=deep)
    return out
UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct)
patterns = [
    re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?' + r'PRIVATE KEY-----'),
    re.compile(r'\bAKIA[A-Z0-9]{16}\b'),
    re.compile(r'\bgh[pousr]_[A-Za-z0-9]{30,}\b'),
    re.compile(r'\bgithub_pat_[A-Za-z0-9_]{40,}\b'),
]
for p in sorted(ROOT.rglob('*')):
    if not p.is_file() or any(x in EXCLUDE for x in p.relative_to(ROOT).parts):
        continue
    files.append(p)
    if p.suffix in {'.key', '.pem', '.kubeconfig'}:
        errors.append(f'{p.relative_to(ROOT)}: forbidden private file type')
    try:
        text = p.read_text()
    except UnicodeDecodeError:
        errors.append(f'{p.relative_to(ROOT)}: unexpected binary in source tree')
        continue
    for pattern in patterns:
        if pattern.search(text):
            errors.append(f'{p.relative_to(ROOT)}: potential credential; inspect privately')
    if p.suffix in {'.yaml', '.yml'}:
        try:
            list(yaml.load_all(text, Loader=UniqueLoader))
            yamls += 1
        except Exception as exc:
            errors.append(f'{p.relative_to(ROOT)}: YAML error {exc}')
    if p.suffix != '.md':
        continue
    for target in re.findall(r'(?<!!)\[[^\]\n]*\]\(([^)\n]+)\)', no_code(text)):
        target = target.split(' "', 1)[0].strip('<>')
        u = urlsplit(target)
        if u.scheme or u.netloc:
            continue
        location = (p.parent / unquote(u.path)).resolve() if u.path else p
        if not location.is_relative_to(ROOT):
            errors.append(f'{p.relative_to(ROOT)}: link outside repository: {target}')
            continue
        if not location.exists():
            errors.append(f'{p.relative_to(ROOT)}: missing destination: {target}')
            continue
        if u.fragment and location.suffix == '.md':
            if unquote(u.fragment) not in anchors(location.read_text()):
                errors.append(f'{p.relative_to(ROOT)}: missing heading: {target}')
        links += 1
if errors:
    print('\n'.join(errors), file=sys.stderr)
    raise SystemExit(1)
print(f'PASS repository checks: {len(files)} source files, {yamls} YAML files, {links} local Markdown links')
print('Credential pattern review is limited; it is not a guarantee that every possible secret is detectable.')
