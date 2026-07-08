"""一般クアッドメッシュのエッジフローを複数視点で可視化（螺旋探索用）。"""
import sys, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

def load(path):
    V=[];F=[]
    for ln in open(path):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('f '): F.append([int(t.split('/')[0])-1 for t in ln.split()[1:]])
    return np.array(V),F

path=sys.argv[1]
V,F=load(path)
edges=set()
for face in F:
    n=len(face)
    for k in range(n): edges.add((min(face[k],face[(k+1)%n]),max(face[k],face[(k+1)%n])))
segs=np.array([[V[a],V[b]] for a,b in edges])
print('V',len(V),'edges',len(segs))
views=[('top',90,-90),('oblique',25,-60),('side',0,0)]
fig=plt.figure(figsize=(21,7))
for i,(name,elev,azim) in enumerate(views):
    ax=fig.add_subplot(1,3,i+1,projection='3d')
    lc=Line3DCollection(segs,linewidths=0.25,colors='#1f77b4',alpha=0.6)
    ax.add_collection3d(lc)
    mn=V.min(0);mx=V.max(0);c=(mn+mx)/2;r=(mx-mn).max()/2
    ax.set_xlim(c[0]-r,c[0]+r);ax.set_ylim(c[1]-r,c[1]+r);ax.set_zlim(c[2]-r,c[2]+r)
    ax.view_init(elev=elev,azim=azim);ax.set_title(f'{name}');ax.set_box_aspect((1,1,1))
    ax.set_axis_off()
plt.tight_layout();out=path.rsplit('/',1)[0]+'/g01_flow.png';plt.savefig(out,dpi=130);print('saved',out)
