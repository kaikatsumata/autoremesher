"""spiral_harnessと同じ局所フレームで(方位φ, 軸位置)展開図を描く。視覚vs指標の照合。"""
import sys, numpy as np
sys.argv=['x']  # 誤importガード
exec(open("/private/tmp/claude-111520707/-Users-s25705-autoremesher/20212fe4-3caa-4727-b92b-0e0fae47ec55/scratchpad/phase0/spiral_harness.py".replace('spiral_harness','spiral_harness')).read().split("if __name__")[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
path=PATH; bb=BB
V,F=load(path)
sel=np.array([bb[0]<=p[0]<=bb[1] and bb[2]<=p[1]<=bb[3] and bb[4]<=p[2]<=bb[5] for p in V])
Pp=V[sel]; c=Pp.mean(0)
u,s,vt=np.linalg.svd(Pp-c,full_matrices=False); axis=vt[0]/np.linalg.norm(vt[0])
if axis[1]<0: axis=-axis
# 方位ゼロ基準: axisに直交する固定ベクトル
ref=np.cross(axis,[0,0,1.0]); ref/=np.linalg.norm(ref); ref2=np.cross(axis,ref)
tcoord=(V-c)@axis
phi=np.arctan2((V-c)@ref2,(V-c)@ref)
E=set()
for face in F:
    n=len(face)
    for i in range(n):
        a,b=face[i],face[(i+1)%n]
        if sel[a] and sel[b]: E.add((min(a,b),max(a,b)))
fig,ax=plt.subplots(figsize=(11,8))
for a,b in E:
    if abs(phi[a]-phi[b])>np.pi: continue
    ax.plot([phi[a],phi[b]],[tcoord[a],tcoord[b]],'-',lw=0.5,color='#1f77b4',alpha=0.7)
ax.set_xlabel('azimuth φ (rad)  [PCA軸まわり]'); ax.set_ylabel('axial position (along PCA axis)')
ax.set_title(f'{path.split("/")[-1]}  leg unroll in PCA frame\n螺旋なら傾いた平行線 / 軸整列なら格子')
out=path.rsplit('/',1)[0]+'/harness_unroll.png'; plt.savefig(out,dpi=130); print('saved',out)
