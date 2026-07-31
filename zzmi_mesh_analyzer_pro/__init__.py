
bl_info = {
    "name": "ZZMI Mesh Analyzer Pro",
    "author": "OpenAI + more32",
    "version": (0, 2, 0),
    "blender": (3, 6, 0),
    "location": "3D View > Sidebar > ZZMI Pro",
    "description": "Mesh coordinate, deformation, contact, clipping, and weight analysis for ZZMI/XXMI workflows",
    "category": "3D View",
}

import bpy
import bmesh
import csv
import json
import math
import os
from mathutils import Vector
from mathutils.kdtree import KDTree
from bpy.props import (
    StringProperty, BoolProperty, FloatProperty,
    PointerProperty, EnumProperty,
)
from bpy.types import Operator, Panel, PropertyGroup


def safe_name(name):
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name)


def world_co(obj, co):
    return obj.matrix_world @ co


def get_mesh_objects(context):
    return [o for o in context.selected_objects if o.type == "MESH"]


def selected_indices(obj):
    if obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(obj.data)
        return [v.index for v in bm.verts if v.select]
    return [v.index for v in obj.data.vertices if v.select]


def bounds_from_coords(coords):
    if not coords:
        return None
    xs, ys, zs = zip(*[(c.x, c.y, c.z) for c in coords])
    return {
        "min": [min(xs), min(ys), min(zs)],
        "max": [max(xs), max(ys), max(zs)],
        "size": [max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)],
        "center": [
            (max(xs)+min(xs))/2,
            (max(ys)+min(ys))/2,
            (max(zs)+min(zs))/2,
        ],
    }


def boundary_vertices(obj):
    edge_use = {}
    for poly in obj.data.polygons:
        for edge in poly.edge_keys:
            edge_use[edge] = edge_use.get(edge, 0) + 1
    return sorted({i for edge, count in edge_use.items() if count == 1 for i in edge})


def group_weights(obj):
    names = {g.index: g.name for g in obj.vertex_groups}
    result = {}
    for v in obj.data.vertices:
        for g in v.groups:
            result.setdefault(names.get(g.group, str(g.group)), []).append(
                {"vertex": v.index, "weight": float(g.weight)}
            )
    return result


def spatial_bands(obj, axis, step):
    axis_idx = {"X": 0, "Y": 1, "Z": 2}[axis]
    coords = [world_co(obj, v.co) for v in obj.data.vertices]
    if not coords:
        return []
    values = [c[axis_idx] for c in coords]
    start = math.floor(min(values) / step) * step
    end = max(values)
    bands = []
    current = start
    while current <= end + step:
        ids = [i for i, c in enumerate(coords) if current <= c[axis_idx] < current + step]
        if ids:
            band_coords = [coords[i] for i in ids]
            item = bounds_from_coords(band_coords)
            item.update({
                "axis": axis,
                "start": current,
                "end": current + step,
                "count": len(ids),
                "vertex_indices": ids,
            })
            bands.append(item)
        current += step
    return bands


def nearest_rows(source_obj, target_obj):
    target_coords = [world_co(target_obj, v.co) for v in target_obj.data.vertices]
    kd = KDTree(len(target_coords))
    for i, co in enumerate(target_coords):
        kd.insert(co, i)
    kd.balance()

    rows = []
    for v in source_obj.data.vertices:
        source = world_co(source_obj, v.co)
        target, target_index, distance = kd.find(source)
        rows.append({
            "source_vertex": v.index,
            "target_vertex": int(target_index),
            "distance": float(distance),
            "source": [source.x, source.y, source.z],
            "target": [target.x, target.y, target.z],
        })
    return rows


def delta_rows(source_obj, reference_obj):
    ref_coords = [world_co(reference_obj, v.co) for v in reference_obj.data.vertices]
    kd = KDTree(len(ref_coords))
    for i, co in enumerate(ref_coords):
        kd.insert(co, i)
    kd.balance()

    rows = []
    for v in source_obj.data.vertices:
        co = world_co(source_obj, v.co)
        ref, ref_index, distance = kd.find(co)
        delta = co - ref
        rows.append({
            "source_vertex": v.index,
            "reference_vertex": int(ref_index),
            "match_distance": float(distance),
            "delta_x": float(delta.x),
            "delta_y": float(delta.y),
            "delta_z": float(delta.z),
            "delta_length": float(delta.length),
        })
    return rows


class ZZMIProSettings(PropertyGroup):
    output_dir: StringProperty(name="Output Folder", subtype="DIR_PATH", default="//ZZMI_Analysis")
    band_axis: EnumProperty(
        name="Band Axis",
        items=[("X", "X", ""), ("Y", "Y", ""), ("Z", "Z", "")],
        default="Z",
    )
    band_step: FloatProperty(name="Band Step", default=0.02, min=0.001, max=1.0)
    compare_target: PointerProperty(
        name="Contact Target", type=bpy.types.Object,
        poll=lambda self, obj: obj.type == "MESH"
    )
    reference_target: PointerProperty(
        name="Reference Mesh", type=bpy.types.Object,
        poll=lambda self, obj: obj.type == "MESH"
    )
    export_vertices: BoolProperty(name="All Vertices CSV", default=True)
    export_selected: BoolProperty(name="Selected Vertices CSV", default=True)
    export_weights: BoolProperty(name="Vertex Groups / Weights", default=True)
    export_boundaries: BoolProperty(name="Boundary Vertices", default=True)
    export_contact: BoolProperty(name="Nearest Contact CSV", default=True)
    export_delta: BoolProperty(name="Reference Delta CSV", default=True)


