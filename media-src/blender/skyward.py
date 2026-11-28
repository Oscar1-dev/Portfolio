"""Skyward, part one: above a sea of cloud at golden hour.

The homepage film's opening. Oscar's glossy black cat stands on a scanned rock
that just breaks through an endless sea of cloud; far peaks pierce it on the
horizon. The camera starts close, swings round, then climbs fast and steep: the
physical sky deepens toward the blue-black of the upper atmosphere and the
camera turns into the low sun as it blooms to white, which hands over to part
two (skyward_orbit.py).

Clouds are a procedural volume; the sky is Blender's multiple-scattering
physical sky with its altitude animated. Rocks: CC0 scans from Poly Haven.

    blender -b -P media-src/blender/skyward.py -- [--preview] [--frames 1,60] [--save]
"""
import bpy, math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import cat as CAT

opt = C.cli()
A = os.path.join(C.HERE, '..', 'assets')
FRAMES = 140
sc = C.reset('skyward', w=1600, h=900, fps=30, frames=FRAMES, samples=96)
sc.render.use_persistent_data = True
sc.render.use_motion_blur = False   # scrubbed by scroll; blur only smears the volumes
sc.cycles.volume_bounces = 4     # many scattering events: why real cloud glows white
sc.cycles.volume_max_steps = 8192   # long grazing rays through kilometres of cloud
sc.cycles.adaptive_threshold = 0.012
sc.view_settings.exposure = -0.7
for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
    try:
        sc.view_settings.look = look
        break
    except Exception:
        pass
SUN_EL = 1.6     # degrees above the horizon: long golden light
SUN_AZ = 24.0    # degrees right of straight ahead (+Y): in frame, side-lighting the cloud tops

# ---------------------------------------------------------------- physical sky
SKY_STRENGTH = 0.5
SKIES = []   # every sky node (world and haze materials) shares one animated altitude


def sky_node(tree, disc=True):
    n = tree.nodes.new('ShaderNodeTexSky')
    n.sky_type = 'MULTIPLE_SCATTERING'
    n.sun_disc = disc
    n.sun_size = math.radians(1.6)
    n.sun_intensity = 1.0
    n.sun_elevation = math.radians(SUN_EL)
    # Sun rotation is measured clockwise from +Y (straight ahead) seen from above.
    n.sun_rotation = math.radians(SUN_AZ)
    n.air_density = 1.35
    n.aerosol_density = 0.8   # clean high-altitude air: deep blue overhead, a defined sun
    n.altitude = 3200.0
    SKIES.append(n)
    return n


nt = sc.world.node_tree
sky = sky_node(nt)
bg = nt.nodes['Background']
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = SKY_STRENGTH


def key_alt(fr, metres):
    for n in SKIES:
        n.altitude = metres
        n.keyframe_insert('altitude', frame=fr)


# ---------------------------------------------------------------- the rock and the cat
def import_scan(name, scale, loc, rot=(0, 0, 0)):
    bpy.ops.import_scene.gltf(filepath=os.path.join(A, name, f'{name}_2k.gltf'))
    objs = list(bpy.context.selected_objects)
    root = objs[0]
    while root.parent:
        root = root.parent
    root.scale = scale if isinstance(scale, tuple) else (scale, scale, scale)
    root.location = loc
    root.rotation_euler = rot
    for o in objs:
        if o.type == 'MESH':
            for p in o.data.polygons:
                p.use_smooth = True
    bpy.context.view_layer.update()
    return root, [o for o in objs if o.type == 'MESH']


