"""Check V3 by replaying its prose edits and authorised publication cleanup."""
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
    cleanup = json.loads((EDITION/'publication-cleanup.json').read_text(encoding='utf-8'))
    cleanup_changes = cleanup['changes']
    names = sorted(p.relative_to(PARENT).as_posix() for p in PARENT.rglob('*.qmd'))
    for name in names:
        old = (PARENT/name).read_text(encoding='utf-8')
        new = (EDITION/name).read_text(encoding='utf-8')
        replay = old
        for change in (c for c in changes if c['file'] == name):
            if replay.count(change['before']) != 1:
                errors.append(f'{name}: ambiguous or missing ledger excerpt')
                break
            replay = replay.replace(change['before'], change['after'], 1)
        # Preserve every original V3 invariant before applying the separately
        # reviewed cleanup. Exact replay below permits only recorded changes.
        before, after = signatures(old), signatures(replay)
        for label in before:
            if before[label] != after[label]:
                errors.append(f'{name}: prose revision changed {label}')
        for change in (c for c in cleanup_changes if c['file'] == name):
            if not change['before'] or replay.count(change['before']) != 1:
                errors.append(f'{name}: ambiguous or missing cleanup excerpt')
                break
            replay = replay.replace(change['before'], change['after'], 1)
        if replay != new:
            errors.append(f'{name}: prose differs from reviewed ledgers')
        if name.startswith('chapters/'):
            for label in ('code blocks', 'inline code', 'citations and references',
                          'math', 'headings', 'block boundaries', 'table rows',
                          'definitions', 'error exercises', 'assessed exercises', 'links'):
                if signatures(old)[label] != signatures(new)[label]:
                    errors.append(f'{name}: publication cleanup changed protected {label}')
    for change in cleanup_changes:
        if change['file'] not in names:
            errors.append('Unknown cleanup target: '+change['file'])
    for name, expected in cleanup['reader_files_sha256'].items():
        path = (EDITION/name).resolve()
        if not path.is_relative_to(EDITION.resolve()) or not path.is_file() or text_sha(path) != expected:
            errors.append('Reader-facing file differs from reviewed cleanup: '+name)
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
    return {'source_files': len(names), 'reviewed_edits': len(changes),
            'publication_cleanup_edits': len(cleanup_changes),
            'preserved_files': len(manifest['preserved_files'])}


if __name__ == '__main__':
    try:
        result = verify('--pdf' in sys.argv)
    except (RuntimeError, OSError, ValueError) as exc:
        print(exc)
        sys.exit(1)
    print('EDITION_V3_OK '+json.dumps(result)+' teaching_code_math_citations_tables_definitions_exercises=preserved')
