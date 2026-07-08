"""円筒quad出力を(θ,z)平面に展開してエッジフローを可視化する。
螺旋→一定傾きの平行線, ヘリンボーン→ジグザグ, ノイズ→無秩序。
θのwrap(±π跨ぎ)エッジは描画しない（見た目の横断線を除去）。
"""
import sys, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def load_obj(path):
    V=[];F=[]
    for ln in open(path):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('f '): F.append([int(t.split('/')[0])-1 for t in ln.split()[1:]])
    return np.array(V),F

paths=sys.argv[1:]
fig,axes=plt.subplots(1,len(paths),figsize=(6*len(paths),7),squeeze=False)
for ax,path in zip(axes[0],paths):
    V,F=load_obj(path)
    cx,cy=V[:,0].mean(),V[:,1].mean()
    th=np.arctan2(V[:,1]-cy,V[:,0]-cx); z=V[:,2]
    edges=set()
    for face in F:
        n=len(face)
        for k in range(n): edges.add((min(face[k],face[(k+1)%n]),max(face[k],face[(k+1)%n])))
    for a,b in edges:
        ta,tb=th[a],th[b]
        if abs(ta-tb)>np.pi: continue  # wrap跨ぎは省略
        ax.plot([ta,tb],[z[a],z[b]],'-',lw=0.4,color='#1f77b4',alpha=0.7)
    ax.set_title(path.split('/')[-1]); ax.set_xlabel('θ (rad)'); ax.set_ylabel('z')
    ax.set_xlim(-np.pi,np.pi)
plt.tight_layout(); out=path.rsplit('/',1)[0]+'/unroll.png'; plt.savefig(out,dpi=110)
print('saved',out)
