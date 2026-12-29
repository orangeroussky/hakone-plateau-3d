"""Blender(bmesh)用の造形ヘルパー。面ごとに 色番号→(色, 材質種別e) を持たせる
 e: 0通常 1夜に光る 2塗装(車ごとに着色) 3着色しない 4ガラス/メッキ 5尾灯 6のぼり 7黒板 8前照灯"""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import intersect_point_line
class Part:
    def __init__(s): s.bm = bmesh.new(); s.L = s.bm.faces.layers.int.new("m"); s.pal = []
    def m(s, col, e=0):
        k = (tuple(int(col[i:i+2], 16)/255 for i in (1, 3, 5)), e)
        if k not in s.pal: s.pal.append(k)
        return s.pal.index(k)
    def paint(s, faces, col, e=0, smooth=True):
        i = s.m(col, e)
        for f in faces: f[s.L] = i; f.smooth = smooth
        return list(faces)
    def _new(s, r, col, e, smooth=True):
        vs = [v for v in r["verts"]]; return s.paint({f for v in vs for f in v.link_faces}, col, e, smooth)
    def box(s, c, d, col, e=0, bev=0, seg=2, rot=None):
        M = Matrix.Translation(c) @ (rot or Matrix()) @ Matrix.Diagonal((*d, 1)); r = bmesh.ops.create_cube(s.bm, size=1, matrix=M); f = s._new(r, col, e)
        if bev: n = bmesh.ops.bevel(s.bm, geom=list({x for q in f for x in q.edges}), offset=bev, segments=seg, affect="EDGES", profile=.5); s.paint([q for q in n["faces"]], col, e)
        return f
    def lathe(s, prof, col, e=0, seg=24, M=Matrix(), close=False):
        """prof: (半径, 高さ) z軸まわりに回転。col は1色か区間ごとのリスト"""
        R = [[s.bm.verts.new(M @ Vector((r*math.cos(a), r*math.sin(a), h))) for a in np.arange(seg)*2*math.pi/seg] if r > 1e-5 else [s.bm.verts.new(M @ Vector((0, 0, h)))]*seg for r, h in prof]
        for i in range(len(R)-1):
            C = col[i] if isinstance(col, list) else (col, e)
            for k in range(seg):
                q = [R[i][k], R[i][(k+1)%seg], R[i+1][(k+1)%seg], R[i+1][k]]; q = [v for j, v in enumerate(q) if v not in q[:j]]
                if len(q) > 2:
                    f = s.bm.faces.new(q); s.paint([f], *C)
    def cyl(s, a, b, r, col, e=0, seg=12, r2=None):
        a, b = Vector(a), Vector(b); d = b-a; M = Matrix.Translation(a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); r2 = r if r2 is None else r2
        s.lathe([(0, 0), (r, 0), (r2, d.length), (0, d.length)], col, e, seg, M)
    def quad(s, p, col, e=0): s.paint([s.bm.faces.new([s.bm.verts.new(q) for q in p])], col, e, False)
    def grid(s, P, col, e=0):
        """P[i][j] の点格子を面に"""
        V = [[s.bm.verts.new(q) for q in r] for r in P]; F = []
        for i in range(len(V)-1):
            for j in range(len(V[0])-1): F.append(s.bm.faces.new([V[i][j], V[i+1][j], V[i+1][j+1], V[i][j+1]]))
        return s.paint(F, col, e)
    def region(s, poly, ax, filt, col, e=0, rim=None, thick=.012, depth=-.008, delete=False):
        """投影面 ax=(0:x,1:y,2:z から2軸) 上の凸多角形で面を切り、中を塗る(rimで縁を付けて彫り込む)"""
        P = np.array(poly, float); a = np.sum(P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]); P = P if a > 0 else P[::-1]; lo, hi = P.min(0)-1e-4, P.max(0)+1e-4; n = len(P)
        def near():
            o = []
            for f in s.bm.faces:
                q = [[v.co[ax[0]], v.co[ax[1]]] for v in f.verts]
                if min(x[0] for x in q) < hi[0] and max(x[0] for x in q) > lo[0] and min(x[1] for x in q) < hi[1] and max(x[1] for x in q) > lo[1] and filt(f.calc_center_median(), f.normal): o.append(f)
            return o
        for i in range(n):
            p, q = P[i], P[(i+1)%n]; d = q-p; no = Vector((0, 0, 0)); no[ax[0]], no[ax[1]] = d[1], -d[0]; co = Vector((0, 0, 0)); co[ax[0]], co[ax[1]] = p; F = near()
            if not F: return []
            bmesh.ops.bisect_plane(s.bm, geom=list({x for f in F for x in (*f.verts, *f.edges)})+F, plane_co=co, plane_no=no.normalized(), dist=1e-5)
        s.bm.normal_update(); I = []
        for f in near():
            c = f.calc_center_median(); c = np.array([c[ax[0]], c[ax[1]]])
            if all((P[(i+1)%n]-P[i])[0]*(c-P[i])[1]-(P[(i+1)%n]-P[i])[1]*(c-P[i])[0] > -1e-7 for i in range(n)): I.append(f)
        if delete: bmesh.ops.delete(s.bm, geom=I, context="FACES"); return []
        s.paint(I, col, e)
        if rim and I:
            r = bmesh.ops.inset_region(s.bm, faces=I, thickness=thick, depth=depth, use_even_offset=False, use_boundary=True); s.paint(r["faces"], *rim)
        return I
    def merge(s, o, M=Matrix()):
        mp = {v: s.bm.verts.new(M @ v.co) for v in o.bm.verts}
        for f in o.bm.faces:
            try: g = s.bm.faces.new([mp[v] for v in f.verts])
            except ValueError: continue
            c, e = o.pal[f[o.L]]
            k = (c, e)
            if k not in s.pal: s.pal.append(k)
            g[s.L] = s.pal.index(k); g.smooth = f.smooth
    def arrays(s, name, angle=38, recalc=False):
        """滑らかな法線つきの三角形配列 (three.js座標: x, z, -y)"""
        bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=2e-5)
        if recalc: bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
        bmesh.ops.triangulate(s.bm, faces=s.bm.faces); me = bpy.data.meshes.new(name); s.bm.to_mesh(me); mi = np.array([f[s.L] for f in s.bm.faces]); me.set_sharp_from_angle(angle=math.radians(angle))
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        n = len(me.loops); vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[vi]; no = np.empty(n*3); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3)
        C = np.array([p[0] for p in s.pal])[mi].repeat(3, 0); E = np.array([p[1] for p in s.pal])[mi].repeat(3)
        at = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); at.data.foreach_set("color_srgb", np.column_stack([C, np.ones(n)]).ravel().astype(np.float32))
        sw = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]); return sw(co), sw(no), C, E, o
