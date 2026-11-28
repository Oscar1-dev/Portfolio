"""The Descent: the homepage's scroll-driven opening film.

The cat mark stands as a large soft, glossy black sculpture on a black mirror
floor in a dark, faintly hazy void, rim-lit in the mark's iridescent pink and
cyan. The camera pushes in and passes through the left eye (its white covers
the cut), then flies down a tunnel of light rings through a swirling school of
glowing particles, and comes to rest facing a calm iridescent portal.

    blender -b -P media-src/blender/descent.py -- [--preview] [--frames 1,90] [--save]

Frames go to media-src/render/descent/; media-src/encode-descent.sh turns them
into the web frame sequence the homepage scrubs on scroll.
"""
import bpy, math, random, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

opt = C.cli()
FRAMES = 240
sc = C.reset('descent', w=1600, h=900, fps=30, frames=FRAMES, samples=64)
sc.cycles.volume_bounces = 1
sc.render.motion_blur_shutter = 0.15
sc.cycles.max_bounces = 6
random.seed(7)

PINK = (1.0, 0.37, 0.82)
VIOLET = (0.6, 0.42, 1.0)
CYAN = (0.21, 0.82, 1.0)

# ---------------------------------------------------------------- world: dark void with faint haze
world = sc.world
nt = world.node_tree
nt.nodes['Background'].inputs[0].default_value = (0.0025, 0.0025, 0.004, 1)
vol = nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Density'].default_value = 0.0012
vol.inputs['Color'].default_value = (0.8, 0.8, 0.9, 1)
nt.links.new(vol.outputs[0], nt.nodes['World Output'].inputs['Volume'])

# ---------------------------------------------------------------- the cat sculpture
# Same silhouette as src/identity/badge.ts (100-unit grid, y down), sampled
# from its cubic segments.
HEAD = [
    (17, 47), (15, 37, 16, 28, 20, 19), (27, 24, 33, 29, 40, 32), (48, 30, 56, 30, 63, 32),
    (67, 26, 72, 20, 78, 15), (83, 25, 87, 37, 88, 49), (90, 66, 84, 81, 68, 87),
    (56, 92, 41, 92, 30, 86), (19, 80, 14, 63, 17, 47),
]
S = 6.0          # sculpture height scale (metres per 100 units)
BASE_Z = 0.15    # sits just above the floor
TILT = math.radians(-14)


def to_world(x, y):
    """Logo coords -> (X, Z) in metres, tilted like the mark."""
    X, Z = (x - 52) / 100 * S, (56 - y) / 100 * S
    c, s = math.cos(TILT), math.sin(TILT)
    return (X * c + Z * s, -X * s + Z * c + S * 0.5 + BASE_Z)


pts2d = []
p0 = HEAD[0]
for seg in HEAD[1:]:
    a = p0
    b, c_, d = seg[0:2], seg[2:4], seg[4:6]
    for i in range(24):
        t = i / 24
        x = (1 - t) ** 3 * a[0] + 3 * (1 - t) ** 2 * t * b[0] + 3 * (1 - t) * t * t * c_[0] + t ** 3 * d[0]
        y = (1 - t) ** 3 * a[1] + 3 * (1 - t) ** 2 * t * b[1] + 3 * (1 - t) * t * t * c_[1] + t ** 3 * d[1]
        pts2d.append(to_world(x, y))
    p0 = d

