bl_info = {
    "name": "Universal Hotkey",
    "author": "Vincent Ilagan",
    "version": (1, 0, 1),
    "blender": (4, 5, 3),
    "location": "View3D > Sidebar (N) > Keymap Presets & Preferences",
    "description": "Switch 3D navigation and common hotkeys to mimic Cinema4D, Maya, Houdini with Alt+Drag orbit/pan/zoom. Manual overrides included.",
    "warning": "",
    "wiki_url": "",
    "category": "User Interface",
}

import bpy
from bpy.props import EnumProperty, PointerProperty
from bpy.types import Operator, Panel, PropertyGroup

PRESETS = {
    "Blender Default": {
        ("3D View", "view3d.rotate"): ("MIDDLEMOUSE", []),
        ("3D View", "view3d.move"): ("MIDDLEMOUSE", ["SHIFT"]),
        ("3D View", "view3d.zoom"): ("MIDDLEMOUSE", ["CTRL"]),
        ("3D View", "view3d.select"): ("LEFTMOUSE", []),
    },
    "Cinema4D": {
        ("3D View", "view3d.rotate"): ("LEFTMOUSE", ["ALT"]),
        ("3D View", "view3d.move"): ("MIDDLEMOUSE", ["ALT"]),
        ("3D View", "view3d.zoom"): ("RIGHTMOUSE", ["ALT"]),
        ("3D View", "view3d.select"): ("LEFTMOUSE", []),
    },
    "Maya": {
        ("3D View", "view3d.rotate"): ("LEFTMOUSE", ["ALT"]),
        ("3D View", "view3d.move"): ("MIDDLEMOUSE", ["ALT"]),
        ("3D View", "view3d.zoom"): ("RIGHTMOUSE", ["ALT"]),
        ("3D View", "view3d.select"): ("LEFTMOUSE", []),
    },
    "Houdini": {
        ("3D View", "view3d.rotate"): ("LEFTMOUSE", ["ALT"]),
        ("3D View", "view3d.move"): ("MIDDLEMOUSE", ["ALT"]),
        ("3D View", "view3d.zoom"): ("RIGHTMOUSE", ["ALT"]),
        ("3D View", "view3d.select"): ("LEFTMOUSE", []),
    },
}

def ensure_addon_keyconfig(context):
    kc = context.window_manager.keyconfigs.addon
    if kc is None:
        kc = context.window_manager.keyconfigs.new(name="addon")
    return kc

def clear_keymap_items(km, ops_to_clear=None):
    removed = 0
    if ops_to_clear is None:
        return removed
    for kmi in list(km.keymap_items):
        if kmi.idname in ops_to_clear:
            km.keymap_items.remove(kmi)
            removed += 1
    return removed

def add_keymap_item(kc, keymap_name, op_id, key, modifiers):
    km = kc.keymaps.get(keymap_name) or kc.keymaps.new(name=keymap_name, space_type='VIEW_3D')
    kwargs = {'shift':'SHIFT' in modifiers, 'ctrl':'CTRL' in modifiers, 'alt':'ALT' in modifiers}
    for existing in list(km.keymap_items):
        if existing.idname == op_id:
            km.keymap_items.remove(existing)
    km.keymap_items.new(op_id, key, 'PRESS', **kwargs)

class UH_OT_ApplyPreset(Operator):
    bl_idname = "uh.apply_preset"
    bl_label = "Apply Keymap Preset"
    preset_name: EnumProperty(items=[(k,k,"") for k in PRESETS.keys()])
    def execute(self, context):
        preset = PRESETS.get(self.preset_name)
        if not preset:
            self.report({'ERROR'}, "Preset not found")
            return {'CANCELLED'}
        kc = ensure_addon_keyconfig(context)
        ops = set()
        for p in PRESETS.values():
            for (_, op) in p.keys():
                ops.add(op)
        for km in kc.keymaps:
            clear_keymap_items(km, ops_to_clear=ops)
        for (km_name, op_name), (mouse, mods) in preset.items():
            add_keymap_item(kc, km_name, op_name, mouse, mods)
        self.report({'INFO'}, f"Applied preset: {self.preset_name}")
        return {'FINISHED'}

class UH_OT_ResetAddonKeymaps(Operator):
    bl_idname = "uh.reset_addon_keymaps"
    bl_label = "Reset Addon Keymaps"
    def execute(self, context):
        kc = ensure_addon_keyconfig(context)
        ops = set()
        for p in PRESETS.values():
            for (_, op) in p.keys():
                ops.add(op)
        removed = 0
        for km in kc.keymaps:
            removed += clear_keymap_items(km, ops_to_clear=ops)
        self.report({'INFO'}, f"Removed {removed} addon keymaps")
        return {'FINISHED'}

class UH_OT_RestoreBlenderDefault(Operator):
    bl_idname = "uh.restore_blender_default"
    bl_label = "Restore Blender Default Keymap"
    def execute(self, context):
        bpy.ops.wm.keyconfig_restore()
        self.report({'INFO'}, "Blender default keymap restored")
        return {'FINISHED'}

class UH_Props(PropertyGroup):
    preset_enum: EnumProperty(name="Preset", items=[(k,k,"") for k in PRESETS.keys()], default="Blender Default")

class UH_PT_NPanel(Panel):
    bl_label = "Keymap Presets"
    bl_idname = "UH_PT_npanel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Keymaps"
    def draw(self, context):
        layout = self.layout
        props = context.scene.uh_props
        layout.prop(props, "preset_enum", text="Preset")
        layout.operator_menu_enum("uh.apply_preset", "preset_name", text="Apply")
        layout.operator("uh.reset_addon_keymaps", text="Reset Addon Keymaps")
        layout.operator("uh.restore_blender_default", text="Restore Blender Default")

classes = (UH_OT_ApplyPreset, UH_OT_ResetAddonKeymaps, UH_OT_RestoreBlenderDefault, UH_Props, UH_PT_NPanel)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.uh_props = PointerProperty(type=UH_Props)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    if hasattr(bpy.types.Scene, "uh_props"):
        del bpy.types.Scene.uh_props

if __name__ == "__main__":
    register()
