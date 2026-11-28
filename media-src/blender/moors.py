"""Blue hour on the moors: the homepage's scroll-driven opening film.

Oscar's cat mark stands as a soft, glossy black sculpture with glowing white
eyes on a scanned gritstone boulder above moorland valleys filled with low fog
(Snake Pass is the kind of place he describes). A real dusk sky (HDRI) lights
everything; the sun sits low behind the cat. As the page scrolls, the camera
starts close and low, swings past the cat and rises out over the sea of fog.

Assets: CC0 from Poly Haven, fetched by media-src/fetch-assets.sh.

    blender -b -P media-src/blender/moors.py -- [--preview] [--frames 1,90] [--save]
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

opt = C.cli()
A = os.path.join(C.HERE, '..', 'assets')
FRAMES = 240
sc = C.reset('moors', w=1600, h=900, fps=30, frames=FRAMES, samples=64)
sc.render.use_persistent_data = True  # scene stays in memory between frames
sc.render.motion_blur_shutter = 0.2
sc.cycles.volume_bounces = 1
sc.cycles.volume_max_steps = 256
random.seed(11)
sc.view_settings.exposure = -0.95  # blue hour: hold the sky down
PINK = (1.0, 0.37, 0.82)
CYAN = (0.21, 0.82, 1.0)

# ---------------------------------------------------------------- real dusk sky
sky_path = os.path.join(A, 'sky', 'kloppenheim_06_puresky_4k.hdr')
img = bpy.data.images.load(sky_path)
# Find the sun: the brightest pixel's direction in the equirectangular image.
w, h = img.size
px = img.pixels[:]
best, bi = -1.0, 0
for y in range(0, h, 4):
    row = y * w
    for x in range(0, w, 4):
        i = (row + x) * 4
        lum = px[i] * 0.2126 + px[i + 1] * 0.7152 + px[i + 2] * 0.0722
        if lum > best:
            best, bi = lum, row + x
sun_u = (bi % w) / w            # 0..1 across = azimuth
sun_v = (bi // w) / h           # 0..1 bottom..top = elevation
sun_az = (sun_u - 0.5) * 2 * math.pi
sun_el = (sun_v - 0.5) * math.pi
print('HDRI sun: u=%.3f v=%.3f az=%.1f el=%.1f' % (sun_u, sun_v, math.degrees(sun_az), math.degrees(sun_el)))
# Rotate the sky so the sun sits straight ahead of the opening camera (+Y).
SKY_ROT = math.pi / 2 - sun_az
nt = sc.world.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment')
env.image = img
mapn = nt.nodes.new('ShaderNodeMapping')
coord = nt.nodes.new('ShaderNodeTexCoord')
nt.links.new(coord.outputs['Generated'], mapn.inputs['Vector'])
nt.links.new(mapn.outputs['Vector'], env.inputs['Vector'])
mapn.inputs['Rotation'].default_value = (0, 0, SKY_ROT)
bg = nt.nodes['Background']
nt.links.new(env.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.45

sun = bpy.data.lights.new('Sun', 'SUN')
sun.energy = 2.2
sun.color = (1.0, 0.68, 0.48)
sun.angle = math.radians(2.0)
so = bpy.data.objects.new('Sun', sun)
bpy.context.collection.objects.link(so)
# Light travels from the sun (ahead, +Y, low) toward the camera.
el = max(math.radians(2.5), sun_el)
so.rotation_euler = (math.pi / 2 + el, 0, math.pi)

# ---------------------------------------------------------------- moorland ground (scanned moss, grass and rock)
def tex_mat(name, folder, base, scale):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes['Principled BSDF']
    tc = t.nodes.new('ShaderNodeTexCoord')
    mp = t.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    t.links.new(tc.outputs['Object'], mp.inputs['Vector'])

    def image(kind, colour=True):
        n = t.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.join(A, folder, f'{base}_{kind}_2k.jpg'))
        n.projection = 'BOX'
        n.projection_blend = 0.3
        if not colour:
            n.image.colorspace_settings.name = 'Non-Color'
        t.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n
    diff = image('diff')
    # Darken toward dusk and vary the tint in big patches (heather and grass).
    hsv = t.nodes.new('ShaderNodeHueSaturation')
    hsv.inputs['Value'].default_value = 0.55
    t.links.new(diff.outputs['Color'], hsv.inputs['Color'])
    # Steep faces read as bare rock: darker and greyer than the grassy flats.
    rockc = t.nodes.new('ShaderNodeHueSaturation')
    rockc.inputs['Saturation'].default_value = 0.25
    rockc.inputs['Value'].default_value = 0.42
    t.links.new(diff.outputs['Color'], rockc.inputs['Color'])
    geo = t.nodes.new('ShaderNodeNewGeometry')
    sepn = t.nodes.new('ShaderNodeSeparateXYZ')
    t.links.new(geo.outputs['Normal'], sepn.inputs[0])
    slope = t.nodes.new('ShaderNodeMapRange')
    slope.inputs['From Min'].default_value = 0.93
    slope.inputs['From Max'].default_value = 0.78
    t.links.new(sepn.outputs['Z'], slope.inputs['Value'])
    mixc = t.nodes.new('ShaderNodeMix')
    mixc.data_type = 'RGBA'
    t.links.new(slope.outputs[0], mixc.inputs['Factor'])
    t.links.new(hsv.outputs['Color'], mixc.inputs[6])
    t.links.new(rockc.outputs['Color'], mixc.inputs[7])
    t.links.new(mixc.outputs[2], b.inputs['Base Color'])
    rough = image('rough', False)
    t.links.new(rough.outputs['Color'], b.inputs['Roughness'])
    nor = image('nor_gl', False)
    nm = t.nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value = 1.2
    t.links.new(nor.outputs['Color'], nm.inputs['Color'])
    t.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m


ground = tex_mat('Moor', 'aerial_grass_rock', 'aerial_grass_rock', 0.06)


def ridge(name, size, z, strength, noise, loc):
    """Broad hill shapes plus a ridged-multifractal layer: sharp crests and
    erosion-like gullies, the way real upland terrain reads."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=560, y_subdivisions=560, size=size, location=(loc[0], loc[1], z))
    o = bpy.context.active_object
    o.name = name
    base = bpy.data.textures.new(name + 'Base', 'CLOUDS')
    base.noise_scale = noise
    base.noise_depth = 3
    d = o.modifiers.new('Hills', 'DISPLACE')
    d.texture = base
    d.strength = strength
    d.mid_level = 0.45
    d.texture_coords = 'GLOBAL'
    rid = bpy.data.textures.new(name + 'Ridges', 'MUSGRAVE')
    rid.musgrave_type = 'RIDGED_MULTIFRACTAL'
    rid.noise_scale = noise * 0.42
    rid.octaves = 8
    rid.lacunarity = 2.1
    rid.dimension_max = 0.9
    rid.offset = 1.0
    rid.gain = 1.6
    rid.noise_intensity = 0.55
    r = o.modifiers.new('Ridges', 'DISPLACE')
    r.texture = rid
    r.strength = strength * 0.2
    r.mid_level = 0.5
    r.texture_coords = 'GLOBAL'
    s = o.modifiers.new('Smooth', 'SMOOTH')
    s.iterations = 2
    o.data.materials.append(ground)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


