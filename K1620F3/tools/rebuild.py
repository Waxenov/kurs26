"""Generate new, isolated copies. Never changes the supplied release files."""
import os,sys,subprocess,shutil,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=root/'build'
base.mkdir(exist_ok=True)
run=Path(tempfile.mkdtemp(prefix='run-',dir=base))
wd=run/'work';out=run/'out'
wd.mkdir();out.mkdir()
env=dict(os.environ,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
def invoke(*argv):
    subprocess.run([str(x) for x in argv],cwd=wd,env=env,check=True)
for mod in ['model','draw','function','logic','plate','checkbook']:
    invoke(sys.executable,root/'src'/(mod+'.py'))
ink=shutil.which('inkscape') or shutil.which('inkscape.com')
if ink:
    for f in sorted(wd.glob('*.svg')):
        invoke(ink,f,'-o',f.with_suffix('.pdf'))
    invoke(ink,'graph.svg','-w','2000','-o','graph.png')
    invoke(ink,'K1620F3_A.svg','--export-dpi=300','-o','K1620F3_A.png')
else:
    print('Inkscape missing. Existing graph.png used in DOCX. New PDFs skipped.')
    shutil.copyfile(root/'documents/graph.png',wd/'graph.png')
invoke(sys.executable,root/'src/report.py')
print('Build:',run)
