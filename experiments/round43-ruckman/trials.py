import os,sys,subprocess,json
records={}
for i in range(10):
 r=json.loads(subprocess.check_output([sys.executable,'-B','beam.py'],env=dict(os.environ,PYTHONHASHSEED=str(i))))
 if not i:assert r==json.load(open('main.json'))
 records[str(i)]=r['checks']['f1r']
print(json.dumps(records,sort_keys=True,indent=2))
