"""クアッドメッシュの角度歪み: 各クアッド内角の90°からの絶対偏差[度]。
非quad率も出す。before/after比較用。使い方: python distortion.py out.obj"""
import sys, numpy as np
def load(path):
    V=[];F=[]
    for ln in open(path):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('f '): F.append([int(t.split('/')[0])-1 for t in ln.split()[1:]])
    return np.array(V),F
def analyze(path):
    V,F=load(path)
    devs=[]; nq=0; nnq=0
    for face in F:
        if len(face)!=4: nnq+=1; continue
        nq+=1
        p=[V[i] for i in face]
        for k in range(4):
            a=p[(k-1)%4]-p[k]; b=p[(k+1)%4]-p[k]
            na=np.linalg.norm(a); nb=np.linalg.norm(b)
            if na<1e-12 or nb<1e-12: continue
            cosang=np.clip(a@b/(na*nb),-1,1)
            devs.append(abs(np.degrees(np.arccos(cosang))-90.0))
    d=np.array(devs)
    print(f"{path.split('/')[-1]}: quads={nq} nonquads={nnq} nonquad率={nnq/(nq+nnq)*100:.1f}%")
    print(f"  角度歪み[度]: median={np.median(d):.2f}  95%tile={np.percentile(d,95):.2f}  mean={d.mean():.2f}")
    return dict(quads=nq,nonquads=nnq,nqrate=nnq/(nq+nnq),med=np.median(d),p95=np.percentile(d,95),mean=d.mean())
if __name__=='__main__': analyze(sys.argv[1])
