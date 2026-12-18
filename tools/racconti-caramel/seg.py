import numpy as np
from PIL import Image
from scipy import ndimage
def lines(path, y0=700, y1=990, x0=110, x1=730):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int)
    reg=a[y0:y1,x0:x1]; lum=reg.mean(2); sat=reg.max(2)-reg.min(2)
    ink=(lum<200)|(sat>60)
    lab,n=ndimage.label(ink,structure=np.ones((3,3)))
    objs=[]
    for i,sl in enumerate(ndimage.find_objects(lab),1):
        ys,xs=sl; objs.append((ys.start+y0,ys.stop+y0,xs.start+x0,xs.stop+x0,(sat[sl][lab[sl]==i]>60).mean()))
    # rows
    objs.sort(key=lambda o:(o[0]+o[1])/2)
    rows=[]
    for o in objs:
        cy=(o[0]+o[1])/2
        for r in rows:
            if abs(r['cy']-cy)<18: r['o'].append(o); break
        else: rows.append(dict(cy=cy,o=[o]))
    for r in rows: r['o'].sort(key=lambda o:o[2])
    return a,rows
def words(row,gap=14):
    ws=[];cur=[]
    for o in row['o']:
        if cur and o[2]-cur[-1][3]>gap: ws.append(cur); cur=[]
        cur.append(o)
    if cur: ws.append(cur)
    return [(min(o[0] for o in w),max(o[1] for o in w),w[0][2],w[-1][3],len(w)) for w in ws]
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]:
        a,rows=lines(p)
        print(p)
        for r in rows:
            print('  row cy=%.0f'%r['cy'], [(w[2],w[3],w[0],w[1],w[4]) for w in words(r)])
