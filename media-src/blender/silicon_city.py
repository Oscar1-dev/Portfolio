"""Silicon City, part two: the die as a city at night.

Out of the white of the cat's eye (part one, silicon_chip.py), the camera keeps
travelling forward, low along the main avenue of a silicon die built at city
scale: memory banks are rows of identical blocks, logic is a dense mixed
district, the cores are stepped towers, and the avenues are bundles of traces
with pulses of white light running along them like traffic. Then the camera
rises and the city resolves into the die itself, ringed by bond pads with gold
bond wires arcing away into the dark.

One material language with part one: polished silicon with a thin-film sheen,
aluminium and a little copper, white signal light, no haze (distance falls off
to black through the mist pass, not to grey).

    blender -b -P media-src/blender/silicon_city.py -- [--preview] [--frames 1,60,150] [--save]
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

opt = C.cli()
FRAMES = 150
random.seed(11)

sc = C.reset('silicon-city', w=1920, h=1080, fps=30, frames=FRAMES, samples=384)
cy = sc.cycles
cy.adaptive_threshold = 0.008
cy.sample_clamp_indirect = 4.0
cy.denoiser = 'OPENIMAGEDENOISE'
cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
cy.denoising_prefilter = 'ACCURATE'
try:
    cy.denoising_quality = 'HIGH'
except Exception:
    pass
sc.render.use_motion_blur = False
sc.render.use_persistent_data = True
sc.view_settings.look = 'AgX - Medium High Contrast'

# Night sky: near-black with a faint cool lift toward the horizon, only so the
# metal has something to reflect.
wt = sc.world.node_tree
bg = wt.nodes['Background']
grad = wt.nodes.new('ShaderNodeTexGradient')
tc = wt.nodes.new('ShaderNodeTexCoord')
sepz = wt.nodes.new('ShaderNodeSeparateXYZ')
ramp = wt.nodes.new('ShaderNodeValToRGB')
wt.links.new(tc.outputs['Generated'], sepz.inputs[0])
wt.links.new(sepz.outputs[2], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.48
ramp.color_ramp.elements[0].color = (0.004, 0.005, 0.008, 1)
ramp.color_ramp.elements[1].position = 0.62
ramp.color_ramp.elements[1].color = (0.0006, 0.0007, 0.0012, 1)
wt.links.new(ramp.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 1.0
wt.nodes.remove(grad)

# ---------------------------------------------------------------- materials
SILICON = C.mat('Silicon', (0.035, 0.040, 0.050), 0.6, 0.16,
                **{'Thin Film Thickness': 420.0, 'Thin Film IOR': 1.46})
ALU = C.mat('Aluminium', (0.50, 0.51, 0.53), 1.0, 0.34)
ALU_DARK = C.mat('AluminiumDark', (0.20, 0.21, 0.23), 1.0, 0.42)
COPPER = C.mat('Copper', (0.80, 0.50, 0.40), 1.0, 0.3)
OXIDE = C.mat('Oxide', (0.012, 0.014, 0.018), 0.0, 0.22, **{'Coat Weight': 0.5})
GOLD = C.mat('Gold', (1.0, 0.72, 0.36), 1.0, 0.18)
PAD = C.mat('PadAlu', (0.62, 0.62, 0.64), 1.0, 0.5)
CAVITY = C.mat('Cavity', (0.002, 0.002, 0.0025), 0.0, 0.95)


def micro_grid(m, scale, dist):
    """Standard-cell texture on the silicon: a fine brick grid as bump."""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tcn = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = scale
    br.inputs['Mortar Size'].default_value = 0.04
    br.inputs['Color1'].default_value = (1, 1, 1, 1)
    br.inputs['Color2'].default_value = (0.8, 0.8, 0.8, 1)
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Distance'].default_value = dist
    nt.links.new(tcn.outputs['Object'], br.inputs['Vector'])
    nt.links.new(br.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


micro_grid(SILICON, 0.35, 0.05)


def panels(m, floor=2.6, bay=9.0, dist=0.05):
    """Facade lines: close horizontal joints (the stacked metal layers of a real
    chip) and sparse vertical joints, as bump, so the blocks read as built structures and catch the
    light along their edges."""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tcn = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tcn.outputs['Object'], sep.inputs[0])

    def joint(src, size, width):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = 'PINGPONG'
        nt.links.new(src, n.inputs[0]); n.inputs[1].default_value = size / 2
        r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs['From Min'].default_value = 0.0
        r.inputs['From Max'].default_value = width
        nt.links.new(n.outputs[0], r.inputs['Value'])
        return r.outputs[0]
    hz = joint(sep.outputs[2], floor, 0.12)
    xy = nt.nodes.new('ShaderNodeMath'); xy.operation = 'ADD'
    nt.links.new(sep.outputs[0], xy.inputs[0]); nt.links.new(sep.outputs[1], xy.inputs[1])
    vt = joint(xy.outputs[0], bay, 0.08)
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'
    nt.links.new(hz, mn.inputs[0]); nt.links.new(vt, mn.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Distance'].default_value = dist
    nt.links.new(mn.outputs[0], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


for _m in (ALU, ALU_DARK, COPPER):
    panels(_m)


def signal_mat(name, axis, speed, frames, strength=7.0, share=0.35, period=70.0, pitch=2.0):
    """Trace bundle: dark copper-oxide strips with pulses of white light moving
    along `axis` (0 = x, 1 = y). Each lane (strip) gets its own phase and some
    lanes stay dark, so the traffic never marches in step."""
    m = C.mat(name, (0.06, 0.04, 0.03), 1.0, 0.35)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    N = nt.nodes.new

    def mth(op, a, bb=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, bb)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    tcn = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    nt.links.new(tcn.outputs['Object'], sep.inputs[0])
    along = sep.outputs[axis]
    across = sep.outputs[1 - axis]
    lane = mth('ROUND', mth('DIVIDE', across, pitch))
    wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'
    nt.links.new(lane, wn.inputs['W'])
    gate = mth('GREATER_THAN', wn.outputs['Value'], 1.0 - share)
    t = N('ShaderNodeValue')
    t.outputs[0].default_value = 0.0
    t.outputs[0].keyframe_insert('default_value', frame=1)
    t.outputs[0].default_value = speed * frames
    t.outputs[0].keyframe_insert('default_value', frame=frames)
    off = mth('MULTIPLY', wn.outputs['Value'], 113.0)
    # Speed varies per lane too.
    spd = mth('ADD', 0.7, mth('MULTIPLY', wn.outputs['Value'], 0.6))
    ph = mth('FRACT', mth('DIVIDE', mth('ADD', mth('SUBTRACT', along, mth('MULTIPLY', t.outputs[0], spd)), off), period))
    band = mth('SUBTRACT', 1.0, mth('MULTIPLY', mth('ABSOLUTE', mth('SUBTRACT', ph, 0.5)), 2.0 * period / 7.0), clamp=True)
    band = mth('POWER', band, 2.0)
    stren = mth('MULTIPLY', mth('MULTIPLY', band, gate), strength)
    b.inputs['Emission Color'].default_value = (0.86, 0.92, 1.0, 1)
    nt.links.new(stren, b.inputs['Emission Strength'])
    return m



TRAFFIC_Y = signal_mat('TrafficY', 1, speed=2.2, frames=FRAMES)
TRAFFIC_X = signal_mat('TrafficX', 0, speed=2.2, frames=FRAMES)

# ---------------------------------------------------------------- layout
DIE = 300.0                  # half-size, metres
RING = 34.0                  # pad ring width inside the die edge
XAV = [(-205, 14), (-98, 14), (0, 26), (108, 14), (212, 14)]   # (centre, width)
YAV = [(-212, 14), (-102, 14), (6, 18), (118, 14), (214, 14)]
LIM = DIE - RING

bms = {k: bmesh.new() for k in ('alu', 'alu_dark', 'copper', 'oxide', 'ty', 'tx', 'pad')}


def cube(key, cx, cy, cz, sx, sy, sz):
    bmesh.ops.create_cube(bms[key], size=1.0, matrix=Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)))


def block(cx, cy, sx, sy, h, key='alu'):
    cube(key, cx, cy, h / 2, sx, sy, h)


def roof_detail(cx, cy, sx, sy, h):
    for _ in range(random.randint(0, 5)):
        w = random.uniform(0.6, 2.2)
        cube('alu_dark', cx + random.uniform(-sx, sx) * 0.38, cy + random.uniform(-sy, sy) * 0.38,
             h + w * 0.3, w, w * random.uniform(0.6, 2.4), w * 0.6)


def cells(edges):
    """Spans between avenues (and the pad ring)."""
    out = []
    lo = -LIM
    for c, w in edges:
        out.append((lo, c - w / 2))
        lo = c + w / 2
    out.append((lo, LIM))
    return out


XS = cells(XAV)
YS = cells(YAV)
CORE = {(2, 2), (3, 2), (2, 3)}                  # next to the main avenue, mid-route
MEMORY = {(0, 0), (0, 1), (5, 5), (5, 4), (4, 0), (1, 5), (5, 0)}
CACHE = {(1, 2), (4, 3), (0, 4)}

for i, (x0, x1) in enumerate(XS):
    for j, (y0, y1) in enumerate(YS):
        m = 4.0
        x0m, x1m, y0m, y1m = x0 + m, x1 - m, y0 + m, y1 - m
        if (i, j) in MEMORY:
            bx, byy, gap = 7.0, 12.0, 2.2
            nx = int((x1m - x0m) // (bx + gap))
            ny = int((y1m - y0m) // (byy + gap))
            for a in range(nx):
                for b in range(ny):
                    cx = x0m + (a + 0.5) * (bx + gap)
                    cyy = y0m + (b + 0.5) * (byy + gap)
                    block(cx, cyy, bx, byy, 4.2)
                    cube('alu_dark', cx, cyy, 4.5, bx * 0.8, byy * 0.15, 0.6)
            # Sense-amplifier bars every few rows.
            for b in range(0, ny, 4):
                cyy = y0m + b * (byy + gap) - gap / 2
                cube('copper', (x0m + x1m) / 2, cyy, 1.4, x1m - x0m, 1.2, 2.8)
        elif (i, j) in CACHE:
            sx, syy = x1m - x0m, y1m - y0m
            n = 2
            for a in range(n):
                for b in range(n):
                    cx = x0m + (a + 0.5) * sx / n
                    cyy = y0m + (b + 0.5) * syy / n
                    w, d = sx / n - 6, syy / n - 6
                    block(cx, cyy, w, d, 7.0, 'alu_dark')
                    k = 3.2
                    for u in range(int(w // k)):
                        for v in range(int(d // k)):
                            cube('alu', cx - w / 2 + (u + 0.5) * k, cyy - d / 2 + (v + 0.5) * k, 7.4, 2.0, 2.0, 0.8)
        else:
            core = (i, j) in CORE
            g = 9.0
            nx = int((x1m - x0m) // g)
            ny = int((y1m - y0m) // g)
            used = set()
            for a in range(nx):
                for b in range(ny):
                    if (a, b) in used:
                        continue
                    wa = min(random.choice((1, 1, 1, 2, 2, 3)), nx - a)
                    wb = min(random.choice((1, 1, 2, 2, 3, 4)), ny - b)
                    if any((a + u, b + v) in used for u in range(wa) for v in range(wb)):
                        wa = wb = 1
                    for u in range(wa):
                        for v in range(wb):
                            used.add((a + u, b + v))
                    sx, syy = wa * g - 2.4, wb * g - 2.4
                    cx = x0m + (a + wa / 2) * g
                    cyy = y0m + (b + wb / 2) * g
                    h = 3.0 + min(38.0, random.expovariate(1 / (12.0 if core else 5.5)))
                    key = 'copper' if random.random() < 0.08 else ('alu_dark' if random.random() < 0.4 else 'alu')
                    block(cx, cyy, sx, syy, h, key)
                    roof_detail(cx, cyy, sx, syy, h)
            if core:
                # A stepped tower with fins: the core's landmark.
                cx, cyy = (x0 + x1) / 2, (y0 + y1) / 2
                base, h = min(x1 - x0, y1 - y0) * 0.42, 0.0
                for tier, (scale, th) in enumerate(((1.0, 26), (0.74, 30), (0.5, 26), (0.3, 18))):
                    s = base * scale
                    block(cx, cyy, s, s, h + th, 'alu_dark' if tier % 2 else 'alu')
                    for k in range(-3, 4):
                        cube('alu', cx + k * s / 7, cyy - s / 2 - 0.5, (h + th) / 2, 0.6, 1.0, h + th)
                        cube('alu', cx - s / 2 - 0.5, cyy + k * s / 7, (h + th) / 2, 1.0, 0.6, h + th)
                    h += th * 0.55
        # Local interconnect on the district floor.
        for _ in range(int((x1 - x0) * (y1 - y0) / 900)):
            if random.random() < 0.5:
                yy = random.uniform(y0m, y1m)
                cube('oxide', (x0m + x1m) / 2, yy, 0.12, x1m - x0m, 0.7, 0.24)
            else:
                xx = random.uniform(x0m, x1m)
                cube('oxide', xx, (y0m + y1m) / 2, 0.12, 0.7, y1m - y0m, 0.24)

# Avenues: trace bundles with traffic.
for c, w in XAV:                       # avenues along Y (constant x)
    n = int((w - 2) // 2)
    for k in range(n):
        x = c - (n - 1) + k * 2.0
        cube('ty', x, 0, 0.2, 0.9, 2 * LIM, 0.4)
for c, w in YAV:                       # avenues along X (constant y), broken
    n = int((w - 2) // 2)              # at each crossing so traces never weave
    for k in range(n):
        yy = c - (n - 1) + k * 2.0
        for x0, x1 in XS:
            cube('tx', (x0 + x1) / 2, yy, 0.2, x1 - x0, 0.9, 0.4)

# Pad ring with bond wires.
pad_centres = []
for side in range(4):
    for k in range(-11, 12):
        t = k * 24.0
        p = Vector((t, DIE - RING / 2, 0))
        p.rotate(Matrix.Rotation(side * math.pi / 2, 3, 'Z'))
        cube('pad', p.x, p.y, 0.6, 16.0, 16.0, 1.2)
        pad_centres.append((p, side))


def mesh_from(key, name, material):
    me = bpy.data.meshes.new(name)
    bms[key].to_mesh(me)
    bms[key].free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o


for key, name, mat in (('alu', 'Blocks', ALU), ('alu_dark', 'BlocksDark', ALU_DARK), ('copper', 'Copper', COPPER),
                       ('oxide', 'Interconnect', OXIDE), ('ty', 'TracesY', TRAFFIC_Y), ('tx', 'TracesX', TRAFFIC_X),
                       ('pad', 'Pads', PAD)):
    o = mesh_from(key, name, mat)
    if key in ('alu', 'alu_dark', 'copper', 'pad'):
        bv = o.modifiers.new('Bevel', 'BEVEL')
        bv.width = 0.18
        bv.segments = 2
        bv.limit_method = 'ANGLE'

# Bond wires: gold arcs from each pad up and out past the die edge.
wires = bpy.data.curves.new('BondWires', 'CURVE')
wires.dimensions = '3D'
wires.bevel_depth = 0.9
wires.bevel_resolution = 4
for p, side in pad_centres:
    out = Vector((0, 1, 0))
    out.rotate(Matrix.Rotation(side * math.pi / 2, 3, 'Z'))
    sp = wires.splines.new('BEZIER')
    sp.bezier_points.add(1)
    a, b = sp.bezier_points
    lift = random.uniform(60, 80)
    a.co = p + Vector((0, 0, 1.2))
    a.handle_left = a.co - Vector((0, 0, 10))
    a.handle_right = a.co + Vector((0, 0, lift))
    b.co = p + out * random.uniform(150, 180) + Vector((0, 0, -30))
    b.handle_left = b.co + out * -70 + Vector((0, 0, lift * 0.9))
    b.handle_right = b.co + out * 30
wo = bpy.data.objects.new('BondWires', wires)
bpy.context.collection.objects.link(wo)
wo.data.materials.append(GOLD)

# Ground: the die, and the dark package cavity around it.
bpy.ops.mesh.primitive_plane_add(size=2 * DIE, location=(0, 0, 0))
die = bpy.context.active_object
die.name = 'Die'
die.data.materials.append(SILICON)
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -6))
cav = bpy.context.active_object
cav.name = 'Cavity'
cav.data.materials.append(CAVITY)
C.box('DieEdge', (2 * DIE, 2 * DIE, 6), SILICON, loc=(0, 0, -3), bevel=0.0)
die.location.z = 0.001

# ---------------------------------------------------------------- light
moon_d = bpy.data.lights.new('Moon', 'SUN')
moon_d.energy = 1.0
moon_d.angle = math.radians(1.5)
moon_d.color = (0.74, 0.82, 1.0)
moon = bpy.data.objects.new('Moon', moon_d)
bpy.context.collection.objects.link(moon)
moon.rotation_euler = (math.radians(70), 0, math.radians(200))
# A low cool backlight from the far end of the main avenue: every building
# edge facing the camera route picks up a fine glint.
back_d = bpy.data.lights.new('Back', 'SUN')
back_d.energy = 0.9
back_d.angle = math.radians(3)
back_d.color = (0.70, 0.80, 1.0)
back = bpy.data.objects.new('Back', back_d)
bpy.context.collection.objects.link(back)
back.rotation_euler = (math.radians(82), 0, math.radians(172))

# ---------------------------------------------------------------- camera
focus = C.empty('Focus', (0, 0, 4))
cam = C.camera(sc, lens=30, fstop=4.0, focus=focus)
cam.data.clip_start = 0.1
cam.data.clip_end = 6000


def ck(f, loc, look, lens=None):
    cam.location = loc
    C.aim(cam, look)
    C.key(cam, f, loc=Vector(loc), rot=cam.rotation_euler.copy())
    focus.location = look
    focus.keyframe_insert('location', frame=f)
    if lens:
        cam.data.lens = lens
        cam.data.keyframe_insert('lens', frame=f)


ck(1, (2.0, -262, 5.5), (0, -200, 4.5), 30)
ck(45, (3.0, -150, 6.5), (-2, -80, 7), 30)
ck(90, (5.0, -40, 12), (-8, 40, 14), 28)
ck(122, (-30, -150, 120), (0, 30, 6), 26)
ck(FRAMES, (-70, -330, 330), (10, 40, -10), 24)

vs = sc.view_settings
vs.exposure = 6.0
vs.keyframe_insert('exposure', frame=1)
vs.exposure = 0.4
vs.keyframe_insert('exposure', frame=16)

# ---------------------------------------------------------------- grade
vl = sc.view_layers[0]
vl.use_pass_mist = True
sc.world.mist_settings.start = 80
sc.world.mist_settings.depth = 900
sc.world.mist_settings.falloff = 'QUADRATIC'

comp = bpy.data.node_groups.new('Grade', 'CompositorNodeTree')
sc.compositing_node_group = comp
rl = comp.nodes.new('CompositorNodeRLayers')
# Distance falls off to black (depth without haze).
try:
    mix = comp.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    a_in, b_in, f_in, m_out = mix.inputs[6], mix.inputs[7], mix.inputs[0], mix.outputs[2]
except Exception:
    mix = comp.nodes.new('CompositorNodeMixRGB')
    a_in, b_in, f_in, m_out = mix.inputs[1], mix.inputs[2], mix.inputs[0], mix.outputs[0]
b_in.default_value = (0, 0, 0, 1)
fmul = comp.nodes.new('ShaderNodeMath')
fmul.operation = 'MULTIPLY'
fmul.inputs[1].default_value = 0.85
comp.links.new(rl.outputs['Mist'], fmul.inputs[0])
comp.links.new(fmul.outputs[0], f_in)
comp.links.new(rl.outputs['Image'], a_in)
gl = comp.nodes.new('CompositorNodeGlare')
for name, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.0), ('Strength', 0.32), ('Size', 0.65)):
    if name in gl.inputs:
        try:
            gl.inputs[name].default_value = v
        except Exception:
            pass
comp.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
out = comp.nodes.new('NodeGroupOutput')
comp.links.new(m_out, gl.inputs['Image'])
comp.links.new(gl.outputs['Image'], out.inputs[0])

C.linear_material_keys()
C.finish(sc, 'silicon-city', opt, preview_frames=(1, 45, 90, 150))
