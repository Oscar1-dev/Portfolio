"""Skyward, part two: orbit.

Continues from part one's white bloom. The camera is high over the night side
of the Earth; the sun is just below the limb. As the camera climbs, the sun
breaks over the edge of the planet through a thin glowing atmosphere, city
lights glitter below, and the whole curve of the Earth opens up against the
stars.

Units are kilometres at true scale (Earth radius 6371 km). The atmosphere is a
glowing shell: blue on the day side, orange along the sunrise line, brightest
at the limb, as in orbital photos.

Earth maps: Solar System Scope (solarsystemscope.com/textures), based on NASA
imagery, CC BY 4.0. Credit required wherever this film is published.

    blender -b -P media-src/blender/skyward_orbit.py -- [--preview] [--frames 1,50] [--save]
"""
import bpy, math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

opt = C.cli()
A = os.path.join(C.HERE, '..', 'assets', 'earth')
FRAMES = 100
R = 6371.0
sc = C.reset('skyward-orbit', w=1600, h=900, fps=30, frames=FRAMES, samples=96)
sc.render.use_persistent_data = True
sc.render.use_motion_blur = False
sc.cycles.transparent_max_bounces = 16
BASE_EXPOSURE = -0.9
EARTH_C = Vector((0, 0, -R))
START_ALT = 500.0
# The sun starts just below the limb as seen from the start altitude.
SUN_EL = -(math.acos(R / (R + START_ALT)) + math.radians(1.2))
SUN_DIR = Vector((0.0, math.cos(SUN_EL), math.sin(SUN_EL))).normalized()


def img(name, colour=True):
    i = bpy.data.images.load(os.path.join(A, name))
    if not colour:
        i.colorspace_settings.name = 'Non-Color'
    return i


def sphere(name, radius, segs=1024, rings=512):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=EARTH_C, segments=segs, ring_count=rings)
    o = bpy.context.active_object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def tex_node(t, image, coord):
    n = t.nodes.new('ShaderNodeTexImage')
    n.image = image
    n.projection = 'SPHERE'
    n.interpolation = 'Cubic'
    t.links.new(coord, n.inputs['Vector'])
    return n


def sun_facing(t):
    """0 on the night side, 1 on the day side, soft across the terminator."""
    geo = t.nodes.new('ShaderNodeNewGeometry')
    dot = t.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = SUN_DIR
    t.links.new(geo.outputs['Normal'], dot.inputs[0])
    m = t.nodes.new('ShaderNodeMapRange')
    m.inputs['From Min'].default_value = -0.12
    m.inputs['From Max'].default_value = 0.06
    t.links.new(dot.outputs['Value'], m.inputs['Value'])
    return m.outputs[0]


# ---------------------------------------------------------------- the Earth
earth = sphere('Earth', R)
m = bpy.data.materials.new('Earth')
m.use_nodes = True
t = m.node_tree
b = t.nodes['Principled BSDF']
tc = t.nodes.new('ShaderNodeTexCoord')
day = tex_node(t, img('8k_earth_daymap.jpg'), tc.outputs['Object'])
night = tex_node(t, img('8k_earth_nightmap.jpg'), tc.outputs['Object'])
spec = tex_node(t, img('8k_earth_specular_map.tif', False), tc.outputs['Object'])
t.links.new(day.outputs['Color'], b.inputs['Base Color'])
# Oceans (bright in the specular map) are glossy and catch the sun's glint.
rough = t.nodes.new('ShaderNodeMapRange')
rough.inputs['To Min'].default_value = 0.85
rough.inputs['To Max'].default_value = 0.32
t.links.new(spec.outputs['Color'], rough.inputs['Value'])
t.links.new(rough.outputs[0], b.inputs['Roughness'])
# Keep only the lights themselves: the map's faint ambient tint would glow blue.
bw = t.nodes.new('ShaderNodeRGBToBW')
t.links.new(night.outputs['Color'], bw.inputs['Color'])
nl = t.nodes.new('ShaderNodeMapRange')
nl.inputs['From Min'].default_value = 0.16
t.links.new(bw.outputs['Val'], nl.inputs['Value'])
t.links.new(night.outputs['Color'], b.inputs['Emission Color'])
# City lights only where it is night.
inv = t.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
t.links.new(sun_facing(t), inv.inputs[1])
lights = t.nodes.new('ShaderNodeMath'); lights.operation = 'MULTIPLY'; lights.inputs[1].default_value = 9.0
lit_only = t.nodes.new('ShaderNodeMath'); lit_only.operation = 'MULTIPLY'
t.links.new(inv.outputs[0], lit_only.inputs[0]); t.links.new(nl.outputs[0], lit_only.inputs[1])
t.links.new(lit_only.outputs[0], lights.inputs[0])