black = C.mat('GlossBlack', (0.006, 0.006, 0.008), 0.0, 0.22, **{'Coat Weight': 1.0, 'Coat Roughness': 0.03, 'Thin Film Thickness': 420.0, 'Thin Film IOR': 1.45})
# Outline lies in X/Z; extrude along Y (depth) so the face looks at the camera (-Y).
me = bpy.data.meshes.new('CatHead')
import bmesh
bm = bmesh.new()
DEPTH = 2.6
front = [bm.verts.new((x, -DEPTH / 2, z)) for x, z in pts2d]
back = [bm.verts.new((x, DEPTH / 2, z)) for x, z in pts2d]
n = len(pts2d)
bm.faces.new(front)
bm.faces.new(list(reversed(back)))
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((front[i], back[i], back[j], front[j]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me)
bm.free()
cat = bpy.data.objects.new('CatHead', me)
bpy.context.collection.objects.link(cat)
cat.data.materials.append(black)
rem = cat.modifiers.new('Remesh', 'REMESH')
rem.mode = 'VOXEL'
rem.voxel_size = 0.05
soft = cat.modifiers.new('Pillow', 'SMOOTH')
soft.factor = 1.0
soft.iterations = 60
sub = cat.modifiers.new('Subdiv', 'SUBSURF')
sub.levels = sub.render_levels = 1
for poly in cat.data.polygons:
    poly.use_smooth = True

# Eyes: emissive white, set slightly proud of the front face.
eye_mat = C.emit('EyeWhite', (1, 1, 1), 40.0)
eyes = []
for ex, ey in ((40, 64), (66, 57)):
    wx, wz = to_world(ex, ey)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6.2 / 100 * S, location=(wx, -DEPTH / 2 + 0.28, wz), segments=48, ring_count=24)
    e = bpy.context.active_object
    e.name = 'Eye'
    e.scale = (1, 0.45, 1)
    e.data.materials.append(eye_mat)
    for poly in e.data.polygons:
        poly.use_smooth = True
    eyes.append(e)
LEFT_EYE = Vector(eyes[0].location)

# ---------------------------------------------------------------- mirror floor with slow ripples
floor_mat = C.mat('MirrorFloor', (0.004, 0.004, 0.006), 0.0, 0.09)
fnt = floor_mat.node_tree
bsdf = fnt.nodes['Principled BSDF']
tc = fnt.nodes.new('ShaderNodeTexCoord')
mp = fnt.nodes.new('ShaderNodeMapping')
wave = fnt.nodes.new('ShaderNodeTexNoise')
wave.inputs['Scale'].default_value = 0.35
wave.inputs['Detail'].default_value = 3
bump = fnt.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = 0.12
fnt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
fnt.links.new(mp.outputs['Vector'], wave.inputs['Vector'])
fnt.links.new(wave.outputs[0], bump.inputs['Height'])
fnt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
# Ripples drift slowly across the whole film.
loc_in = mp.inputs['Location']
loc_in.default_value = (0, 0, 0)
loc_in.keyframe_insert('default_value', frame=1)
loc_in.default_value = (1.6, 2.4, 0)
loc_in.keyframe_insert('default_value', frame=FRAMES)
C.floor(floor_mat, z=0.0, size=400)

# ---------------------------------------------------------------- light: iridescent rim, soft key
C.area('RimPink', (-6.5, 5.5, 5.5), (0, 0, 3), 4, 3200, PINK)
C.area('RimCyan', (7, 4.5, 3.5), (0, 0, 3), 4, 3000, CYAN)
C.area('RimViolet', (0, 8, 9), (0, 0, 4), 5, 900, VIOLET)
C.area('Fill', (0, -10, 14), (0, 0, 2), 14, 90, (0.85, 0.88, 1.0))

# ---------------------------------------------------------------- the tunnel (far away; reached through the eye)
T0 = Vector((400, 0, 4))   # tunnel entrance
RINGS = 70
SPACING = 3.2
ring_mats = [C.emit('Ring%d' % i, col, s) for i, (col, s) in enumerate((((0.9, 0.9, 1.0), 1.6), (VIOLET, 1.8), ((0.9, 0.9, 1.0), 1.6), (PINK, 1.2), ((0.9, 0.9, 1.0), 1.6), (CYAN, 1.2)))]
for i in range(RINGS):
    bpy.ops.mesh.primitive_torus_add(major_radius=4.2, minor_radius=0.006, major_segments=128, minor_segments=8,
                                     location=(T0.x, T0.y + i * SPACING, T0.z), rotation=(math.radians(90), 0, 0))
    r = bpy.context.active_object
    r.name = 'Ring'
    r.data.materials.append(ring_mats[i % 6])
