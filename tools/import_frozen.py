#!/usr/bin/env python3
"""Archive validated experiment snapshots without redistributing upstream files."""
import argparse
import hashlib
import re
import subprocess
from collections import Counter
from pathlib import Path
from shutil import copyfile

CODE = {'.py', '.cpp', '.c', '.sh', '.md', '.toml', '.yml', '.yaml'}
DATA = {'.json', '.txt', '.csv', '.tsv', '.jsonl', '.sha256'}
RAW = re.compile(r'^(?:ZL3b-n|(?:CD|FG|GC|IT|RF|VT)[0-9][a-z]+(?:-[a-z]+)?|.*(?:-full|_full)_?transcription)\.', re.I)
SECRET = re.compile(rb'gh[pousr]_[A-Za-z0-9]{22,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[0-9A-Za-z-]{18,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|https?://[^\s<>"]+(?:[?&](?:token|sig|X-Amz-Signature)=)[^\s<>"]+', re.I)
SKIP_DIRS = {'inputs','input','raw','upstream','vendor','__pycache__','.cache','.git','scratch','external','cache'}
INITIAL = {'calendar','cipher','cipher_periodic','columns','folds','language','parallel-text','source','structure'}
# These results were explicitly confirmed as frozen, but have no SHA256SUMS.
CONFIRMED = {'round2-production','round2-rosettes','round2-units','round2-abbreviation',
'round3-calendar-format','round3-figure-flow','round3-figure-test','round3-ink-order',
'round3-plant-anchor','round3-plant-two-labels','round3-repeat-transfer',
'round3-circle-construction','round4-geomancy','round4-legend-register',
'round4-zodiac-layers','round4-physical-fields','round5-count-spacer',
'round5-pivot-attachment','round6-folded-index','round6-marginal-references',
'round6-paired-fields','round7-correction-geometry','round8-solar-object',
'round9-homomorphism-audit'}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args], text=True)

def valid_rel(rel):
    return not rel.is_absolute() and '..' not in rel.parts and not set(rel.parts).intersection(SKIP_DIRS)

def one(d, repo, commit=False, force_confirm=False):
    m=d/'SHA256SUMS'
    expected={}
    if m.is_file():
        for line in m.read_text().splitlines():
            mm=re.match(r'^([a-f0-9]{64})\s+[ *]?(.*)$',line)
            if mm:
                expected[Path(mm[2])]=mm[1]
        if not expected:
            return ('bad manifest', 0)
    elif force_confirm or d.name in INITIAL|CONFIRMED:
        expected={f.relative_to(d):None for f in sorted(d.rglob('*')) if f.is_file() and not f.is_symlink()}
    else:
        return ('not frozen',0)
    dest=repo/'experiments'/d.name
    if dest.exists():
        return ('already archived',0)
    retained=[]; excluded=[]; selections=[]
    for p,h in sorted(expected.items()):
        f=d/p
        if not valid_rel(p) or f.is_symlink() or not f.is_file() or d.resolve() not in f.resolve().parents:
            excluded.append((p,'path excluded or missing')); continue
        if p.suffix not in CODE|DATA and p.name not in {'LICENSE','COPYING','NOTICE'}:
            excluded.append((p,'binary or upstream material')); continue
        if RAW.search(p.name) or re.search(r'(^|[._-])(?:transcription_dump|corpus_dump|raw_corpus)([._-]|$)',p.name,re.I):
            excluded.append((p,'full source input')); continue
        if f.stat().st_size>4_000_000:
            excluded.append((p,'large table or source input')); continue
        data=f.read_bytes()
        if b'\x00' in data or SECRET.search(data):
            excluded.append((p,'binary or sensitive data')); continue
        digest=sha(data)
        if h and digest!=h:
            excluded.append((p,'changed after manifest')); continue
        selections.append((p,data))
        retained.append((p,digest))
    if not retained:
        return ('nothing eligible',0)
    dest.mkdir(parents=True)
    if m.is_file():
        copyfile(m,dest/'UPSTREAM-SHA256SUMS.txt')
    for p,b in selections:
        target=dest/p
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(b)
    (dest/'SHA256SUMS').write_text(''.join(f'{h}  {p.as_posix()}\n' for p,h in retained))
    (dest/'IMPORT.md').write_text(
        '# 取り込み記録\n\n'
        + ('凍結時のSHA-256と一致したファイルを収録。\n' if m.exists() else
           '完了を確認した検証から収録。元フォルダに統一チェックサム一覧がないため、このスナップショットのSHA-256を付与。\n')
        + f'収録: {len(retained)}件。既存の資料取得手順は原文を保持。\n'
        + ('\n## 収録外\n\n'+''.join(f'- `{p.as_posix()}`: {why}\n' for p,why in excluded) if excluded else ''))
    if commit:
        git(repo,'add','--',str(dest.relative_to(repo)))
        git(repo,'commit','-m',f'Archive experiment: {d.name}')
    return ('archived',len(retained))

def main():
    a=argparse.ArgumentParser()
    a.add_argument('source',type=Path)
    a.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1])
    a.add_argument('--commit',action='store_true')
    a.add_argument('--experiment',action='append')
    args=a.parse_args()
    stats=Counter()
    for d in sorted(args.source.iterdir(), key=lambda p:(0 if p.name in INITIAL else int(re.match(r'round(\d+)',p.name)[1]) if re.match(r'round(\d+)',p.name) else 999,p.name)):
        if not d.is_dir() or (args.experiment and d.name not in args.experiment):
            continue
        result,n=one(d,args.repo,args.commit,False)
        stats[result]+=1
        stats['files']+=n
        print(d.name,result,n)
    print(dict(stats))
if __name__=='__main__':
    main()