ridge('FarRidges', 5000, -95, 260, 480.0, (0, 1900, 0))
ridge('MidRidges', 2200, -78, 110, 170.0, (0, 650, 0))

# ---------------------------------------------------------------- the outcrop: a scanned boulder, scaled up
def import_rock(name, scale, loc, rot_z):
    bpy.ops.import_scene.gltf(filepath=os.path.join(A, name, f'{name}_2k.gltf'))
    objs = bpy.context.selected_objects
    root = objs[0]
    while root.parent:
        root = root.parent
    root.scale = (scale, scale, scale)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    for o in objs:
        if o.type == 'MESH':
            for p in o.data.polygons:
                p.use_smooth = True
    return root


out = import_rock('boulder_01', 4.2, (0, 0, -1.2), math.radians(30))
bpy.context.view_layer.update()
# Rest the cat on the boulder's highest point under its centre.
top_z = max((o.matrix_world @ Vector(c)).z for o in bpy.context.selected_objects if o.type == 'MESH' for c in o.bound_box)
for i, (x, y, s, r) in enumerate([(-9, 6, 2.6, 0.4), (8, 9, 3.2, 1.9), (-14, 18, 4.0, 2.7), (12, -4, 1.8, 0.9), (-6, -7, 1.4, 4.2)]):
    import_rock('rock_09', s, (x, y, -1.5), r)