t.links.new(lights.outputs[0], b.inputs['Emission Strength'])
earth.data.materials.append(m)

# ---------------------------------------------------------------- clouds
clouds = sphere('Clouds', R + 7.0)
cm = bpy.data.materials.new('Clouds')
cm.use_nodes = True
ct = cm.node_tree
cb = ct.nodes['Principled BSDF']
ctc = ct.nodes.new('ShaderNodeTexCoord')
cl = tex_node(ct, img('8k_earth_clouds.jpg', False), ctc.outputs['Object'])
cb.inputs['Base Color'].default_value = (0.95, 0.95, 0.97, 1)
cb.inputs['Roughness'].default_value = 0.9
ct.links.new(cl.outputs['Color'], cb.inputs['Alpha'])
clouds.data.materials.append(cm)

# ---------------------------------------------------------------- atmosphere
# A glowing shell rather than a volume: brightest where the line of sight
# grazes it (the limb), blue on the day side, orange-red along the sunrise
# line, fading to nothing on the night side; a faint blue veil over the day.
atm = sphere('Atmosphere', R + 28.0)
am = bpy.data.materials.new('Atmosphere')
am.use_nodes = True
at = am.node_tree
at.nodes.remove(at.nodes['Principled BSDF'])


def mr(src, a, b, c=0.0, d=1.0):
    n = at.nodes.new('ShaderNodeMapRange')
    n.inputs['From Min'].default_value = a
    n.inputs['From Max'].default_value = b
    n.inputs['To Min'].default_value = c
    n.inputs['To Max'].default_value = d
    at.links.new(src, n.inputs['Value'])
    return n.outputs[0]


def op(kind, x, y):
    n = at.nodes.new('ShaderNodeMath'); n.operation = kind
    for i, v in enumerate((x, y)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            at.links.new(v, n.inputs[i])
    return n.outputs[0]


geo = at.nodes.new('ShaderNodeNewGeometry')
sdot = at.nodes.new('ShaderNodeVectorMath'); sdot.operation = 'DOT_PRODUCT'
sdot.inputs[1].default_value = SUN_DIR
at.links.new(geo.outputs['Normal'], sdot.inputs[0])
lw = at.nodes.new('ShaderNodeLayerWeight')
lw.inputs['Blend'].default_value = 0.5
rim = op('POWER', lw.outputs['Facing'], 9.0)
lit = mr(sdot.outputs['Value'], -0.1, 0.22)            # twilight reaches a little past the terminator
warm = mr(sdot.outputs['Value'], -0.1, 0.12)            # 0 orange at the terminator .. 1 blue by day
col = at.nodes.new('ShaderNodeMix'); col.data_type = 'RGBA'
at.links.new(warm, col.inputs['Factor'])
col.inputs[6].default_value = (1.0, 0.36, 0.1, 1)
col.inputs[7].default_value = (0.22, 0.5, 1.0, 1)
veil = op('MULTIPLY', op('SUBTRACT', 1.0, lw.outputs['Facing']), 0.02)
strength = op('MULTIPLY', op('ADD', op('MULTIPLY', rim, 4.0), veil), lit)
em = at.nodes.new('ShaderNodeEmission')
at.links.new(col.outputs[2], em.inputs['Color'])
at.links.new(strength, em.inputs['Strength'])
tr = at.nodes.new('ShaderNodeBsdfTransparent')
add = at.nodes.new('ShaderNodeAddShader')
at.links.new(tr.outputs[0], add.inputs[0]); at.links.new(em.outputs[0], add.inputs[1])
at.links.new(add.outputs[0], at.nodes['Material Output'].inputs['Surface'])
atm.data.materials.append(am)
# Seen by the camera only: the glow must not light the planet.
for k in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
    setattr(atm, k, False)

# ---------------------------------------------------------------- where on Earth
# Turn the planet so the camera is over Europe at night, facing east, where
# the sun is about to rise. Blender's sphere mapping puts longitude 0 on +Y,
# increasing toward -X, latitude toward +Z.
from mathutils import Matrix
LAT, LON = math.radians(48.0), math.radians(8.0)
up = Vector((-math.sin(LON) * math.cos(LAT), math.cos(LON) * math.cos(LAT), math.sin(LAT)))
east = Vector((-math.cos(LON), -math.sin(LON), 0.0))
north = up.cross(east).normalized()
B = Matrix((east, north, up)).transposed()                 # object-space local frame
W = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1)))             # columns: east->+Y, north->-X, up->+Z
rot = (W @ B.transposed()).to_euler()
for o in (earth, clouds):
    o.rotation_euler = rot

