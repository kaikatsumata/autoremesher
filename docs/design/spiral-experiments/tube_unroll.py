"""管状部をY軸まわりに展開して螺旋を可視化。leg軸≈Y想定。
bbox内の頂点で angle=atan2(z-zc,x-xc), height=y。エッジを(angle,height)に描画。
螺旋→一定傾きの平行線。同時にsigned螺旋slopeも算出。"""
import sys, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def load(path):
    V=[];F=[]
    for ln in open(path):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('f '): F.append([int(t.split('/')[0])-1 for t in ln.split()[1:]])
    return np.array(V),F
path=sys.argv[1]; bb=[float(x) for x in sys.argv[2:8]]
V,F=load(path)
sel=np.array([bb[0]<=p[0]<=bb[1] and bb[2]<=p[1]<=bb[3] and bb[4]<=p[2]<=bb[5] for p in V])
idx=np.where(sel)[0]
sub=V[idx]; xc,zc=sub[:,0].mean(),sub[:,2].mean()
ang=np.arctan2(V[:,2]-zc,V[:,0]-xc); hy=V[:,1]
edges=set()
for face in F:
    n=len(face)
    for k in range(n):
        a,b=face[k],face[(k+1)%n]
        if sel[a] and sel[b]: edges.add((min(a,b),max(a,b)))
# 螺旋slope: 周方向エッジ(angle差が支配的)で dHeight/dAngle
slopes=[]
fig,ax=plt.subplots(figsize=(10,9))
for a,b in edges:
    da=ang[a]-ang[b]
    if abs(da)>np.pi: continue
    ax.plot([ang[a],ang[b]],[hy[a],hy[b]],'-',lw=0.5,color='#1f77b4',alpha=0.7)
    dh=hy[a]-hy[b]
    if abs(da)>1.5*abs(dh) and abs(da)>1e-3:  # 周方向エッジ
        s=dh/da if da!=0 else 0
        if da<0: s=-s  # 向き統一(da>0)
        slopes.append(dh/da if da>0 else -dh/-da)
        slopes[-1]=dh/da*np.sign(da)/np.sign(da) if da!=0 else 0
        slopes[-1]=(dh if da>0 else -dh)/(abs(da))
s=np.array(slopes); n=len(s)
signed=s.mean(); sd=s.std(ddof=1); noise=3*sd/np.sqrt(n)
ax.set_xlabel('angle around Y (rad)'); ax.set_ylabel('height Y')
ax.set_title(f'leg tube unroll  n={n}\nsigned dH/dAng={signed:+.4f}  |mean|={np.abs(s).mean():.4f}  noise={noise:.4f}  {"SPIRAL(有意)" if abs(signed)>noise else "非有意"}')
out=path.rsplit('/',1)[0]+'/g01_tube_unroll.png'; plt.savefig(out,dpi=130); print('saved',out)
print(f'n={n} signed={signed:+.4f} |mean|={np.abs(s).mean():.4f} noise={noise:.4f} -> {"SPIRAL" if abs(signed)>noise else "none"}')
