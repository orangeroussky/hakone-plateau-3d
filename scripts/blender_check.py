import bpy, sys, addon_utils
print("BL", bpy.app.version_string, "PY", sys.version.split()[0])
print("addons", [m.__name__ for m in addon_utils.modules() if 'mcp' in m.__name__.lower() or 'gltf' in m.__name__.lower()])
print("enabled", [a.module for a in bpy.context.preferences.addons])
import numpy; print("numpy", numpy.__version__)
print("gltf", hasattr(bpy.ops.export_scene, 'gltf'), 'draco' , 'export_draco_mesh_compression_enable' in bpy.ops.export_scene.gltf.get_rna_type().properties)