def rounded(P, r=.04, k=2):
    """凸多角形の角を丸める"""
    P = [np.array(p, float) for p in P]; o = []
    for i, p in enumerate(P):
        a, b = P[i-1]-p, P[(i+1)%len(P)]-p; la, lb = np.hypot(*a), np.hypot(*b); q = min(r, la*.4, lb*.4); A, B = p+a/la*q, p+b/lb*q
        for t in np.linspace(0, 1, k+1): o.append((1-t)**2*A+2*t*(1-t)*p+t*t*B)
    return o
def pack(parts, path):
    """{名前: arrays()} → 量子化した1ファイル(先頭に長さ+JSON目次)"""
    import json, struct
    H, B = {}, b""
    for k, (p, n, c, e, *_ ) in parts.items():
        s = float(abs(p).max())/32000; q = np.column_stack([np.round(p/s), np.round(n*32000/256)*256//256, np.round(c*255), e]).astype(np.int32); u, iv = np.unique(q, axis=0, return_inverse=True); iv = iv.ravel(); big = len(u) > 65535
        v = np.zeros((len(u), 4), np.int16); v[:, :3] = u[:, :3]; m = np.zeros((len(u), 4), np.int8); m[:, :3] = np.clip(u[:, 3:6], -127, 127); x = u[:, 6:10].astype(np.uint8); I = iv.astype(np.uint32 if big else np.uint16).tobytes(); I += b"\0"*(-len(I)%4)
        H[k] = dict(o=len(B), v=len(u), i=len(iv), s=s, b=int(big)); B += v.tobytes()+m.tobytes()+x.tobytes()+I; print("PART", k, len(iv)//3, "tris", len(u), "verts")
    J = json.dumps(H).encode(); J += b" "*(-(len(J)+4)%4); open(path, "wb").write(struct.pack("<I", len(J))+J+B)
