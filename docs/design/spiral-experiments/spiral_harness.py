"""クリーン螺旋検出ハーネス。
肢bbox内でPCAにより管軸を推定→軸方向スラブに分割→スラブ毎に重心(centerline)と
局所フレーム(接線t=軸, 半径r, 方位φ)を作る。周方向クアッドエッジについて
  pitch_e = (E·t)/Δφ   [長さ/rad]   … 螺旋のpitch。固定helixなら解像度不変。
表面距離フィルタ(各スラブで半径のmedian±3MAD)で装飾/内部面を除外。
signed median(pitch) がノイズ床(3*MAD/√n)を超えれば系統的螺旋。
使い方: python spiral_harness.py out.obj xmin xmax ymin ymax zmin zmax [nslab=24]
"""
import sys, numpy as np
def load(path):
    V=[];F=[]
    for ln in open(path):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('f '): F.append([int(t.split('/')[0])-1 for t in ln.split()[1:]])
    return np.array(V),F
def mad(x): return np.median(np.abs(x-np.median(x)))+1e-12

def run(path, bb, nslab=24, verbose=True):
    V,F=load(path)
    sel=np.array([bb[0]<=p[0]<=bb[1] and bb[2]<=p[1]<=bb[3] and bb[4]<=p[2]<=bb[5] for p in V])
    P=V[sel]
    c=P.mean(0)
    # PCA主軸=管軸
    u,s,vt=np.linalg.svd(P-c, full_matrices=False)
    axis=vt[0]/np.linalg.norm(vt[0])
    if axis[1]<0: axis=-axis  # 軸符号を+Yに固定(signed比較のため)
    # 軸座標
    t_all=(V-c)@axis
    tmin,tmax=(P-c)@axis, (P-c)@axis
    lo,hi=tmin.min(),tmax.max()
    # スラブ毎 centerline & 半径基準
    edges_by_slab={}
    # スラブ境界
    bins=np.linspace(lo,hi,nslab+1)
    # 各スラブの重心(選択頂点のみ)と局所半径分布
    slab_center={}; slab_rad_med={}; slab_rad_mad={}
    ta=(V-c)@axis
    for k in range(nslab):
        m=sel & (ta>=bins[k]) & (ta<bins[k+1])
        if m.sum()<8: continue
        pts=V[m]; cen=pts.mean(0)
        rad=np.linalg.norm((pts-cen)-np.outer((pts-cen)@axis,axis),axis=1)
        slab_center[k]=cen; slab_rad_med[k]=np.median(rad); slab_rad_mad[k]=mad(rad)
    def slab_of(p):
        tt=(p-c)@axis
        k=int(np.clip((tt-lo)/(hi-lo)*nslab,0,nslab-1))
        return k
    # エッジ収集
    E=set()
    for face in F:
        n=len(face)
        for i in range(n):
            a,b=face[i],face[(i+1)%n]
            if sel[a] and sel[b]: E.add((min(a,b),max(a,b)))
    pitches=[]
    for a,b in E:
        pa,pb=V[a],V[b]; mid=0.5*(pa+pb)
        k=slab_of(mid)
        if k not in slab_center: continue
        cen=slab_center[k]
        # 局所フレーム
        rel=mid-cen; rel=rel-(rel@axis)*axis; rr=np.linalg.norm(rel)
        if rr<1e-9: continue
        # 表面距離フィルタ
        if abs(rr-slab_rad_med[k])>3*slab_rad_mad[k]: continue
        e_r=rel/rr; e_phi=np.cross(axis,e_r)  # 方位方向
        Evec=pb-pa
        ephi=Evec@e_phi; et=Evec@axis; er=Evec@e_r
        # 周方向エッジ: 方位成分支配, 半径成分小
        if abs(ephi)<=abs(et) or abs(er)>0.6*abs(ephi): continue
        dphi=ephi/rr   # 方位角span(rad)
        if dphi<0: dphi,et=-dphi,-et
        if abs(dphi)<1e-4: continue
        pitches.append(et/dphi)  # 長さ/rad
    p=np.array(pitches); n=len(p)
    if n<10:
        print(f"{path.split('/')[-1]}: n={n} 不足"); return None
    med=np.median(p); absmed=np.median(np.abs(p)); m=mad(p); noise=3*m/np.sqrt(n)
    res=dict(n=n, pitch_med=med, pitch_absmed=absmed, mad=m, noise=noise,
             sig=abs(med)>noise, axis=axis.tolist(), nslab_used=len(slab_center))
    if verbose:
        print(f"{path.split('/')[-1]}: n={n} axis≈{np.round(axis,2).tolist()} slabs={len(slab_center)}")
        print(f"  pitch signed_median={med:+.5f}  |median|={absmed:.5f}  MAD={m:.5f}  noise={noise:.5f}  -> {'SPIRAL(有意)' if res['sig'] else '非有意'}")
    return res

if __name__=='__main__':
    bb=[float(x) for x in sys.argv[2:8]]
    nslab=int(sys.argv[8]) if len(sys.argv)>8 else 24
    run(sys.argv[1], bb, nslab)
