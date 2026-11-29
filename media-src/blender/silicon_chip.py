"""Silicon City, part one: the mark.

A macro product shot in a dark studio. A matte-black chip package sits on a
near-black circuit board, its silver gull-wing leads soldered to pads with
traces fanning out under the solder mask. Oscar's cat is laser-etched on the
lid (frosted, lighter than the epoxy); its eyes are two pinholes with light
inside. A strip light's highlight sweeps across the leads as the camera glides
in, then the camera pushes into the right eye and the light blooms to white,
which hands over to part two (silicon_city.py).

Built at true scale (metres) so depth of field behaves like a real macro lens.

    blender -b -P media-src/blender/silicon_chip.py -- [--preview] [--frames 1,45,90] [--save]
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import cat as CAT

opt = C.cli()
FRAMES = 90
MM = 0.001
random.seed(7)

sc = C.reset('silicon-chip', w=1920, h=1080, fps=30, frames=FRAMES, samples=384)
cy = sc.cycles
cy.adaptive_threshold = 0.008
cy.sample_clamp_indirect = 3.0
# OpenImageDenoise with albedo + normal guides keeps fine detail that OptiX
# smears (the main softness in the previous film's renders).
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
sc.view_settings.exposure = 0.0
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.0008, 0.0009, 0.0011, 1)


# ---------------------------------------------------------------- materials
def micro(m, scale, dist, rough_var=0.0):
    """Fine surface texture at real scale: noise bump with a physical height."""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 8
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 1.0
    bp.inputs['Distance'].default_value = dist
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs[0], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if rough_var:
        base = b.inputs['Roughness'].default_value
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = base - rough_var
        mr.inputs['To Max'].default_value = base + rough_var
        nt.links.new(nz.outputs[0], mr.inputs['Value'])
        nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    return m


MASK = micro(C.mat('SolderMask', (0.010, 0.011, 0.012), 0.0, 0.42, **{'Coat Weight': 0.7, 'Coat Roughness': 0.1}), 1800, 0.000004, 0.06)
TRACE = C.mat('MaskedCopper', (0.05, 0.036, 0.026), 0.0, 0.36, **{'Coat Weight': 0.7, 'Coat Roughness': 0.1})


def signal(m, speed_mm, frames, strength=4.0, share=0.22):
    """Pulses of light running inward along a share of the traces: the
    film's motif (signal as light), picked up again by the city in part two.
    Distance is square (max |x|,|y|) to match the four-sided fan-out; each
    trace's lane picks whether it carries a pulse."""
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    N = nt.nodes.new
    def math_(op, a, b=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    ax = math_('ABSOLUTE', sep.outputs[0]); ay = math_('ABSOLUTE', sep.outputs[1])
    d = math_('MULTIPLY', math_('MAXIMUM', ax, ay), 1000.0)
    perp = math_('MULTIPLY', math_('MINIMUM', ax, ay), 1000.0)
    lane = math_('ROUND', math_('DIVIDE', perp, 0.875))
    wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'
    nt.links.new(lane, wn.inputs['W'])
    gate = math_('GREATER_THAN', wn.outputs['Value'], 1.0 - share)
    t = N('ShaderNodeValue')
    t.outputs[0].default_value = 0.0
    t.outputs[0].keyframe_insert('default_value', frame=1)
    t.outputs[0].default_value = speed_mm * frames
    t.outputs[0].keyframe_insert('default_value', frame=frames)
    # Per-lane offset so the pulses do not march in step.
    off = math_('MULTIPLY', wn.outputs['Value'], 37.0)
    ph = math_('FRACT', math_('DIVIDE', math_('ADD', math_('ADD', d, t.outputs[0]), off), 16.0))
    band = math_('SUBTRACT', 1.0, math_('MULTIPLY', math_('ABSOLUTE', math_('SUBTRACT', ph, 0.5)), 14.0), clamp=True)
    band = math_('POWER', band, 3.0)
    fade = math_('SUBTRACT', 1.0, math_('DIVIDE', math_('SUBTRACT', d, 14.0), 26.0), clamp=True)
    stren = math_('MULTIPLY', math_('MULTIPLY', math_('MULTIPLY', band, gate), fade), strength)
    b.inputs['Emission Color'].default_value = (0.86, 0.92, 1.0, 1)
    nt.links.new(stren, b.inputs['Emission Strength'])
    return m


signal(TRACE, speed_mm=0.45, frames=FRAMES)

EPOXY = micro(C.mat('Epoxy', (0.012, 0.012, 0.013), 0.0, 0.36), 14000, 0.0000012, 0.08)
ETCH = micro(C.mat('LaserEtch', (0.17, 0.17, 0.175), 0.0, 0.8), 9000, 0.000002)
TIN = micro(C.mat('Tin', (0.78, 0.78, 0.77), 1.0, 0.2), 6000, 0.0000008, 0.05)
CERAMIC = C.mat('Ceramic', (0.30, 0.22, 0.15), 0.0, 0.5)
HOLE = C.mat('ViaHole', (0.002, 0.002, 0.002), 0.0, 0.6)
EYE = C.emit('EyeLight', (1.0, 1.0, 1.0), 10.0)

# ---------------------------------------------------------------- board
bpy.ops.mesh.primitive_plane_add(size=0.5, location=(0, 0, 0))
board = bpy.context.active_object
board.name = 'Board'
board.data.materials.append(MASK)

# ---------------------------------------------------------------- package
BODY = 20.0      # mm square
BASE = 0.1       # stand-off
H = 1.4          # body height
TOP = BASE + H
pkg = C.box('Package', (BODY * MM, BODY * MM, H * MM), EPOXY, loc=(0, 0, (BASE + H / 2) * MM), bevel=0.14 * MM)

# Cat mark on the lid (logo units -> mm). Eyes are holes through the etch and
# into the epoxy, with light at the bottom.
S = 13.0                     # mm per 100 logo units
OFF_Y = 1.6
EYE_R = 5.6 / 100 * S


def lid(x, y):
    return ((x - 52) / 100 * S, (56 - y) / 100 * S + OFF_Y)


eye_pos = [lid(ex, ey) for ex, ey in CAT.EYES]
cutters = []
for ex, ey in eye_pos:
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=EYE_R * MM, depth=1.2 * MM, location=(ex * MM, ey * MM, TOP * MM))
    cutters.append(bpy.context.active_object)