# White disc at the entrance: the camera passes from the eye's white into this white.
bpy.ops.mesh.primitive_circle_add(radius=6, fill_type='NGON', location=(T0.x, T0.y - 1.5, T0.z), rotation=(math.radians(90), 0, 0))
bpy.context.active_object.data.materials.append(eye_mat)
# Swirling school of glowing particles: groups rotate about the tunnel axis at
# different speeds, so the school streams and turns as the camera passes.
dot_mesh = bpy.data.meshes.new('Dot')
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.014)
bm.to_mesh(dot_mesh)
bm.free()
dot_mats = [C.emit('Dot%d' % i, col, 9.0) for i, col in enumerate(((1, 1, 1), PINK, CYAN, VIOLET))]
for g in range(6):
    pivot = C.empty('School%d' % g, (T0.x, T0.y, T0.z))
    speed = (0.6 + g * 0.25) * (1 if g % 2 else -1)
    for k in range(260):
        ang = random.random() * math.tau
        rad = 1.0 + random.random() * 2.8
        y = random.random() * RINGS * SPACING
        d = bpy.data.objects.new('Dot', dot_mesh)
        bpy.context.collection.objects.link(d)
        d.location = (math.cos(ang) * rad, y, math.sin(ang) * rad)
        d.active_material = dot_mats[k % 4] if k % 9 else dot_mats[0]
        d.parent = pivot
    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert('rotation_euler', frame=170)
    pivot.rotation_euler = (0, speed * math.pi, 0)
    pivot.keyframe_insert('rotation_euler', frame=FRAMES)
# The calm iridescent portal at the far end.
portal_mat = C.emit('Portal', VIOLET, 5.0)
bpy.ops.mesh.primitive_torus_add(major_radius=7.5, minor_radius=0.06, major_segments=160, minor_segments=12,
                                 location=(T0.x, T0.y + RINGS * SPACING + 22, T0.z), rotation=(math.radians(90), 0, 0))
bpy.context.active_object.data.materials.append(portal_mat)

# ---------------------------------------------------------------- camera
target = C.empty('Focus', (0, 0, 3.1))
cam = C.camera(sc, lens=42, fstop=2.2, focus=target)
# Linear interpolation everywhere; the site maps scroll to frames with its own easing.


def cam_key(f, loc, look):
    cam.location = loc
    C.aim(cam, look)
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)
    target.location = look
    target.keyframe_insert('location', frame=f)


eye_front = LEFT_EYE + Vector((0, -0.05, 0))
cam_key(1, (0.6, -24, 3.6), (0, 0, 3.2))          # wide: sculpture and reflection
cam_key(80, (0.2, -13, 3.5), (0, 0, 3.3))          # slow push
cam_key(130, (LEFT_EYE.x + 0.3, -6.5, LEFT_EYE.z + 0.15), LEFT_EYE)  # find the eye
cam_key(166, (eye_front.x, eye_front.y - 0.6, eye_front.z), LEFT_EYE)
cam_key(170, (eye_front.x, eye_front.y + 0.25, eye_front.z), LEFT_EYE + Vector((0, 2, 0)))  # inside the white
# Cut (hidden by white): straight into the tunnel's white disc, then through.
cam_key(171, (T0.x, T0.y - 2.2, T0.z), (T0.x, T0.y + 10, T0.z))
cam_key(176, (T0.x, T0.y - 0.6, T0.z), (T0.x, T0.y + 10, T0.z))
cam_key(225, (T0.x, T0.y + RINGS * SPACING - 6, T0.z + 0.2), (T0.x, T0.y + RINGS * SPACING + 22, T0.z))
cam_key(240, (T0.x, T0.y + RINGS * SPACING - 2, T0.z), (T0.x, T0.y + RINGS * SPACING + 22, T0.z))
# Hard cut between 170 and 171; smooth elsewhere.
for o in (cam, target):
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if int(kp.co.x) == 170 else 'BEZIER'

C.finish(sc, 'descent', opt, preview_frames=(1, 80, 130, 168, 180, 210, 240))
