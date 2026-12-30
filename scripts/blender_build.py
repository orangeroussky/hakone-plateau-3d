"""Blender(-b)で実行: build.npz から PBR マテリアル別メッシュを組み public/hakone_yumoto.glb を Draco 出力"""
import bpy, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent; D = ROOT/"data"; Z = np.load(D/"build.npz")
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name, col, rough, metal=0, img=None, emis=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emis: b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = 1
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(D/img)); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m
M = {
 "terrain_core": mat("terrain_core", (1, 1, 1), .95, img="class_core.png"), "terrain_outer": mat("terrain_outer", (1, 1, 1), .97, img="class_outer.png"),
 "roof_core": mat("roof_core", (1, 1, 1), .72, img="roof_core.png"), "roof_outer": mat("roof_outer", (1, 1, 1), .75, img="roof_outer.png"),
 "roof_plain": mat("roof_plain", (.11, .115, .12), .7),
 "wall": mat("wall_window_emissive", (.72, .68, .6), .82, emis=(.02, .012, .005)),   # 窓明かりはWeb側シェーダーで時間制御
 "glass": mat("glass_rail", (.2, .35, .34), .1), "detail": mat("detail_parts", (.5, .48, .44), .7),
 "paint": mat("road_paint", (.8, .8, .78), .8), "walk": mat("sidewalk", (.4, .36, .3), .9), "road": mat("road_asphalt", (.085, .087, .092), .93), "water": mat("water", (.03, .09, .085), .08), "bridge_deck": mat("bridge_deck", (.11, .11, .115), .9),
 "lane": mat("lane", (.4, .38, .34), .9), "mason": mat("mason", (.4, .4, .38), .9), "hfloor": mat("hall_floor", (1, 0, 1), 1), "collider": mat("collider", (1, 0, 1), 1),
 "bridge_side": mat("bridge_concrete", (.46, .45, .42), .85), "rail_bed": mat("rail_ballast", (.22, .19, .165), 1), "rail": mat("rail_steel", (.4, .38, .36), .35, .9)}
for name, m in M.items():
    p = Z[name+"_p"].reshape(-1, 3); layers = [Z[name+s].reshape(-1, 2) for s in ("_uv", "_uv2", "_uv3") if name+s in Z]
    _, ix, iv = np.unique(np.round(p*1000).astype(np.int64), axis=0, return_index=True, return_inverse=True); iv = iv.ravel(); f = iv.reshape(-1, 3)
    ok = (f[:, 0] != f[:, 1])&(f[:, 1] != f[:, 2])&(f[:, 0] != f[:, 2]); f = f[ok]; lp = np.repeat(ok, 3)
    me = bpy.data.meshes.new(name); me.vertices.add(len(ix)); me.vertices.foreach_set("co", p[ix].ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
    for i, l in enumerate(layers): me.uv_layers.new(name=f"UV{i}").data.foreach_set("uv", l[lp].ravel().astype(np.float32))
    me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.full(len(f), name in ("terrain_core", "terrain_outer", "road", "walk", "water", "rail_bed", "lane")))
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); print("OBJ", name, len(ix), len(f))
bpy.ops.wm.save_as_mainfile(filepath=str(D/"hakone.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/"public/hakone_yumoto.glb"), export_format="GLB", export_yup=True, export_texcoords=True, export_normals=True, export_materials="EXPORT", export_image_format="WEBP", export_image_quality=90,
  export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=18, export_draco_normal_quantization=10, export_draco_texcoord_quantization=16)