rock, rock_meshes = import_scan('boulder_01', 4.6, (0, 0, -1.4), (0, 0, math.radians(30)))
top_z = max((o.matrix_world @ Vector(c)).z for o in rock_meshes for c in o.bound_box)
# A badge with a flat face and round rim: the logo reads from every angle the camera takes.
cat, cz = CAT.build_badge(top_z)
# Seat the cat on the rock: find the rock surface under it and lower the cat
# until its lowest point sinks a few centimetres in.
bpy.context.view_layer.update()
low = CAT.lowest_z(cat)
hit_z = None
for o in rock_meshes:
    inv = o.matrix_world.inverted()
    for dx in (-0.6, 0.0, 0.6):
        org = inv @ Vector((dx, 0.0, top_z + 10))
        ok, loc, _, _ = o.ray_cast(org, (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
        if ok:
            z = (o.matrix_world @ loc).z
            hit_z = z if hit_z is None else min(hit_z, z)
drop = (hit_z if hit_z is not None else top_z) - 0.1 - low
cat.location.z += drop
cz += drop
print('SEAT low', round(low, 2), 'rock', hit_z, 'drop', round(drop, 2))
CLOUD_TOP = top_z - 4.2      # the rock breaks through by a few metres

# Distant peaks: the same kind of scanned rock at mountain scale. Real scan
# detail reads as convincing ridgelines when it is kilometres away.
def haze(meshes, colour, dist):
    """Aerial perspective: blend each surface toward the sky's own colour just
    above the horizon in the viewing direction, with distance, as real air
    does; distant surfaces meet the sky without a seam."""
    for o in meshes:
        for slot in o.material_slots:
            m = slot.material
            if not m or m.get('hazed'):
                continue
            m['hazed'] = True
            t = m.node_tree
            out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
            src = out.inputs['Surface'].links[0].from_socket
            cam = t.nodes.new('ShaderNodeCameraData')
            f = t.nodes.new('ShaderNodeMath'); f.operation = 'DIVIDE'; f.inputs[1].default_value = dist
            t.links.new(cam.outputs['View Distance'], f.inputs[0])
            e = t.nodes.new('ShaderNodeMath'); e.operation = 'EXPONENT'
            neg = t.nodes.new('ShaderNodeMath'); neg.operation = 'MULTIPLY'; neg.inputs[1].default_value = -1
            t.links.new(f.outputs[0], neg.inputs[0]); t.links.new(neg.outputs[0], e.inputs[0])
            inv = t.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
            t.links.new(e.outputs[0], inv.inputs[1])
            em = t.nodes.new('ShaderNodeEmission')
            em.inputs['Strength'].default_value = SKY_STRENGTH
            g = t.nodes.new('ShaderNodeNewGeometry')
            look = t.nodes.new('ShaderNodeVectorMath'); look.operation = 'MULTIPLY'
            look.inputs[1].default_value = (-1, -1, 0)
            t.links.new(g.outputs['Incoming'], look.inputs[0])
            lift = t.nodes.new('ShaderNodeVectorMath'); lift.operation = 'ADD'
            lift.inputs[1].default_value = (0, 0, 0.0005)
            t.links.new(look.outputs[0], lift.inputs[0])
            nrm = t.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'
            t.links.new(lift.outputs[0], nrm.inputs[0])
            sk = sky_node(t, disc=False)
            t.links.new(nrm.outputs[0], sk.inputs['Vector'])
            t.links.new(sk.outputs['Color'], em.inputs['Color'])
            mix = t.nodes.new('ShaderNodeMixShader')
            t.links.new(inv.outputs[0], mix.inputs[0])
            t.links.new(src, mix.inputs[1]); t.links.new(em.outputs[0], mix.inputs[2])
            t.links.new(mix.outputs[0], out.inputs['Surface'])


HAZE = (0.62, 0.42, 0.36)
peaks = []
for (x, y, s, sz, rz) in [(-2600, 9000, 380, 1.9, 0.6), (3400, 12500, 520, 1.6, 2.2), (-7800, 15000, 600, 1.3, 4.0), (9000, 17000, 450, 1.5, 1.1)]:
    _, ms = import_scan('boulder_01', (s, s, s * sz), (x, y, CLOUD_TOP - s * 0.9), (0, 0, rz))
    peaks += ms
# Imported copies share one material with the pedestal rock, so give the
# peaks their own copy before hazing.
pm = None
for o in peaks:
    for slot in o.material_slots:
        if pm is None:
            pm = slot.material.copy()
            pm.name = 'PeakRock'
        slot.material = pm
haze(peaks, None, 9000.0)

# ---------------------------------------------------------------- the sea of cloud
def cloud_material(name, density, base, top, big, mid, fine, cover, pile=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.remove(t.nodes['Principled BSDF'])
    pv = t.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (1, 1, 1, 1)
    pv.inputs['Anisotropy'].default_value = 0.55   # forward scatter: bright silver edges toward the sun
    geo = t.nodes.new('ShaderNodeNewGeometry')
    sep = t.nodes.new('ShaderNodeSeparateXYZ')
    t.links.new(geo.outputs['Position'], sep.inputs[0])
    hz = t.nodes.new('ShaderNodeMapRange')       # 0 at the base, 1 at the top
    hz.inputs['From Min'].default_value = base
    hz.inputs['From Max'].default_value = top
    t.links.new(sep.outputs['Z'], hz.inputs['Value'])

    def noise(scale, detail, rough):
        n = t.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 1.0 / scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        t.links.new(geo.outputs['Position'], n.inputs['Vector'])
        return n.outputs['Fac']

    def math_(op, a, b):
        n = t.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                t.links.new(v, n.inputs[i])
        return n.outputs[0]

    # Billows at three sizes, plus a very broad field that opens gaps and
    # valleys in the sea; the height term rounds the tops into cauliflower domes.
    s = math_('ADD', noise(big, 6, 0.52), math_('MULTIPLY', math_('SUBTRACT', noise(mid, 5, 0.55), 0.5), 0.45))
    s = math_('ADD', s, math_('MULTIPLY', math_('SUBTRACT', noise(fine, 3, 0.6), 0.5), 0.18))
    s = math_('ADD', s, math_('MULTIPLY', math_('SUBTRACT', noise(cover, 2, 0.5), 0.5), 0.3))
    s = math_('SUBTRACT', s, math_('MULTIPLY', hz.outputs[0], 0.36))
    if pile:
        # Cloud piles up around the rock so its base is always buried.
        xy = t.nodes.new('ShaderNodeVectorMath'); xy.operation = 'MULTIPLY'
        xy.inputs[1].default_value = (1, 1, 0)
        t.links.new(geo.outputs['Position'], xy.inputs[0])
        ln = t.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        t.links.new(xy.outputs[0], ln.inputs[0])
        near = t.nodes.new('ShaderNodeMapRange')
        near.inputs['From Min'].default_value = 6.0
        near.inputs['From Max'].default_value = 40.0
        near.inputs['To Min'].default_value = 0.16
        near.inputs['To Max'].default_value = 0.0
        t.links.new(ln.outputs['Value'], near.inputs['Value'])
        s = math_('ADD', s, near.outputs[0])
    shape = t.nodes.new('ShaderNodeMapRange')
    shape.inputs['From Min'].default_value = 0.2
    shape.inputs['From Max'].default_value = 0.3
    t.links.new(s, shape.inputs['Value'])
    # Far cloud thins out with distance from the camera and hands over to the
    # hazed cloud floor, so the sea melts into the sky at the horizon.
    camd = t.nodes.new('ShaderNodeCameraData')
    fade = t.nodes.new('ShaderNodeMapRange')
    fade.inputs['From Min'].default_value = 3000.0
    fade.inputs['From Max'].default_value = 12000.0
    fade.inputs['To Min'].default_value = 1.0
    fade.inputs['To Max'].default_value = 0.0
    t.links.new(camd.outputs['View Distance'], fade.inputs['Value'])
    t.links.new(math_('MULTIPLY', math_('MULTIPLY', shape.outputs[0], density), fade.outputs[0]), pv.inputs['Density'])
    t.links.new(pv.outputs[0], t.nodes['Material Output'].inputs['Volume'])
    return m


def slab(name, mat_, z0, z1, cx=0, cy=9000, half=14000):
    bpy.ops.mesh.primitive_cube_add(size=2, location=(cx, cy, (z0 + z1) / 2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (half, half, (z1 - z0) / 2)
    o.data.materials.append(mat_)
    return o


sea = cloud_material('CloudSea', 0.09, CLOUD_TOP - 260, CLOUD_TOP, 420.0, 95.0, 14.0, 4200.0, pile=True)
slab('CloudSea', sea, CLOUD_TOP - 260, CLOUD_TOP + 2)
DECK = 520.0   # height the climb ends at
# Beyond the volume, a lit cloud floor carries the sea to the horizon, fading
# into the haze the way distant cloud does.
bpy.ops.mesh.primitive_plane_add(size=400000, location=(0, 0, CLOUD_TOP - 45))
far = bpy.context.active_object
far.name = 'FarCloudFloor'
far.data.materials.append(C.mat('FarCloud', (0.85, 0.85, 0.88), 0.0, 0.9))
haze([far], None, 4000.0)

# ---------------------------------------------------------------- light
sun = bpy.data.lights.new('Sun', 'SUN')
sun.energy = 6.5
sun.color = (1.0, 0.55, 0.40)
sun.angle = math.radians(0.9)
so = bpy.data.objects.new('Sun', sun)
bpy.context.collection.objects.link(so)
d = Vector((math.sin(math.radians(SUN_AZ)), math.cos(math.radians(SUN_AZ)), math.tan(math.radians(SUN_EL))))
so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
# A cool fill from the sky behind the camera keeps the cat's front readable.
C.area('SkyFill', (0, -14, cz + 4), (0, 0, cz), 6, 160, (0.55, 0.62, 1.0))
C.area('RimPink', (-3.5, 3, cz + 1.8), (0, 0, cz), 1.2, 260, (1.0, 0.37, 0.82))

# ---------------------------------------------------------------- camera
focus = C.empty('Focus', (0, 0, cz))
cam = C.camera(sc, lens=32, fstop=11.0, focus=focus)
cam.data.clip_start = 0.05
cam.data.clip_end = 600000.0   # the default 1 km would cut off the sea, the floor and the far peaks


def ck(fr, loc, look, lens=None):
    cam.location = loc
    C.aim(cam, look)
    cam.keyframe_insert('location', frame=fr)
    cam.keyframe_insert('rotation_euler', frame=fr)
    focus.location = look if Vector(look).length < 60 else (0, 0, cz)
    focus.keyframe_insert('location', frame=fr)
    if lens:
        cam.data.lens = lens
        cam.data.keyframe_insert('lens', frame=fr)


ck(1, (-3.4, -9.4, cz + 1.3), (0.4, 0, cz + 0.1), 32)          # close and low: cat against the sun
ck(48, (-6.8, -7.2, cz + 1.4), (1.2, 4, cz + 0.2), 30)          # swing left, still facing the logo: the sea opens behind
ck(92, (-6.0, 10.0, cz + 26.0), (0, 400, CLOUD_TOP), 28)        # climb: the cat drops away below
ck(140, (60.0, 160.0, DECK + 90.0), (900, 2000, DECK + 160), 26)  # climbing, turning toward the sun as it blooms
key_alt(1, 3200.0)
key_alt(92, 4200.0)
key_alt(140, 9000.0)
# The climb ends turning into the sun and blooming to white: the handover to
# the orbit half of the film.
vs = sc.view_settings
vs.exposure = -0.7
vs.keyframe_insert('exposure', frame=112)
vs.exposure = 4.5
vs.keyframe_insert('exposure', frame=140)

try:
    comp = bpy.data.node_groups.new('Grade', 'CompositorNodeTree')
    sc.compositing_node_group = comp
    rl = comp.nodes.new('CompositorNodeRLayers')
    gl = comp.nodes.new('CompositorNodeGlare')
    for name, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.4), ('Strength', 0.22), ('Size', 0.7)):
        if name in gl.inputs:
            try:
                gl.inputs[name].default_value = v
            except Exception as e:
                print('glare input', name, e)
    comp.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = comp.nodes.new('NodeGroupOutput')
    comp.links.new(rl.outputs['Image'], gl.inputs['Image'])
    comp.links.new(gl.outputs['Image'], out.inputs[0])
    print('BLOOM on', [i.name for i in gl.inputs])
except Exception as e:
    print('BLOOM skipped:', e)

C.finish(sc, 'skyward', opt, preview_frames=(1, 48, 92, 128))