# ---------------------------------------------------------------- valley fog
fog = bpy.data.materials.new('ValleyFog')
fog.use_nodes = True
f = fog.node_tree
f.nodes.remove(f.nodes['Principled BSDF'])
pv = f.nodes.new('ShaderNodeVolumePrincipled')
pv.inputs['Color'].default_value = (0.86, 0.86, 0.95, 1)
tc = f.nodes.new('ShaderNodeTexCoord')
sep = f.nodes.new('ShaderNodeSeparateXYZ')
f.links.new(tc.outputs['Generated'], sep.inputs[0])
# Full density in the lower 70% of the box, fading to nothing at the top.
ramp = f.nodes.new('ShaderNodeMapRange')
ramp.inputs['From Min'].default_value = 1.0
ramp.inputs['From Max'].default_value = 0.7
f.links.new(sep.outputs['Z'], ramp.inputs['Value'])
banks = f.nodes.new('ShaderNodeTexNoise')
banks.inputs['Scale'].default_value = 5.0
banks.inputs['Detail'].default_value = 3
bm_ = f.nodes.new('ShaderNodeMapping')
f.links.new(tc.outputs['Generated'], bm_.inputs['Vector'])
f.links.new(bm_.outputs['Vector'], banks.inputs['Vector'])
bm_.inputs['Location'].default_value = (0, 0, 0)
bm_.inputs['Location'].keyframe_insert('default_value', frame=1)
bm_.inputs['Location'].default_value = (0.04, 0.012, 0)
bm_.inputs['Location'].keyframe_insert('default_value', frame=FRAMES)
shape = f.nodes.new('ShaderNodeMapRange')       # banks: thick and thin patches
shape.inputs['From Min'].default_value = 0.35
shape.inputs['From Max'].default_value = 0.65
f.links.new(banks.outputs[0], shape.inputs['Value'])
mul = f.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
f.links.new(ramp.outputs[0], mul.inputs[0]); f.links.new(shape.outputs[0], mul.inputs[1])
dens = f.nodes.new('ShaderNodeMath'); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = 0.024
f.links.new(mul.outputs[0], dens.inputs[0])
f.links.new(dens.outputs[0], pv.inputs['Density'])
f.links.new(pv.outputs[0], f.nodes['Material Output'].inputs['Volume'])
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 1800, -64))
fb = bpy.context.active_object
fb.name = 'FogLayer'
fb.scale = (3200, 1780, 30)        # z from -94 to -34: valleys fill, ridgelines rise out
fb.data.materials.append(fog)

# ---------------------------------------------------------------- the cat: an inflated, pillow-soft form
HEAD = [
    (17, 47), (15, 37, 16, 28, 20, 19), (27, 24, 33, 29, 40, 32), (48, 30, 56, 30, 63, 32),
    (67, 26, 72, 20, 78, 15), (83, 25, 87, 37, 88, 49), (90, 66, 84, 81, 68, 87),
    (56, 92, 41, 92, 30, 86), (19, 80, 14, 63, 17, 47),
]
outline = []
p0 = HEAD[0]
for seg in HEAD[1:]:
    a, b, c_, d = p0, seg[0:2], seg[2:4], seg[4:6]
    for i in range(24):
        t = i / 24
        outline.append(tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t * t * c_[k] + t ** 3 * d[k] for k in (0, 1)))
    p0 = d
# Two passes of Chaikin corner-cutting round the needle-sharp ear tips by a
# hair, so the 3D surface has room to close cleanly there.
for _ in range(2):
    n_ = len(outline)
    outline = [pt for i in range(n_) for pt in (
        tuple(0.75 * outline[i][k] + 0.25 * outline[(i + 1) % n_][k] for k in (0, 1)),
        tuple(0.25 * outline[i][k] + 0.75 * outline[(i + 1) % n_][k] for k in (0, 1)),
    )]
segs = [(outline[i], outline[(i + 1) % len(outline)]) for i in range(len(outline))]


def inside(x, y):
    c = False
    for (x1, y1), (x2, y2) in segs:
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def edge_dist(x, y):
    best = 1e9
    for (x1, y1), (x2, y2) in segs:
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        best = min(best, (x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2)
    return math.sqrt(best)


S = 4.4            # metres per 100 logo units
THICK = 1.1        # half-thickness at the deepest point, metres
FALL = 18.0        # logo units over which the surface curves up from the rim
STEP = 0.5
TILT = math.radians(-14)
BASE_Z = top_z - 0.25


def to_world(x, y):
    X, Z = (x - 52) / 100 * S, (56 - y) / 100 * S
    c, s = math.cos(TILT), math.sin(TILT)
    return (X * c + Z * s, -X * s + Z * c + S * 0.5 + BASE_Z)


def depth_at(x, y):
    """Quarter-circle profile: the surface meets the rim vertically, like a
    real rounded edge, and flattens toward the middle."""
    t = min(1.0, edge_dist(x, y) / FALL)
    return THICK * math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2))


