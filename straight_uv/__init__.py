bl_info = {
    "name": "Straight UV",
    "author": "NoelHuang",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "3D Viewport > Sidebar (N) > Straight UV",
    "description": "Project each selected face along its own normal and lay all faces out in one straight UV strip",
    "category": "UV",
}

import math

import bmesh
import bpy
from mathutils import Vector

EPS = 1e-9


class StraightUVSettings(bpy.types.PropertyGroup):
    direction: bpy.props.EnumProperty(
        name="Direction",
        items=[("HORIZONTAL", "Horizontal", "Faces left to right"),
               ("VERTICAL", "Vertical", "Faces top to bottom")],
        default="HORIZONTAL")
    spacing: bpy.props.FloatProperty(
        name="Spacing", default=0.0, min=0.0, soft_max=0.5, precision=4,
        description="Gap between faces in UV units (0 = continuous strip)")
    alignment: bpy.props.EnumProperty(
        name="Alignment",
        items=[("BOTTOM", "Bottom", "Align faces on the low edge (left edge when vertical)"),
               ("CENTER", "Center", "Center faces on the strip axis"),
               ("TOP", "Top", "Align faces on the high edge (right edge when vertical)")],
        default="BOTTOM")
    rotation: bpy.props.EnumProperty(
        name="Rotation",
        items=[("AUTO", "Automatic", "Longest side along the strip"),
               ("AUTO_90", "Automatic + 90°", "Automatic orientation rotated by 90°"),
               ("UPRIGHT", "Keep Upright (World Up)",
                "World Z points up in UV for every face, so connected walls keep the same "
                "rotation whatever their width. Flat faces use world Y as up")],
        default="AUTO")
    scale_mode: bpy.props.EnumProperty(
        name="Scale Mode",
        items=[("TEXEL", "Preserve Texel Density", "1 world unit = 1 UV unit for every face"),
               ("HEIGHT", "Uniform Height", "Scale every face to the same strip thickness")],
        default="TEXEL")
    normalize: bpy.props.BoolProperty(
        name="Normalize to 0-1 UV Space", default=True,
        description="Uniformly scale the finished strip to fit the 0-1 tile")
    reverse: bpy.props.BoolProperty(name="Reverse Order", default=False)


def _newell_normal(pts):
    n = Vector((0.0, 0.0, 0.0))
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


def project_upright(world_pts):
    """Project onto the face plane with world Z (or Y for flat faces) as UV up."""
    n = _newell_normal(world_pts)
    if n.length < EPS:
        return None
    n.normalize()
    up = Vector((0.0, 0.0, 1.0))
    if abs(n.dot(up)) > 0.999:
        up = Vector((0.0, 1.0, 0.0))
    b = (up - n * up.dot(n)).normalized()
    t = b.cross(n)  # right handed (t, b, n): no mirrored islands
    pts = [Vector((p.dot(t), p.dot(b))) for p in world_pts]
    minx = min(p.x for p in pts)
    miny = min(p.y for p in pts)
    out = [Vector((p.x - minx, p.y - miny)) for p in pts]
    if max(p.y for p in out) < EPS or max(p.x for p in out) < EPS:
        return None
    return out


def project_face(world_pts, rotate_90=False):
    """Orthographic projection of one polygon onto its own plane.

    Returns 2D points (same order as input) rotated so the minimum-area
    bounding rectangle is axis aligned with its long side on X, translated
    to start at (0, 0). Returns None for degenerate faces.
    """
    n = _newell_normal(world_pts)
    if n.length < EPS:
        return None
    n.normalize()
    # stable in-plane basis from the longest edge; (t, b, n) is right handed
    # so the UV winding matches the face normal (no mirrored islands)
    count = len(world_pts)
    edges = [world_pts[(i + 1) % count] - world_pts[i] for i in range(count)]
    t = max(edges, key=lambda e: e.length).copy()
    t -= n * t.dot(n)
    if t.length < EPS:
        return None
    t.normalize()
    b = n.cross(t)
    pts = [Vector((p.dot(t), p.dot(b))) for p in world_pts]

    # rotating calipers over polygon edges: pick the edge direction that gives
    # the smallest bounding box; rectangles come out exactly axis aligned
    best = None
    for i in range(count):
        d = pts[(i + 1) % count] - pts[i]
        if d.length < EPS:
            continue
        ang = -math.atan2(d.y, d.x)
        c, s = math.cos(ang), math.sin(ang)
        rot = [Vector((c * p.x - s * p.y, s * p.x + c * p.y)) for p in pts]
        xs = [p.x for p in rot]
        ys = [p.y for p in rot]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        if w < h:  # long side along X
            rot = [Vector((-p.y, p.x)) for p in rot]
            w, h = h, w
        key = (round(w * h, 9), -w)
        if best is None or key < best[0]:
            best = (key, rot)
    if best is None:
        return None
    rot = best[1]
    if rotate_90:
        rot = [Vector((-p.y, p.x)) for p in rot]
    minx = min(p.x for p in rot)
    miny = min(p.y for p in rot)
    out = [Vector((p.x - minx, p.y - miny)) for p in rot]
    if max(p.y for p in out) < EPS or max(p.x for p in out) < EPS:
        return None
    return out


