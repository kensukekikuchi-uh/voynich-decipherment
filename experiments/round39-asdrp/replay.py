from rank39 import *
from tempfile import TemporaryDirectory
import subprocess
def run():
    # Read the original byte-pinned inputs, then keep generated images out of the evidence bundle.
    env=os.environ.copy()
    for name in ('VM_ASC','VOY_MARG_DATA','VM_LATIN','M39'):
        env[name]=str(Path(env.get(name,'inputs')).resolve())
    subprocess.run([sys.executable,'-B','inputs39.py'],cwd=H,env=env,check=True)
    with TemporaryDirectory() as tmp:
        source=Path(env['M39'])
        for filename in [source/'glyph.zip',*source.glob('*.jpg')]:
            if filename.name=='glyph.zip' or filename.stem.isdigit():
                (Path(tmp)/filename.name).symlink_to(filename.resolve())
        env['M39']=tmp
        for script,report in [('rank39','rank'),('latin39','latin'),('verify39','cross'),
                    ('maskrun','locations'),('contact','rows'),('plates','plates'),
                    ('score39','scores'),('upadhyay','comparison'),('ocular39','ocular'),
                    ('positional','caution')]:
            out=subprocess.check_output([sys.executable,'-B',script+'.py'],cwd=H,env=env)
            expected=(H/(report+'.json')).read_bytes()
            if out!=expected:raise AssertionError((script,digest(out),digest(expected)))
            print(report,digest(expected))
if __name__=='__main__':run()
