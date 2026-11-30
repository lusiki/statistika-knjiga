"""Render V3 using the pinned V2 engine and approved PDF wrapper in isolation.

Usage: python scripts/render-edition-v3.py [--prepare-only] [--stage PATH]
"""
from pathlib import Path
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import tarfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT/'editions/v3'
spec = importlib.util.spec_from_file_location('edition_check', ROOT/'scripts/check-edition-v3.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def prepare(manifest, existing):
    scratch = (ROOT/'tmp').resolve()
    scratch.mkdir(exist_ok=True)
    commit = manifest['engine_commit']
    if existing:
        stage = existing.resolve()
        marker = stage/'.edition-v3-build'
        if not stage.is_relative_to(scratch) or not marker.is_file() or marker.read_text() != commit:
            raise ValueError('Stage must be a marked V3 build under project tmp with the pinned engine')
    else:
        stage = scratch/('edition-v3-'+uuid.uuid4().hex)
        stage.mkdir()
        proc = subprocess.Popen(['git','archive','--format=tar',commit],cwd=ROOT,stdout=subprocess.PIPE)
        omitted = {'docs','docs-kolegij','pdf','word','_freeze','node_modules','.git'}
        with tarfile.open(fileobj=proc.stdout,mode='r|') as archive:
            for member in archive:
                relative = Path(member.name)
                if relative.parts[0] in omitted or not member.isfile():
                    continue
                target = (stage/relative).resolve()
                if not target.is_relative_to(stage):
                    raise ValueError('Unsafe archive member')
                target.parent.mkdir(parents=True,exist_ok=True)
                with archive.extractfile(member) as source, target.open('wb') as dest:
                    shutil.copyfileobj(source,dest)
        if proc.wait():
            raise RuntimeError('Could not export pinned engine')
        (stage/'.edition-v3-build').write_text(commit)
    for folder in ('chapters','dodaci','scripts','tex','assessment'):
        shutil.copytree(EDITION/folder,stage/folder,dirs_exist_ok=True)
    shutil.copy2(EDITION/'references.bib',stage/'references.bib')
    # Reader-facing companion pages belong to this edition, independently of
    # the canonical website and its internal review records.
    for page in (EDITION/'web').glob('*.qmd'):
        shutil.copy2(page,stage/page.name)
    if (EDITION/'data').is_dir():
        shutil.copytree(EDITION/'data',stage/'data',dirs_exist_ok=True)
    subprocess.run(['python',str(stage/'scripts/build-solution-routes.py')],cwd=stage,check=True)
    return stage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-only',action='store_true')
    parser.add_argument('--stage',type=Path)
    args = parser.parse_args()
    checker.verify()
    manifest = json.loads((EDITION/'edition.json').read_text(encoding='utf-8'))
    stage = prepare(manifest,args.stage)
    print('EDITION_STAGE='+str(stage),flush=True)
    if args.prepare_only:
        return
    env = os.environ.copy()
    env['RENV_CONFIG_AUTOLOADER_ENABLED']='FALSE'
    if os.name == 'nt':
        for name in list(env):
            if name == 'LANG' or name.startswith('LC_'):
                env.pop(name)
    subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(stage/'scripts/render-book-pdf.ps1')],cwd=stage,env=env,check=True)
    fresh = stage/'pdf/Statistika.pdf'
    if not fresh.is_file() or not fresh.read_bytes().startswith(b'%PDF-'):
        raise RuntimeError('Approved wrapper did not produce a fresh PDF')
    checker.verify()
    output = ROOT/'pdf/Statistika-v3.pdf'
    shutil.copy2(fresh,output)
    print('EDITION_PDF='+str(output)+'\nSHA256='+checker.sha(output),flush=True)


if __name__ == '__main__':
    main()
