"""Exercise the V3 checker using disposable editions under the project's tmp/."""
from pathlib import Path
import importlib.util
import json
import sys
import tempfile
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
SPEC = importlib.util.spec_from_file_location(
    'edition_v3_checker', PROJECT_ROOT / 'scripts/check-edition-v3.py')
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)

CHAPTER = 'chapters/01-primjer.qmd'
READER_FILE = 'tex/colophon.tex'
BASE = '''## Pojam

Ovo je radni nacrt.

Ova procjena opisuje uzorak. Procjena iznosi 12. [@izvor]

Formula je $x=2$. Model se zove `model`.

```{r}
x <- 2
```

| Skupina | Opis |
| --- | --- |
| A | Primjer |

::: {#def-procjena}
**Procjena** je rezultat postupka.
:::

::: {.callout-greska}
Pronađite pogrešku u objašnjenju.
:::

[Dodatak](dodaci/primjer.qmd)

## Zadaci

Objasnite značenje procjene.
'''
REVISED = BASE.replace('Ova procjena opisuje uzorak.',
                       'Procjena opisuje uzorak.')
CLEANED = REVISED.replace('Ovo je radni nacrt.\n\n', '')


class EditionFixtures(unittest.TestCase):
    def setUp(self):
        scratch_parent = PROJECT_ROOT / 'tmp'
        scratch_parent.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(
            dir=scratch_parent, prefix='edition-v3-fixture-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.edition = self.root / 'editions/v3'
        self.parent = self.root / 'editions/v2'
        CHECKER.ROOT = self.root
        CHECKER.EDITION = self.edition
        CHECKER.PARENT = self.parent
        self.write(self.parent / CHAPTER, BASE)
        self.write(self.edition / CHAPTER, BASE)
        self.write(self.root / 'editions/v1' / CHAPTER, BASE)
        self.write(self.edition / READER_FILE, 'Objavljeno izdanje.\n')
        self.write(self.parent / 'support.txt', 'Zajednički podatak.\n')
        self.write(self.edition / 'support.txt', 'Zajednički podatak.\n')
        preserved = {}
        for edition in ('v1', 'v2'):
            name = 'editions/' + edition + '/' + CHAPTER
            path = self.root / name
            preserved[name] = {
                'sha256': CHECKER.sha(path),
                'text_sha256': CHECKER.text_sha(path),
            }
        self.json(self.edition / 'edition.json',
                  {'preserved_files': preserved})
        self.json(self.edition / 'changes.json', [])
        self.cleanup = {
            'changes': [],
            'reader_files_sha256': {
                READER_FILE: CHECKER.text_sha(self.edition / READER_FILE),
            },
        }
        self.save_cleanup()

    @staticmethod
    def write(path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8', newline='\n')

    def json(self, path, value):
        self.write(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

    def save_cleanup(self):
        self.json(self.edition / 'publication-cleanup.json', self.cleanup)

    def original_change(self, before, after):
        self.json(self.edition / 'changes.json', [
            {'file': CHAPTER, 'before': before, 'after': after},
        ])

    def cleanup_change(self, before, after, target=CHAPTER):
        self.cleanup['changes'] = [
            {'file': target, 'before': before, 'after': after},
        ]
        self.save_cleanup()

    def rejected(self, expected):
        with self.assertRaises(RuntimeError) as caught:
            CHECKER.verify()
        self.assertIn(expected, str(caught.exception))

    def record_publication_cleanup(self):
        self.original_change('Ova procjena opisuje uzorak.',
                             'Procjena opisuje uzorak.')
        self.cleanup_change('Ovo je radni nacrt.\n\n', '')
        self.write(self.edition / CHAPTER, CLEANED)

    def test_unchanged_edition_is_accepted(self):
        self.assertEqual(CHECKER.verify(), {
            'source_files': 1,
            'reviewed_edits': 0,
            'publication_cleanup_edits': 0,
            'preserved_files': 2,
        })

    def test_original_revision_invariants_reject_recorded_mutations(self):
        mutations = {
            'numbers': ('12.', '13.'),
            'citations and references': ('@izvor', '@drugi'),
            'code blocks': ('x <- 2', 'y <- 2'),
            'math': ('$x=2$', '$y=2$'),
            'headings': ('## Pojam', '## Drugi pojam'),
        }
        for label, (before, after) in mutations.items():
            with self.subTest(invariant=label):
                self.original_change(before, after)
                self.write(self.edition / CHAPTER, BASE.replace(before, after))
                self.rejected('prose revision changed ' + label)

    def test_recorded_cleanup_replays_after_original_revision(self):
        self.record_publication_cleanup()
        result = CHECKER.verify()
        self.assertEqual(result['reviewed_edits'], 1)
        self.assertEqual(result['publication_cleanup_edits'], 1)

    def test_unrecorded_final_prose_edit_is_rejected(self):
        self.record_publication_cleanup()
        self.write(self.edition / CHAPTER, CLEANED.replace(
            'Procjena opisuje uzorak.', 'Procjena opisuje populaciju.'))
        self.rejected('prose differs from reviewed ledgers')

    def test_cleanup_cannot_bypass_protected_chapter_content(self):
        mutations = {
            'code blocks': ('x <- 2', 'y <- 2'),
            'inline code': ('`model`', '`procjena`'),
            'citations and references': ('@izvor', '@drugi'),
            'math': ('$x=2$', '$y=2$'),
            'headings': ('## Pojam', '## Drugi pojam'),
            'block boundaries': ('::: {#def-procjena}', '::: {#def-rezultat}'),
            'table rows': ('| A | Primjer |', '| B | Primjer |'),
            'definitions': ('**Procjena** je rezultat postupka.',
                            '**Procjena** je opis postupka.'),
            'error exercises': ('Pronađite pogrešku u objašnjenju.',
                                'Pronađite pogrešku u zaključku.'),
            'assessed exercises': ('Objasnite značenje procjene.',
                                   'Objasnite značenje uzorka.'),
            'links': ('dodaci/primjer.qmd', 'dodaci/drugi.qmd'),
        }
        for label, (before, after) in mutations.items():
            with self.subTest(invariant=label):
                self.cleanup_change(before, after)
                self.write(self.edition / CHAPTER, BASE.replace(before, after))
                self.rejected('publication cleanup changed protected ' + label)

    def test_reader_checksum_mismatch_is_rejected(self):
        self.write(self.edition / READER_FILE, 'Naknadno izmijenjen kolofon.\n')
        self.rejected('Reader-facing file differs from reviewed cleanup: '
                      + READER_FILE)

    def test_reader_checksum_accepts_line_ending_only_changes(self):
        path = self.edition / READER_FILE
        path.write_bytes(path.read_bytes().replace(b'\n', b'\r\n'))
        CHECKER.verify()

    def test_unknown_cleanup_target_is_rejected(self):
        self.cleanup_change('Nacrt.', '', target='chapters/nepoznato.qmd')
        self.rejected('Unknown cleanup target: chapters/nepoznato.qmd')

    def test_cleanup_excerpt_must_be_present_and_unambiguous(self):
        for before in ('Nepostojeći tekst.', 'procjena', ''):
            with self.subTest(excerpt=before):
                self.cleanup_change(before, '')
                self.rejected('ambiguous or missing cleanup excerpt')

    def test_preserved_v1_and_v2_sources_cannot_change(self):
        for edition in ('v1', 'v2'):
            with self.subTest(edition=edition):
                path = self.root / 'editions' / edition / CHAPTER
                self.write(path, BASE.replace('12.', '13.'))
                self.rejected('Preserved file changed: editions/'
                              + edition + '/' + CHAPTER)
                self.write(path, BASE)

    def test_non_prose_overlay_cannot_change(self):
        self.write(self.edition / 'support.txt', 'Izmijenjen podatak.\n')
        self.rejected('Non-prose overlay changed: support.txt')


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(EditionFixtures)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        sys.exit(1)
    print('V3_FIXTURES_OK original invariants, cleanup replay, protected chapter '
          'content, reader checksums and preserved editions verified')
