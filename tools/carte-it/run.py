import sys; sys.path.insert(0,'/tmp/itc')
from render import process
from PIL import Image
import json
T=json.load(open('/tmp/itc/testi.json'))
only=sys.argv[1:] 
for name,v in T.items():
    if only and name not in only: continue
    out=process(name,v['t'],v.get('sub'))
    Image.fromarray(out).save(f'/tmp/itc/out/{name}.png')
    print('ok',name)