# ---------------------------------------------------------------- sun and stars
sun = bpy.data.lights.new('Sun', 'SUN')
sun.energy = 9.0
sun.color = (1.0, 0.97, 0.93)
sun.angle = math.radians(0.53)
so = bpy.data.objects.new('Sun', sun)
bpy.context.collection.objects.link(so)
so.rotation_euler = (-SUN_DIR).to_track_quat('-Z', 'Y').to_euler()
# The visible disc: a bright sphere at the right angular size, far away.
SUN_DIST = 300000.0
bpy.ops.mesh.primitive_uv_sphere_add(radius=SUN_DIST * math.tan(math.radians(0.27)), location=EARTH_C * 0 + SUN_DIST * SUN_DIR, segments=64, ring_count=32)
disc = bpy.context.active_object
disc.name = 'SunDisc'
disc.data.materials.append(C.emit('SunDisc', (1.0, 0.96, 0.9), 400.0))
disc.visible_shadow = False

# Stars: sparse points of varied brightness on a black sky.
w = sc.world.node_tree
bg = w.nodes['Background']
wc = w.nodes.new('ShaderNodeTexCoord')
vor = w.nodes.new('ShaderNodeTexVoronoi')
vor.feature = 'F1'
vor.inputs['Scale'].default_value = 900.0
w.links.new(wc.outputs['Generated'], vor.inputs['Vector'])
pt = w.nodes.new('ShaderNodeMapRange')                 # a tiny core per cell
pt.inputs['From Min'].default_value = 0.035
pt.inputs['From Max'].default_value = 0.0
w.links.new(vor.outputs['Distance'], pt.inputs['Value'])
keep = w.nodes.new('ShaderNodeMapRange')               # only a few cells hold a star
keep.inputs['From Min'].default_value = 0.93
keep.inputs['From Max'].default_value = 1.0
w.links.new(vor.outputs['Color'], keep.inputs['Value'])
mul = w.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
w.links.new(pt.outputs[0], mul.inputs[0]); w.links.new(keep.outputs[0], mul.inputs[1])
gain = w.nodes.new('ShaderNodeMath'); gain.operation = 'MULTIPLY'; gain.inputs[1].default_value = 3.0
w.links.new(mul.outputs[0], gain.inputs[0])
w.links.new(gain.outputs[0], bg.inputs['Strength'])
bg.inputs['Color'].default_value = (0.92, 0.95, 1.0, 1)

# ---------------------------------------------------------------- camera
cam = C.camera(sc, lens=28)
cam.data.clip_start = 0.5
cam.data.clip_end = 1.0e6


def ck(fr, alt_km, pitch_deg, lens=None):
    """Camera above the surface point under the origin, looking toward the sun's
    side (+Y), pitched down by pitch_deg."""
    cam.location = (0, 0, alt_km)
    cam.rotation_euler = (math.radians(90 - pitch_deg), 0, 0)
    cam.keyframe_insert('location', frame=fr)
    cam.keyframe_insert('rotation_euler', frame=fr)
    if lens:
        cam.data.lens = lens
        cam.data.keyframe_insert('lens', frame=fr)


def dip(alt):
    return math.degrees(math.acos(R / (R + alt)))


# The limb sits a little below the frame centre throughout.
for fr, alt, lens in ((1, START_ALT, 28), (40, 900.0, 26), (100, 3200.0, 22)):
    ck(fr, alt, dip(alt) + 6.0, lens)

# Opens out of part one's white bloom.
vs = sc.view_settings
vs.exposure = 4.5
vs.keyframe_insert('exposure', frame=1)
vs.exposure = BASE_EXPOSURE
vs.keyframe_insert('exposure', frame=20)

# Soft bloom on the sun and city lights.
try:
    comp = bpy.data.node_groups.new('Grade', 'CompositorNodeTree')
    sc.compositing_node_group = comp
    rl = comp.nodes.new('CompositorNodeRLayers')
    gl = comp.nodes.new('CompositorNodeGlare')
    for name, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 2.0), ('Strength', 0.3), ('Size', 0.8)):
        if name in gl.inputs:
            try:
                gl.inputs[name].default_value = v
            except Exception as e:
                print('glare input', name, e)
    comp.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = comp.nodes.new('NodeGroupOutput')
    comp.links.new(rl.outputs['Image'], gl.inputs['Image'])
    comp.links.new(gl.outputs['Image'], out.inputs[0])
except Exception as e:
    print('BLOOM skipped:', e)

C.finish(sc, 'skyward-orbit', opt, preview_frames=(20, 50, 100))
