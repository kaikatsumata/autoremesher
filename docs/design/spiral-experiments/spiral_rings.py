"""螺旋を解釈可能な単位[rings/revolution]で測る。
signed pitch p [長さ/rad] を軸方向リング間隔で割る:
  rings_per_rev = (2π p) / (mean 軸方向エッジ長)
これが〜1なら1周で1リングずれ=明確な螺旋。〜0.05なら無視可能。"""
import sys, numpy as np
sys.argv0=sys.argv[:]
src=open("/private/tmp/claude-111520707/-Users-s25705-autoremesher/20212fe4-3caa-4727-b92b-0e0fae47ec55/scratchpad/phase0/spiral_harness.py").read().split("if __name__")[0]
exec(src)
def rings(path,bb,nslab=24):
    r=run(path,bb,nslab,verbose=False)
    if r is None: return
    # 軸方向エッジ長の中央値を測る(同じselブロック再計算)
    V,F=load(path); axis=np.array(r['axis'])
    sel=np.array([bb[0]<=p[0]<=bb[1] and bb[2]<=p[1]<=bb[3] and bb[4]<=p[2]<=bb[5] for p in V])
    E=set()
    for face in F:
        n=len(face)
        for i in range(n):
            a,b=face[i],face[(i+1)%n]
            if sel[a] and sel[b]: E.add((min(a,b),max(a,b)))
    axlen=[]
    for a,b in E:
        Ev=V[b]-V[a]; L=np.linalg.norm(Ev)
        if L<1e-9: continue
        if abs(Ev@axis)>0.7*L: axlen.append(abs(Ev@axis))  # 軸方向エッジ
    ring=np.median(axlen) if axlen else float('nan')
    adv=2*np.pi*r['pitch_med']; rpr=adv/ring if ring else float('nan')
    absadv=2*np.pi*r['pitch_absmed']; absrpr=absadv/ring if ring else float('nan')
    print(f"  n={r['n']} ring間隔(median軸長)={ring:.5f}  1周軸前進={adv:+.5f}")
    print(f"  >>> signed螺旋 = {rpr:+.3f} rings/rev   (|median|ベース {absrpr:.3f})  {'有意' if r['sig'] else '非有意'}")
    return rpr
if __name__=='__main__':
    bb=[float(x) for x in sys.argv[2:8]]
    rings(sys.argv[1],bb)
