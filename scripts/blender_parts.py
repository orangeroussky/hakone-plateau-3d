"""Blender(-b)で部品を造形。 -- 名前,名前: その部品だけ作り data/parts/*.npz へ / -- pack: まとめて public/parts.bin と data/parts.blend"""
import sys, pathlib; ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT/"scripts"))
from parts_lib import *; import parts_cars, parts_cars2, parts_bridge, parts_items, parts_station, parts_sounji, parts_hall, parts_falls, parts_garden, parts_takumi, parts_kagosei, parts_yudeck, parts_pond, parts_taki, parts_back, parts_guard
A = sys.argv[sys.argv.index("--")+1]; C = ROOT/"data/parts"; C.mkdir(exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
JOBS = {**{n: (lambda hi, S=S: parts_cars.vehicle(S, hi)) for n, S in parts_cars.CARS.items()}, **parts_cars2.JOBS, **parts_bridge.JOBS, **parts_items.JOBS, **parts_station.JOBS, **parts_sounji.JOBS, **parts_hall.JOBS, **parts_falls.JOBS, **parts_garden.JOBS, **parts_takumi.JOBS, **parts_kagosei.JOBS, **parts_yudeck.JOBS, **parts_pond.JOBS, **parts_taki.JOBS, **parts_back.JOBS, **parts_guard.JOBS}
if A != "pack":
    for n in A.split(","):
        for hi in (True, False): p, no, c, e, o = JOBS[n](hi).arrays(n); np.savez(C/f"{n}{'' if hi else '_lo'}.npz", p=p, n=no, c=c, e=e); print("OK", n)
    sys.exit()
OUT = {}; X = 0
m = bpy.data.materials.new("parts"); m.use_nodes = True; t = m.node_tree; a = t.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); t.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .35
for n in JOBS:
    for k in (n, n+"_lo"):
        Z = np.load(C/f"{k}.npz"); OUT[k] = (Z["p"], Z["n"], Z["c"], Z["e"])
        if k == n:
            p = Z["p"]; q = np.column_stack([p[:, 0], -p[:, 2], p[:, 1]]); me = bpy.data.meshes.new(n); me.from_pydata(q.tolist(), [], np.arange(len(q)).reshape(-1, 3).tolist()); at = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); at.data.foreach_set("color_srgb", np.column_stack([Z["c"], np.ones(len(q))]).ravel().astype(np.float32)); me.materials.append(m); o = bpy.data.objects.new(n, me); w = np.ptp(q[:, 0]); o.location.x = X+w/2; X += w+3; bpy.context.scene.collection.objects.link(o)
pack(OUT, ROOT/"public/parts.bin"); import gzip; (ROOT/"public/parts.bin.gz").write_bytes(gzip.compress((ROOT/"public/parts.bin").read_bytes(), 9, mtime=0)); (ROOT/"public/parts.bin").unlink(); bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"data/parts.blend"), compress=True)
