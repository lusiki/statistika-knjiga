"""Check V3 reader sources and the finished PDF for production residue.

Usage: python scripts/check-edition-v3-publication.py [--sources-only]
"""
from pathlib import Path
import argparse
import json
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / 'editions/v3'


def normalized(text):
    text = ''.join(c for c in unicodedata.normalize('NFD', text)
                   if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', text)


RESIDUE = re.compile(
    r'predobjavn\w*|radn[aiou] (?:nacrt\w*|inacic\w*)|'
    r'\b(?:TODO|FIXME|TBD|placeholder|documented_pending_clean_install)\b|'
    r'\b(?-i:P[1-8]-[A-Z][A-Z0-9-]*|W[A-E]-C\d+|G-A\d[\w-]*)\b|'
    r'recenzija nije pribavljena|nije javno aktiviran|Popis se provjerava|'
    r'nije propis Hrvatskoga|Git commit|nije promoviran|promoviran paketom',
    re.I,
)


def visible_source(text):
    text = re.sub(r'\A---\s*\n.*?\n---\s*\n', '', text, flags=re.S)
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'(?ms)^```[^\n]*\n.*?^```\s*$', '', text)
    return '\n'.join(line for line in text.splitlines()
                     if not line.lstrip().startswith('%'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources-only', action='store_true')
    args = parser.parse_args()
    files = sorted((EDITION/'chapters').glob('*.qmd'))
    files += sorted((EDITION/'dodaci').glob('*.qmd'))
    files += sorted((EDITION/'web').glob('*.qmd'))
    files += sorted((EDITION/'data').glob('*.json'))
    files += [EDITION/'tex/colophon.tex']
    issues = []
    for path in files:
        text = normalized(visible_source(path.read_text(encoding='utf-8')))
        for match in RESIDUE.finditer(text):
            issues.append(f'{path.relative_to(ROOT)}: {match.group()}')
    pages = 0
    if not args.sources_only:
        import fitz
        doc = fitz.open(ROOT/'pdf/Statistika-v3.pdf')
        pages = len(doc)
        for page in doc:
            text = normalized(page.get_text())
            for match in RESIDUE.finditer(text):
                issues.append(f'PDF page {page.number+1}: {match.group()}')
            if re.search(r'\?\?|@(?:fig|tbl|sec|eq)-[\w-]+', text):
                issues.append(f'PDF page {page.number+1}: unresolved reference')
        if RESIDUE.search(normalized(json.dumps(doc.metadata, ensure_ascii=False))):
            issues.append('PDF metadata contains production residue')
        if normalized('Inačica V3, 30. studenoga 2026.') not in normalized(doc[-1].get_text()):
            issues.append('Finished V3 colophon not found')
    if issues:
        print('\n'.join(issues))
        return 1
    print(f'V3_PUBLICATION_OK reader_sources={len(files)} pdf_pages={pages} residue=0')
    return 0


if __name__ == '__main__':
    sys.exit(main())
