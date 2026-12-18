"""Read-only checks for the handoff. No third-party modules required."""
import hashlib
from pathlib import Path
import sys
import json
import zipfile
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
def check(ok, what):
    if not ok: raise SystemExit('ERROR: '+str(what))
def verify():
    index=(root/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
    for entry in index:
        expected,path=entry.split('  ',1)
        file=(root/path).resolve()
        check(root in file.parents and file.is_file(),path)
        check(hashlib.sha256(file.read_bytes()).hexdigest()==expected,path)
    print(f'SHA256 OK: {len(index)} files')
    for f in (root/'documents').glob('*.???x'):
        with zipfile.ZipFile(f) as z: check(z.testzip() is None,f.name)
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(root/'src'))
    check(__debug__,'Please run without -O')
    import model as m
    m.validate()
    data=json.loads((root/'data/cycle.json').read_text(encoding='utf-8'))
    tags=[i[0] for i in m.channels]
    check(len(set(tags))==38 and len(m.steps)==22 and len(data)==22,'dimensions')
    for n,row in enumerate(data,1):
        check(row['step']==n and row['outputs']==sorted(m.outputs(n)) and row['inputs_after']==sorted(m.states[n]),n)
        check(row['condition']==m.cond(m.steps[n-1][2]),n)
    for f in ['base/A_function.svg','base/B_cycle.svg','latest/K1620F3_A.svg']:
        text={e.text for e in ET.parse(root/'drawings'/f).iter() if e.tag.endswith('text')}
        check(set(tags)<=text,f)
    print('MODEL OK: 22 steps, 38 channels, cycle back to S0. Diagram tags OK.')
if __name__=='__main__':verify()
