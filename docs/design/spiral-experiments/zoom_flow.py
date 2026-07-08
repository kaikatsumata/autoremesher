"""指定bbox内のクアッドエッジをズーム表示（管状部の螺旋確認）。"""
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
# bbox: xmin xmax ymin ymax zmin zmax
bb=[float(x) for x in sys.argv[2:8]]
V,F=load(path)
def inside(p): return bb[0]<=p[0]<=bb[1] and bb[2]<=p[1]<=bb[3] and bb[4]<=p[2]<=bb[5]
edges=set()
for face in F:
    n=len(face)
    for k in range(n):
        a,b=face[k],face[(k+1)%n]
        if inside(V[a]) and inside(V[b]): edges.add((min(a,b),max(a,b)))
segs=np.array([[V[a],V[b]] for a,b in edges])
print('edges in bbox',len(segs))
if len(segs)==0: sys.exit()
fig=plt.figure(figsize=(20,10))
for i,(name,elev,azim) in enumerate([('front',0,-90),('rot45',0,-45),('rot90',0,0),('rot135',0,45)]):
    ax=fig.add_subplot(1,4,i+1,projection='3d')
    ax.add_collection3d(Line3DCollection(segs,linewidths=0.5,colors='#1f77b4',alpha=0.75))
    allp=segs.reshape(-1,3);mn=allp.min(0);mx=allp.max(0);c=(mn+mx)/2;r=(mx-mn).max()/2
    ax.set_xlim(c[0]-r,c[0]+r);ax.set_ylim(c[1]-r,c[1]+r);ax.set_zlim(c[2]-r,c[2]+r)
    ax.view_init(elev=elev,azim=azim);ax.set_title(name);ax.set_box_aspect((1,1,1));ax.set_axis_off()
plt.tight_layout();out=path.rsplit('/',1)[0]+'/g01_zoom.png';plt.savefig(out,dpi=130);print('saved',out)
