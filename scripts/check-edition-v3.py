"""Check V3 against preserved V2, with an exact replay of reviewed prose edits."""
from pathlib import Path
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / 'editions/v3'
PARENT = ROOT / 'editions/v2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def signatures(text):
    """Check syntax and quantitative content independently of the edit ledger."""
    without_code = re.sub(r'(?ms)^```[^\n]*\n.*?^```\s*$', '', text)
    without_code = re.sub(r'`[^`\n]+`', '', without_code)
    return {
        'code blocks': re.findall(r'(?ms)^```[^\n]*\n.*?^```\s*$', text),
        'inline code': re.findall(r'`[^`\n]+`', text),
        'citations and references': re.findall(r'(?<!\w)@[\w-]+', text),
        'numbers': re.findall(r'\d+(?:[.,]\d+)*', text),
        'math': re.findall(r'\$\$.*?\$\$|(?<!\$)\$(?!\$)[^\n$]*\$', without_code, re.S),
        'headings': re.findall(r'(?m)^#{1,6} .*$', text),
        'block boundaries': re.findall(r'(?m)^:{3,}.*$', text),
        'table rows': [line for line in text.splitlines() if '|' in line and not line.lstrip().startswith('#|')],
        'definitions': re.findall(r'(?ms)^::: \{#def-.*?^:::\s*$', text),
        'error exercises': re.findall(r'(?ms)^::: \{\.callout-greska\}.*?^:::\s*$', text),
        'assessed exercises': re.findall(r'(?ms)^## Zadaci.*\Z', text),
        'links': re.findall(r'\]\([^)]*\)', text),
    }


def verify(check_pdf=False):
    manifest = json.loads((EDITION/'edition.json').read_text(encoding='utf-8'))
    errors = []
    for name, expected in manifest['preserved_files'].items():
        path = ROOT/name
        if not path.is_file() or sha(path) != expected['sha256']:
            if not path.is_file() or not expected.get('text_sha256') or text_sha(path) != expected['text_sha256']:
                errors.append('Preserved file changed: '+name)
    changes = json.loads((EDITION/'changes.json').read_text(encoding='utf-8'))
    names = sorted(p.relative_to(PARENT).as_posix() for p in PARENT.rglob('*.qmd'))
    for name in names:
        old = (PARENT/name).read_text(encoding='utf-8')
        new = (EDITION/name).read_text(encoding='utf-8')
        before, after = signatures(old), signatures(new)
        for label in before:
            if before[label] != after[label]:
                errors.append(f'{name}: changed {label}')
        replay = old
        for change in (c for c in changes if c['file'] == name):
            if replay.count(change['before']) != 1:
                errors.append(f'{name}: ambiguous or missing ledger excerpt')
                break
            replay = replay.replace(change['before'], change['after'], 1)
        if replay != new:
            errors.append(f'{name}: prose differs from reviewed ledger')
    for p in PARENT.rglob('*'):
        if not p.is_file():
            continue
        relative = p.relative_to(PARENT).as_posix()
        if relative.endswith('.qmd') or relative in {'README.md','edition.json','validation.json','tex/colophon.tex'}:
            continue
        other = EDITION/relative
        if not other.is_file() or text_sha(p) != text_sha(other):
            errors.append('Non-prose overlay changed: '+relative)
    if check_pdf:
        validation = json.loads((EDITION/'validation.json').read_text(encoding='utf-8'))
        if sha(ROOT/'pdf/Statistika-v3.pdf') != validation['pdf']['sha256']:
            errors.append('PDF differs from validated artifact')
        for name, expected in validation['source_content_sha256'].items():
            if text_sha(EDITION/name) != expected:
                errors.append('Source changed after PDF validation: '+name)
    if errors:
        raise RuntimeError('\n'.join(errors))
    return {'source_files': len(names), 'reviewed_edits': len(changes), 'preserved_files': len(manifest['preserved_files'])}


if __name__ == '__main__':
    try:
        result = verify('--pdf' in sys.argv)
    except (RuntimeError, OSError, ValueError) as exc:
        print(exc)
        sys.exit(1)
    print('EDITION_V3_OK '+json.dumps(result)+' code_numbers_math_citations_tables_definitions_exercises=preserved')