# Pin-1 dimple.
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9 * MM, location=(-7.6 * MM, -7.6 * MM, (TOP + 0.75) * MM), segments=48, ring_count=24)
cutters.append(bpy.context.active_object)
C.cut(pkg, cutters)
# Flat faces stay flat-shaded: smooth shading bends across the triangles the
# boolean cuts leave on the lid and shows as a diagonal crease.
for poly in pkg.data.polygons:
    if abs(poly.normal.z) > 0.999 or abs(poly.normal.x) > 0.999 or abs(poly.normal.y) > 0.999:
        poly.use_smooth = False

for i, (ex, ey) in enumerate(eye_pos):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=(EYE_R - 0.01) * MM, depth=0.02 * MM, location=(ex * MM, ey * MM, (TOP - 0.55) * MM))
    e = bpy.context.active_object
    e.name = 'Eye%d' % i
    e.data.materials.append(EYE)

cu = bpy.data.curves.new('Etch', 'CURVE')
cu.dimensions = '2D'
for mode in ('BOTH', 'FULL'):
    try:
        cu.fill_mode = mode
        break
    except Exception:
        pass
cu.extrude = 0.0015 * MM
sp = cu.splines.new('POLY')
pts = [lid(x, y) for (x, y), _ in CAT.SEGS]
sp.points.add(len(pts) - 1)
for p, (x, y) in zip(sp.points, pts):
    p.co = (x * MM, y * MM, 0, 1)
sp.use_cyclic_u = True
for ex, ey in eye_pos:          # inner rings punch the eyes out of the etch
    ring = cu.splines.new('POLY')
    ring.points.add(63)
    for k, p in enumerate(ring.points):
        a = 2 * math.pi * k / 64
        p.co = ((ex + (EYE_R + 0.06) * math.cos(a)) * MM, (ey + (EYE_R + 0.06) * math.sin(a)) * MM, 0, 1)
    ring.use_cyclic_u = True
etch = bpy.data.objects.new('Etch', cu)
bpy.context.collection.objects.link(etch)
etch.location = (0, 0, (TOP + 0.002) * MM)
etch.data.materials.append(ETCH)


