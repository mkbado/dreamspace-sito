import re, numpy as np
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'logo.svg')).read()
def polys(d):
    out=[]
    for sub in d.split('M')[1:]:
        sub=sub.replace('Z','').strip()
        pts=[tuple(map(float,p.split(','))) for p in sub.split()]
        out.append(pts)
    return out
L={}
for m in re.finditer(r'id="dreamspace-\d+-(\w)"><path d="([^"]+)"',src):
    ch=m.group(1).upper(); k=ch
    if k in L: k=k+'2'
    L[k]=polys(m.group(2))
# fit bottom parabola from known bottom vertices
bx=np.array([26,99.36,124.87,144.75,185.46,206.29,233.43,303.22,318.73,339.54,383.23,404.03,417.6,439.52,490.67,512.59,528.1,600.67,625.03,646.12,721.96,742.77,786.46,807.26,833.31,895.73,933.55,1005])
by=np.array([126.5,115.75,112.42,109.97,105.35,103.20,100.60,95.02,93.99,92.74,90.56,89.74,89.28,88.66,87.83,87.73,87.75,88.90,89.67,90.49,94.63,96.09,99.61,101.50,104.07,111.12,116.01,126.5])
co=np.polyfit(bx,by,2); res=by-np.polyval(co,bx)
H=72.0
def straight(pts):
    return [(x,(y-16)*H/(np.polyval(co,x)-16)) for x,y in pts]
G={}
for k,ps in L.items():
    sp=[straight(p) for p in ps]
    # snap y clusters per letter
    ys=sorted(y for p in sp for _,y in p); cl=[]
    for y in ys:
        if cl and y-cl[-1][-1]<1.2: cl[-1].append(y)
        else: cl.append([y])
    snap={}
    for c in cl:
        v=round(float(np.mean(c)),2)
        if abs(v)<1.2: v=0
        if abs(v-H)<1.2: v=H
        for y in c: snap[y]=v
    sp=[[(x,snap[y]) for x,y in p] for p in sp]
    x0=min(x for p in sp for x,_ in p)
    G[k]=[[(round(x-x0,2),y) for x,y in p] for p in sp]
if __name__=='__main__':
    print('resid max',abs(res).max())
    for k,v in G.items(): print(k,max(x for p in v for x,_ in p), sorted(set(y for p in v for _,y in p)))
