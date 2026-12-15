import json,subprocess,sys,os,pathlib
out=[]
versions=json.loads(pathlib.Path('versions.json').read_text())
for v in versions:
    env={**os.environ,'SC_VER':v,'SC_ARCH':os.environ.get('SC_ARCH_'+v[:4],v+'.zip')}
    raw=subprocess.check_output([sys.executable,'audit.py'],env=env)
    x=json.loads(raw)
    out.append({k:x[k] for k in ('commit','glossary_size','inputs','vms_candidates','residue_all_types','pairs','n_forms','n_skeletons')})
    out[-1]['TRN_TRMY']={k:sorted(x['choices'][k]['exact_residue']) for k in ['TRN','TRMY']}
assert all(len({v['inputs'][k] for v in out})==1 for k in out[0]['inputs'] if 'glossary-export' not in k)
assert raw==pathlib.Path('audit.json').read_bytes()
print(json.dumps(out,ensure_ascii=False,indent=2))