def label(body, size, y, font_file=None, spacing=1.0):
    t = bpy.data.curves.new('Label', 'FONT')
    t.body = body
    t.size = size * MM
    t.align_x = 'CENTER'
    t.align_y = 'CENTER'
    t.space_character = spacing
    t.extrude = 0.0015 * MM
    path = os.path.join('C:/Windows/Fonts', font_file) if font_file else None
    if path and os.path.exists(path):
        t.font = bpy.data.fonts.load(path)
    o = bpy.data.objects.new('Label', t)
    bpy.context.collection.objects.link(o)
    o.location = (0, y * MM, (TOP + 0.002) * MM)
    o.data.materials.append(ETCH)
    return o


label('NOPS', 2.1, -5.4, 'bahnschrift.ttf', 1.25)
label('OS-26  1128  MCR', 0.78, -7.3, 'consola.ttf', 1.1)

# ---------------------------------------------------------------- leads, pads, traces
PINS = 36
PITCH = 0.5
EDGE = BODY / 2
lead_path = [(-0.4, 0.75), (0.1, 0.75), (0.2, 0.735), (0.28, 0.68), (0.34, 0.55), (0.42, 0.26),
             (0.48, 0.15), (0.56, 0.095), (0.68, 0.078), (1.3, 0.075)]
T, W = 0.13, 0.22


