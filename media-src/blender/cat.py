"""Oscar's cat mark as a soft, glossy black sculpture with glowing white eyes.

An inflated height field: the logo's exact outline (Bezier, Chaikin-rounded),
a quarter-circle edge profile so the rim reads as a real rounded edge, edge
vertices snapped onto the outline for a crisp silhouette, mirrored for the
back and subdivided. Shared by the film scenes.
"""
import bpy, bmesh, math
import common as C

HEAD = [
    (17, 47), (15, 37, 16, 28, 20, 19), (27, 24, 33, 29, 40, 32), (48, 30, 56, 30, 63, 32),
    (67, 26, 72, 20, 78, 15), (83, 25, 87, 37, 88, 49), (90, 66, 84, 81, 68, 87),
    (56, 92, 41, 92, 30, 86), (19, 80, 14, 63, 17, 47),
]
EYES = ((40, 64), (66, 57))


def _outline():
    pts = []
    p0 = HEAD[0]
    for seg in HEAD[1:]:
        a, b, c, d = p0, seg[0:2], seg[2:4], seg[4:6]
        for i in range(24):
            t = i / 24
            pts.append(tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t * t * c[k] + t ** 3 * d[k] for k in (0, 1)))
        p0 = d
    # Chaikin corner-cutting rounds the needle-sharp ear tips by a hair so the
    # surface can close cleanly there.
    for _ in range(2):
        n = len(pts)
        pts = [q for i in range(n) for q in (
            tuple(0.75 * pts[i][k] + 0.25 * pts[(i + 1) % n][k] for k in (0, 1)),
            tuple(0.25 * pts[i][k] + 0.75 * pts[(i + 1) % n][k] for k in (0, 1)),
        )]
    return [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]


SEGS = _outline()


def _inside(x, y):
    c = False
    for (x1, y1), (x2, y2) in SEGS:
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _nearest(x, y):
    best, bp = 1e9, (x, y)
    for (x1, y1), (x2, y2) in SEGS:
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        px, py = x1 + t * dx, y1 + t * dy
        d = (x - px) ** 2 + (y - py) ** 2
        if d < best:
            best, bp = d, (px, py)
    return best ** 0.5, bp


def build(base_z, size=4.4, thick=1.1, tilt=-14.0, turn=-22.0, eye_strength=28.0, step=0.5, film=True):
    """Builds the cat standing on z=base_z, centred on x=y=0, facing -Y.
    size: metres per 100 logo units. Returns (cat_object, centre_z)."""
    fall = 18.0
    tl = math.radians(tilt)

    def to_world(x, y):
        X, Z = (x - 52) / 100 * size, (56 - y) / 100 * size
        c, s = math.cos(tl), math.sin(tl)
        return (X * c + Z * s, -X * s + Z * c + size * 0.5 + base_z)

    def depth_at(x, y):
        t = min(1.0, _nearest(x, y)[0] / fall)
        return thick * math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2))

    xs = [10 + i * step for i in range(int(85 / step))]
    ys = [10 + j * step for j in range(int(85 / step))]
    inside = {(i, j) for j, y in enumerate(ys) for i, x in enumerate(xs) if _inside(x, y)}
    bm = bmesh.new()
    grid = {}
    for (i, j) in inside:
        x, y = xs[i], ys[j]
        edge = any((i + di, j + dj) not in inside for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)))
        if edge:
            x, y = _nearest(x, y)[1]
            d = 0.0
        else:
            d = depth_at(x, y)
        wx, wz = to_world(x, y)
        grid[(i, j)] = bm.verts.new((wx, -d, wz))
    for (i, j) in inside:
        q = [grid.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
        if all(q):
            bm.faces.new(q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.03)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.01)
    me = bpy.data.meshes.new('Cat')
    bm.to_mesh(me)
    bm.free()
    cat = bpy.data.objects.new('Cat', me)
    bpy.context.collection.objects.link(cat)
    mir = cat.modifiers.new('Back', 'MIRROR')
    mir.use_axis = (False, True, False)
    mir.use_mirror_merge = True
    mir.merge_threshold = 0.01
    sub = cat.modifiers.new('Subdiv', 'SUBSURF')
    sub.levels = sub.render_levels = 2
    for p in cat.data.polygons:
        p.use_smooth = True
    finish = {'Coat Weight': 1.0, 'Coat Roughness': 0.03}
    if film:
        finish.update({'Thin Film Thickness': 280.0, 'Thin Film IOR': 1.33})
    cat.data.materials.append(C.mat('GlossBlack', (0.004, 0.004, 0.005), 0.0, 0.14 if film else 0.2, **finish))
    eye_mat = C.emit('EyeWhite', (1, 1, 1), eye_strength)
    for ex, ey in EYES:
        wx, wz = to_world(ex, ey)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=6.0 / 100 * size, location=(wx, -depth_at(ex, ey) - 0.02, wz), segments=48, ring_count=24)
        e = bpy.context.active_object
        e.name = 'Eye'
        e.scale = (1, 0.3, 1)
        e.data.materials.append(eye_mat)
        for p in e.data.polygons:
            p.use_smooth = True
        e.parent = cat  # attached before the turn so they stay on the face
    cat.rotation_euler = (0, 0, math.radians(turn))
    return cat, base_z + size * 0.5


