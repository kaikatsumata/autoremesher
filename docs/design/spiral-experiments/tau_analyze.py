"""螺旋の解像度不変量 τ を計測する。
円筒はz軸整列を仮定。周方向クアッドエッジの「方位角spanあたり軸方向climb」の平均。
  s_e = (E·ez)/(E·etheta)  （E·etheta>0 に向き統一）= dz/(r dθ) = 螺旋ピッチのtan
  τ    = mean(s_e)                        … 解像度不変（holonomy分配モデル下）
  Δz/rev = 2π r τ
  per-edge螺旋角 α = mean(atan2(|E·ez|,|E·etheta|)) … 旧・解像度依存指標（比較用）
判定: signed_mean(s_e) が ノイズ床(3σ/√n) を有意に超えれば「系統的螺旋あり」。
使い方: python tau_analyze.py out.obj [axis=z]
"""
import sys, numpy as np

def load_obj(path):
    V=[]; F=[]
    with open(path) as f:
        for ln in f:
            if ln.startswith('v '):
                V.append([float(x) for x in ln.split()[1:4]])
            elif ln.startswith('f '):
                idx=[int(t.split('/')[0])-1 for t in ln.split()[1:]]
                F.append(idx)
    return np.array(V), F

def analyze(path):
    V,F=load_obj(path)
    # z軸整列前提。半径方向の中心はxy平均
    cx,cy = V[:,0].mean(), V[:,1].mean()
    edges=set()
    for face in F:
        n=len(face)
        for k in range(n):
            a,b=face[k],face[(k+1)%n]
            edges.add((min(a,b),max(a,b)))
    s_list=[]; alpha_list=[]
    for a,b in edges:
        pa,pb=V[a],V[b]
        mid=0.5*(pa+pb)
        dx,dy=mid[0]-cx, mid[1]-cy
        r=np.hypot(dx,dy)
        if r<1e-9: continue
        th=np.arctan2(dy,dx)
        e_theta=np.array([-np.sin(th),np.cos(th),0.0])
        e_z=np.array([0.0,0.0,1.0])
        e_r=np.array([np.cos(th),np.sin(th),0.0])
        E=pb-pa
        et=E@e_theta; ez=E@e_z; er=E@e_r
        L=np.linalg.norm(E)
        if L<1e-12: continue
        # 周方向エッジ選択: 方位角成分が支配的、半径成分は小
        if abs(et) <= abs(ez): continue           # 軸方向エッジは除外
        if abs(er) > 0.5*abs(et): continue         # 斜め/半径エッジ除外
        if et<0: et,ez,er = -et,-ez,-er            # E·etheta>0 に向き統一
        s = ez/et                                   # dz/(r dθ)
        s_list.append(s)
        alpha_list.append(np.degrees(np.arctan2(ez,et)))
    s=np.array(s_list); al=np.array(alpha_list)
    n=len(s)
    signed=s.mean(); absm=np.abs(s).mean(); sd=s.std(ddof=1)
    noise=3*sd/np.sqrt(n)
    tau=signed
    dz_per_rev=2*np.pi*0.5*tau  # r=0.5前提（レポート用の目安）
    print(f"file={path.split('/')[-1]}  n_circ_edges={n}")
    print(f"  τ(signed mean s)= {signed:+.5f}   |mean|s= {absm:.5f}   std= {sd:.5f}")
    print(f"  noise floor(3σ/√n)= {noise:.5f}   → {'螺旋あり(有意)' if abs(signed)>noise else '有意でない'}")
    print(f"  Δz/rev≈ {dz_per_rev:+.4f} (r=0.5仮定)   per-edge螺旋角 signed_mean= {al.mean():+.3f}°  |mean|= {np.abs(al).mean():.3f}°")
    return dict(n=n, tau=signed, absm=absm, std=sd, noise=noise, alpha_signed=al.mean(), alpha_abs=np.abs(al).mean())

if __name__=='__main__':
    analyze(sys.argv[1])

def hist(path):
    import numpy as np
    V,F=load_obj(path)
    cx,cy=V[:,0].mean(),V[:,1].mean()
    edges=set()
    for face in F:
        n=len(face)
        for k in range(n): edges.add((min(face[k],face[(k+1)%n]),max(face[k],face[(k+1)%n])))
    ang=[]
    for a,b in edges:
        pa,pb=V[a],V[b]; mid=0.5*(pa+pb); dx,dy=mid[0]-cx,mid[1]-cy; r=np.hypot(dx,dy)
        if r<1e-9: continue
        th=np.arctan2(dy,dx)
        et=(pb-pa)@np.array([-np.sin(th),np.cos(th),0.]); ez=(pb-pa)@np.array([0,0,1.]); er=(pb-pa)@np.array([np.cos(th),np.sin(th),0.])
        if abs(et)<=abs(ez) or abs(er)>0.5*abs(et): continue
        if et<0: et,ez=-et,-ez
        ang.append(np.degrees(np.arctan2(ez,et)))
    ang=np.array(ang)
    bins=np.arange(-30,31,5)
    h,_=np.histogram(ang,bins=bins)
    print(f"  hist {path.split('/')[-1]} (deg bins -30..30 step5): {h.tolist()}")
    print(f"    frac|α|>2°: {(np.abs(ang)>2).mean():.2f}  frac α>2°: {(ang>2).mean():.2f}  frac α<-2°: {(ang<-2).mean():.2f}")