def add_lead(bm, mat):
    """One gull-wing lead swept along lead_path (x out from the body edge, z up)."""
    rings = []
    n = len(lead_path)
    for i, (x, z) in enumerate(lead_path):
        a = Vector(lead_path[max(0, i - 1)])
        b = Vector(lead_path[min(n - 1, i + 1)])
        d = (b - a).normalized()
        nx, nz = -d.y, d.x
        ring = []
        for sy, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            ring.append(bm.verts.new(mat @ Vector(((x + sn * nx * T / 2) * MM, sy * W / 2 * MM, (z + sn * nz * T / 2) * MM))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def add_box(bm, mat, cx, cy, cz, sx, sy, sz):
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat @ Matrix.Translation((cx * MM, cy * MM, cz * MM)) @ Matrix.Diagonal((sx * MM, sy * MM, sz * MM, 1)))
    return res


def add_strip(bm, mat, a, b, w, z0, hgt):
    """A flat trace segment from a to b (mm, in the side's local frame)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length + w * 0.98      # overlap the joints
    ang = math.atan2(d.y, d.x)
    c = (a + b) / 2
    m = mat @ Matrix.Translation((c.x * MM, c.y * MM, (z0 + hgt / 2) * MM)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((L * MM, w * MM, hgt * MM, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


bm_lead, bm_pad, bm_trace, bm_via, bm_hole = (bmesh.new() for _ in range(5))
vias = []
for side in range(4):
    rot = Matrix.Rotation(side * math.pi / 2, 4, 'Z')
    edge = rot @ Matrix.Translation((EDGE * MM, 0, 0))
    for i in range(PINS):
        y = (i - (PINS - 1) / 2) * PITCH
        add_lead(bm_lead, edge @ Matrix.Translation((0, y * MM, 0)))
        add_box(bm_pad, edge, 0.95, y, 0.009, 1.5, 0.3, 0.018)
        # Trace: straight out, a 45-degree jog to fan out, then straight on.
        x0 = 1.7
        l1 = 0.6 + random.random() * 2.2
        y1 = y * 1.75
        jog = abs(y1 - y)
        p = [(x0, y), (x0 + l1, y), (x0 + l1 + jog, y1), (x0 + l1 + jog + 40, y1)]
        for a, b in zip(p, p[1:]):
            add_strip(bm_trace, edge, a, b, 0.17, 0.0, 0.022)
        if random.random() < 0.18:
            vx = x0 + l1 + jog + 3 + random.random() * 9
            vias.append((edge, vx, y1))
for edge, vx, vy in vias:
    m = edge @ Matrix.Translation((vx * MM, vy * MM, 0))
    bmesh.ops.create_cone(bm_via, cap_ends=True, segments=32, radius1=0.32 * MM, radius2=0.32 * MM, depth=0.03 * MM, matrix=m)
    bmesh.ops.create_cone(bm_hole, cap_ends=True, segments=24, radius1=0.13 * MM, radius2=0.13 * MM, depth=0.032 * MM, matrix=m @ Matrix.Translation((0, 0, 0.002 * MM)))


def mesh_from(bm, name, material, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return o


leads = mesh_from(bm_lead, 'Leads', TIN, smooth=True)
leads.modifiers.new('Bevel', 'BEVEL').width = 0.02 * MM
mesh_from(bm_pad, 'Pads', TIN)
mesh_from(bm_trace, 'Traces', TRACE)
mesh_from(bm_via, 'Vias', TIN)
mesh_from(bm_hole, 'ViaHoles', HOLE)

# A few 0603 capacitors for scale.
bm_cap, bm_cap_end = bmesh.new(), bmesh.new()
for (x, y, r) in ((14.5, 6.0, 0), (14.5, 8.4, 0), (-6.0, 14.6, 90), (-3.6, 14.6, 90), (-14.8, -9.0, 0), (9.0, -15.0, 90)):
    m = Matrix.Translation((x * MM, y * MM, 0)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    add_box(bm_cap, m, 0, 0, 0.42, 1.0, 0.8, 0.8)
    for s in (-1, 1):
        add_box(bm_cap_end, m, s * 0.66, 0, 0.42, 0.32, 0.82, 0.82)
caps = mesh_from(bm_cap, 'Caps', CERAMIC)
caps.modifiers.new('Bevel', 'BEVEL').width = 0.06 * MM
ends = mesh_from(bm_cap_end, 'CapEnds', TIN)
ends.modifiers.new('Bevel', 'BEVEL').width = 0.06 * MM

# ---------------------------------------------------------------- light
# A large soft panel low behind the chip: its gradient reflects across the lid
# toward the camera (the classic product-shot sheen). A thin strip sweeps
# across the same zone; a faint top light lifts the leads.
key = C.area('Panel', (0.02, 0.20, 0.085), (0, 0, 0.001), 0.22, 0.022, color=(1.0, 0.98, 0.96), size_y=0.03)
top = C.area('Top', (-0.04, -0.02, 0.30), (0, 0, 0), 0.25, 0.008)
rim = C.area('Rim', (0.14, 0.12, 0.03), (0, 0, 0.002), 0.08, 0.02, color=(0.80, 0.88, 1.0))
strip = C.area('Strip', (-0.12, 0.16, 0.07), (0, 0, 0), 0.006, 0.05, size_y=0.30)
strip.data.shape = 'RECTANGLE'
for f, x in ((1, -0.12), (FRAMES, 0.12)):
    strip.location = (x, 0.16, 0.07)
    C.aim(strip, (x * 0.15, 0, 0))
    C.key(strip, f, loc=strip.location.copy(), rot=strip.rotation_euler.copy())

# ---------------------------------------------------------------- camera
focus = C.empty('Focus', (0.0015, 0.0, TOP * MM))
cam = C.camera(sc, lens=100, fstop=32.0, focus=focus)
cam.data.clip_start = 0.0002
cam.data.clip_end = 2.0
ex, ey = eye_pos[1]
EYE_W = Vector((ex * MM, ey * MM, TOP * MM))


def ck(f, loc, look, fstop=None):
    cam.location = loc
    C.aim(cam, look)
    C.key(cam, f, loc=Vector(loc), rot=cam.rotation_euler.copy())
    focus.location = look
    focus.keyframe_insert('location', frame=f)
    if fstop:
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.keyframe_insert('aperture_fstop', frame=f)


ck(1, (-0.030, -0.072, 0.030), (-0.0045, 0.0035, TOP * MM), 32.0)
ck(40, (-0.014, -0.046, 0.022), (-0.0005, 0.003, TOP * MM))
ck(72, EYE_W + Vector((-0.0012, -0.011, 0.011)), EYE_W, 22.0)
ck(FRAMES, EYE_W + Vector((0, -0.0006, 0.0016)), EYE_W)

vs = sc.view_settings
vs.exposure = 0.0
vs.keyframe_insert('exposure', frame=70)
vs.exposure = 6.0
vs.keyframe_insert('exposure', frame=FRAMES)

# ---------------------------------------------------------------- grade
comp = bpy.data.node_groups.new('Grade', 'CompositorNodeTree')
sc.compositing_node_group = comp
rl = comp.nodes.new('CompositorNodeRLayers')
gl = comp.nodes.new('CompositorNodeGlare')
for name, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.6), ('Strength', 0.28), ('Size', 0.6)):
    if name in gl.inputs:
        try:
            gl.inputs[name].default_value = v
        except Exception:
            pass
comp.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
out = comp.nodes.new('NodeGroupOutput')
comp.links.new(rl.outputs['Image'], gl.inputs['Image'])
comp.links.new(gl.outputs['Image'], out.inputs[0])

# Signal pulses travel at a constant speed (no ease in or out).
C.linear_material_keys()

C.finish(sc, 'silicon-chip', opt, preview_frames=(1, 40, 72))