def build_badge(base_z, size=4.4, thick=0.2, edge=0.12, tilt=-14.0, turn=-22.0, eye_strength=28.0):
    """The cat as a 3D badge: the logo's exact outline extruded into a slab
    with a flat face and a perfectly round bevelled rim (a Blender curve, so
    the silhouette is mathematically clean from every angle). Stands on
    z=base_z facing -Y. Returns (object, centre_z)."""
    cu = bpy.data.curves.new('CatBadge', 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = thick
    cu.bevel_mode = 'ROUND'
    cu.bevel_depth = edge
    cu.bevel_resolution = 10
    # The rim grows outward by `edge` (2-3% of the size); shrinking inward would
    # blunt the sharp ear tips.
    cu.resolution_u = 2
    sp = cu.splines.new('POLY')
    pts = [a for a, _ in SEGS]
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = ((x - 52) / 100 * size, (56 - y) / 100 * size, 0.0, 1.0)
    sp.use_cyclic_u = True
    sp.use_smooth = True
    cat = bpy.data.objects.new('Cat', cu)
    bpy.context.collection.objects.link(cat)
    # Stand it up (curve +Z faces the camera, -Y), roll it by the logo's tilt,
    # then turn it a little toward the opening camera.
    cat.rotation_euler = (math.pi / 2, math.radians(tilt), math.radians(turn))
    cat.location = (0, 0, base_z + size * 0.5)
    cat.data.materials.append(C.mat('GlossBlack', (0.004, 0.004, 0.005), 0.0, 0.2,
                                    **{'Coat Weight': 1.0, 'Coat Roughness': 0.03}))
    eye_mat = C.emit('EyeWhite', (1, 1, 1), eye_strength)
    front = thick + edge + 0.012   # the flat face sits at extrude + bevel depth
    for ex, ey in EYES:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=6.0 / 100 * size, segments=64, ring_count=32)
        e = bpy.context.active_object
        e.name = 'Eye'
        e.data.materials.append(eye_mat)
        for p in e.data.polygons:
            p.use_smooth = True
        e.parent = cat
        e.location = ((ex - 52) / 100 * size, (56 - ey) / 100 * size, front)
        e.scale = (1, 1, 0.22)
    return cat, base_z + size * 0.5


def lowest_z(obj):
    """Lowest world-space point of an object after modifiers (mesh or curve)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    z = min((ev.matrix_world @ v.co).z for v in me.vertices)
    ev.to_mesh_clear()
    return z