def layout(islands, s):
    """islands: list of 2D point lists, each starting at (0,0). Returns new lists."""
    vertical = s.direction == "VERTICAL"
    if vertical:  # rotate +90, lay out along X, rotate -90: pure rotations, no mirroring
        islands = [[Vector((-p.y, p.x)) for p in isl] for isl in islands]
        islands = [[p - Vector((min(q.x for q in isl), 0.0)) for p in isl] for isl in islands]
    sizes = [(max(p.x for p in isl), max(p.y for p in isl)) for isl in islands]

    if s.scale_mode == "HEIGHT":
        islands = [[p / h for p in isl] for isl, (w, h) in zip(islands, sizes)]
        sizes = [(w / h, 1.0) for w, h in sizes]

    n = len(islands)
    gaps = s.spacing * (n - 1)
    total = sum(w for w, _ in sizes)
    thick = max(h for _, h in sizes)
    scale = 1.0
    if s.normalize:
        avail = 1.0 - gaps
        if avail <= EPS:
            raise ValueError("Spacing too large to fit the strip in 0-1 UV space")
        scale = min(avail / total, 1.0 / thick)

    out, x = [], 0.0
    for isl, (w, h) in zip(islands, sizes):
        if s.alignment == "BOTTOM":
            y0 = 0.0
        elif s.alignment == "TOP":
            y0 = (thick - h) * scale
        else:
            y0 = (thick - h) * scale * 0.5
        out.append([Vector((x + p.x * scale, y0 + p.y * scale)) for p in isl])
        x += w * scale + s.spacing

    if vertical:
        span = max(p.x for isl in out for p in isl)
        out = [[Vector((p.y, span - p.x)) for p in isl] for isl in out]
    return out


class UV_OT_straight_unwrap(bpy.types.Operator):
    bl_idname = "uv.straight_unwrap"
    bl_label = "Straight Unwrap"
    bl_description = "Project each selected face along its own normal and arrange them in one straight strip"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.mode == "EDIT_MESH"

    def execute(self, context):
        s = context.scene.straight_uv
        objs = [o for o in context.objects_in_mode_unique_data if o.type == "MESH"]
        jobs, skipped = [], 0  # (bm, uv_layer, face, uv_points)
        bms = {}
        for ob in sorted(objs, key=lambda o: o.name):
            bm = bmesh.from_edit_mesh(ob.data)
            bm.faces.ensure_lookup_table()
            sel = [f for f in bm.faces if f.select]
            if not sel:
                continue
            uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
            bms[ob] = bm
            hist = [e for e in bm.select_history if isinstance(e, bmesh.types.BMFace) and e.select]
            rest = [f for f in sel if f not in set(hist)]
            mw = ob.matrix_world
            for f in hist + rest:  # click order first, then index order
                wp = [mw @ l.vert.co for l in f.loops]
                pts = project_upright(wp) if s.rotation == "UPRIGHT" else project_face(wp, s.rotation == "AUTO_90")
                if pts is None:
                    skipped += 1
                    continue
                jobs.append((uv, f, pts))

        if not jobs:
            self.report({"ERROR"}, "No valid selected faces (select faces in Edit Mode)")
            return {"CANCELLED"}
        if s.reverse:
            jobs.reverse()
        try:
            placed = layout([j[2] for j in jobs], s)
        except ValueError as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}

        # write per loop: adjacent faces get separate islands, unselected loops untouched
        for (uv, f, _), pts in zip(jobs, placed):
            for loop, p in zip(f.loops, pts):
                loop[uv].uv = p
        for ob in bms:
            bmesh.update_edit_mesh(ob.data, loop_triangles=False, destructive=False)

        msg = f"Straight Unwrap: {len(jobs)} face(s)"
        if skipped:
            self.report({"WARNING"}, msg + f", skipped {skipped} degenerate face(s)")
        else:
            self.report({"INFO"}, msg)
        return {"FINISHED"}


class VIEW3D_PT_straight_uv(bpy.types.Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Straight UV"
    bl_label = "Straight UV"

    def draw(self, context):
        s = context.scene.straight_uv
        col = self.layout.column()
        col.operator(UV_OT_straight_unwrap.bl_idname, icon="UV")
        col.separator()
        col.prop(s, "direction")
        col.prop(s, "spacing")
        col.prop(s, "alignment")
        col.prop(s, "rotation")
        col.prop(s, "scale_mode")
        col.prop(s, "normalize")
        col.prop(s, "reverse")
        if context.mode != "EDIT_MESH":
            col.label(text="Enter Edit Mode and select faces", icon="INFO")


classes = (StraightUVSettings, UV_OT_straight_unwrap, VIEW3D_PT_straight_uv)


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.straight_uv = bpy.props.PointerProperty(type=StraightUVSettings)


def unregister():
    del bpy.types.Scene.straight_uv
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