class ZZMI_OT_export_pro(Operator):
    bl_idname = "zzmi.export_pro_analysis"
    bl_label = "Export Pro Analysis"
    bl_options = {"REGISTER"}

    def execute(self, context):
        settings = context.scene.zzmi_pro
        objects = get_mesh_objects(context)
        if not objects:
            self.report({"ERROR"}, "Select at least one mesh object")
            return {"CANCELLED"}

        out_dir = bpy.path.abspath(settings.output_dir)
        os.makedirs(out_dir, exist_ok=True)
        summary = {"blend_file": bpy.data.filepath, "scene": context.scene.name, "objects": []}

        for obj in objects:
            name = safe_name(obj.name)
            coords = [world_co(obj, v.co) for v in obj.data.vertices]
            selected = selected_indices(obj)
            selected_coords = [coords[i] for i in selected if i < len(coords)]

            item = {
                "name": obj.name,
                "vertex_count": len(obj.data.vertices),
                "edge_count": len(obj.data.edges),
                "polygon_count": len(obj.data.polygons),
                "bounds_world": bounds_from_coords(coords),
                "selected_count": len(selected),
                "selected_bounds_world": bounds_from_coords(selected_coords),
                "boundary_vertices": boundary_vertices(obj) if settings.export_boundaries else [],
                "spatial_bands": spatial_bands(obj, settings.band_axis, settings.band_step),
                "materials": [m.name if m else None for m in obj.data.materials],
            }
            if settings.export_weights:
                item["vertex_groups"] = group_weights(obj)
            summary["objects"].append(item)

            if settings.export_vertices:
                with open(os.path.join(out_dir, f"{name}_vertices.csv"), "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.writer(f)
                    w.writerow(["index", "local_x", "local_y", "local_z", "world_x", "world_y", "world_z"])
                    for v, wc in zip(obj.data.vertices, coords):
                        w.writerow([v.index, v.co.x, v.co.y, v.co.z, wc.x, wc.y, wc.z])

            if settings.export_selected:
                with open(os.path.join(out_dir, f"{name}_selected_vertices.csv"), "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.writer(f)
                    w.writerow(["index", "local_x", "local_y", "local_z", "world_x", "world_y", "world_z"])
                    for i in selected:
                        v = obj.data.vertices[i]
                        wc = coords[i]
                        w.writerow([i, v.co.x, v.co.y, v.co.z, wc.x, wc.y, wc.z])

            with open(os.path.join(out_dir, f"{name}_spatial_bands_{settings.band_axis.lower()}.csv"),
                      "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["start", "end", "count", "min_x", "min_y", "min_z",
                            "max_x", "max_y", "max_z", "size_x", "size_y", "size_z"])
                for band in item["spatial_bands"]:
                    w.writerow([
                        band["start"], band["end"], band["count"],
                        *band["min"], *band["max"], *band["size"],
                    ])

            if settings.compare_target and settings.compare_target != obj and settings.export_contact:
                rows = nearest_rows(obj, settings.compare_target)
                target_name = safe_name(settings.compare_target.name)
                with open(os.path.join(out_dir, f"{name}_to_{target_name}_nearest.csv"),
                          "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.writer(f)
                    w.writerow(["source_vertex", "target_vertex", "distance",
                                "source_x", "source_y", "source_z",
                                "target_x", "target_y", "target_z"])
                    for row in rows:
                        w.writerow([
                            row["source_vertex"], row["target_vertex"], row["distance"],
                            *row["source"], *row["target"],
                        ])

            if settings.reference_target and settings.reference_target != obj and settings.export_delta:
                rows = delta_rows(obj, settings.reference_target)
                ref_name = safe_name(settings.reference_target.name)
                with open(os.path.join(out_dir, f"{name}_vs_{ref_name}_delta.csv"),
                          "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.writer(f)
                    w.writerow(["source_vertex", "reference_vertex", "match_distance",
                                "delta_x", "delta_y", "delta_z", "delta_length"])
                    for row in rows:
                        w.writerow([
                            row["source_vertex"], row["reference_vertex"], row["match_distance"],
                            row["delta_x"], row["delta_y"], row["delta_z"], row["delta_length"],
                        ])

        with open(os.path.join(out_dir, "ZZMI_analysis_summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        self.report({"INFO"}, f"Analysis exported to {out_dir}")
        return {"FINISHED"}


class ZZMI_PT_pro_panel(Panel):
    bl_label = "ZZMI Mesh Analyzer Pro"
    bl_idname = "ZZMI_PT_mesh_analyzer_pro"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "ZZMI Pro"

    def draw(self, context):
        layout = self.layout
        s = context.scene.zzmi_pro

        layout.prop(s, "output_dir")
        box = layout.box()
        box.label(text="Spatial Analysis")
        box.prop(s, "band_axis")
        box.prop(s, "band_step")

        box = layout.box()
        box.label(text="Mesh Relationships")
        box.prop(s, "compare_target")
        box.prop(s, "reference_target")

        box = layout.box()
        box.label(text="Exports")
        box.prop(s, "export_vertices")
        box.prop(s, "export_selected")
        box.prop(s, "export_weights")
        box.prop(s, "export_boundaries")
        box.prop(s, "export_contact")
        box.prop(s, "export_delta")

        layout.operator("zzmi.export_pro_analysis", icon="EXPORT")


classes = (ZZMIProSettings, ZZMI_OT_export_pro, ZZMI_PT_pro_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.zzmi_pro = PointerProperty(type=ZZMIProSettings)


def unregister():
    del bpy.types.Scene.zzmi_pro
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
