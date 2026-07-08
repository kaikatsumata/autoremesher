"""螺旋計測用の開いた直円筒（キャップなし=境界ありannulus）を生成する。
非可縮ループのholonomyを持たせるため側面のみ。入力ねじれ0（純粋な回転対称三角化）。
引数: radius height radial axial out.obj
"""
import sys, numpy as np, trimesh
r, h, radial, axial = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
out = sys.argv[5]
# 頂点: (axial+1) x radial のグリッド
thetas = np.linspace(0, 2*np.pi, radial, endpoint=False)
zs = np.linspace(-h/2, h/2, axial+1)
V = []
for z in zs:
    for t in thetas:
        V.append((r*np.cos(t), r*np.sin(t), z))
V = np.array(V)
F = []
for i in range(axial):
    for j in range(radial):
        a = i*radial + j
        b = i*radial + (j+1) % radial
        c = (i+1)*radial + j
        d = (i+1)*radial + (j+1) % radial
        F.append((a, b, d)); F.append((a, d, c))  # 対角固定=入力ねじれ0
m = trimesh.Trimesh(vertices=V, faces=np.array(F), process=False)
m.export(out)
print(f"cylinder r={r} h={h} radial={radial} axial={axial}: V={len(V)} F={len(F)} "
      f"euler={m.euler_number} watertight={m.is_watertight}")