def snap_to_outline(x, y):
    best, bp = 1e9, (x, y)
    for (x1, y1), (x2, y2) in segs:
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        px, py = x1 + t * dx, y1 + t * dy
        d = (x - px) ** 2 + (y - py) ** 2
        if d < best:
            best, bp = d, (px, py)
    return bp


# Front half as a height field on a fine grid. Points on the edge of the
# field are snapped exactly onto the logo's outline (a crisp silhouette, not a
# stair-step), at zero depth, so the mirrored back half seals the rim exactly.
xs = [10 + i * STEP for i in range(int(85 / STEP))]
ys = [10 + j * STEP for j in range(int(85 / STEP))]
inside_ij = {(i, j) for j, y in enumerate(ys) for i, x in enumerate(xs) if inside(x, y)}
me = bpy.data.meshes.new('Cat')
bm = bmesh.new()
grid = {}
for (i, j) in inside_ij:
    x, y = xs[i], ys[j]
    edge = any((i + di, j + dj) not in inside_ij for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)))
    if edge:
        x, y = snap_to_outline(x, y)
        d = 0.0
    else:
        d = depth_at(x, y)
    wx, wz = to_world(x, y)
    grid[(i, j)] = bm.verts.new((wx, -d, wz))
for (i, j) in inside_ij:
    q = [grid.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
    if all(q):
        bm.faces.new(q)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.03)  # snapped neighbours crowd at the ear tips
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.01)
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
cat.data.materials.append(C.mat('GlossBlack', (0.005, 0.005, 0.006), 0.0, 0.14,
                                **{'Coat Weight': 1.0, 'Coat Roughness': 0.02, 'Thin Film Thickness': 280.0, 'Thin Film IOR': 1.33}))

eye_mat = C.emit('EyeWhite', (1, 1, 1), 28.0)
for ex, ey in ((40, 64), (66, 57)):
    wx, wz = to_world(ex, ey)
    r = 6.0 / 100 * S
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(wx, -depth_at(ex, ey) - 0.02, wz), segments=48, ring_count=24)
    e = bpy.context.active_object
    e.scale = (1, 0.3, 1)
    e.data.materials.append(eye_mat)
    for p in e.data.polygons:
        p.use_smooth = True
    e.parent = cat  # attached before the turn so they stay on the face
cat.rotation_euler = (0, 0, math.radians(-22))
bpy.context.view_layer.update()
_ev = cat.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
print('CAT evaluated verts:', len(_ev.vertices), 'base_z', round(BASE_Z, 2), 'top_z', round(top_z, 2))

# Faint brand rim light, aimed at the cat only.
C.area('RimPink', (-3.5, 3, BASE_Z + 4), (0, 0, BASE_Z + 2.2), 1.2, 220, PINK)
C.area('RimCyan', (3.5, 3.5, BASE_Z + 3.5), (0, 0, BASE_Z + 2.2), 1.2, 200, CYAN)

# ---------------------------------------------------------------- camera
cz = BASE_Z + 2.2
focus = C.empty('Focus', (0, 0, cz))
cam = C.camera(sc, lens=35, fstop=8.0, focus=focus)  # deep focus: the whole cat sharp


def ck(fr, loc, look):
    cam.location = loc
    C.aim(cam, look)
    cam.keyframe_insert('location', frame=fr)
    cam.keyframe_insert('rotation_euler', frame=fr)
    focus.location = look
    focus.keyframe_insert('location', frame=fr)


ck(1, (-2.6, -8.4, cz - 0.6), (0.3, 0, cz + 0.4))            # low, close: the cat against the dusk
ck(80, (-7.0, -5.0, cz + 0.6), (1.2, 1.5, cz + 0.4))          # orbit: the cat right of centre, valleys behind
ck(146, (-6.0, 5.0, cz + 9.0), (0, 220, -18))                 # rise behind it; the fog valleys open
ck(240, (-4, 55, cz + 44), (0, 1100, -30))                    # high over the sea of fog toward the light

C.finish(sc, 'moors', opt, preview_frames=(1, 80, 146, 240))
