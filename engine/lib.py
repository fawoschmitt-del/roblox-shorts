"""Grundbausteine: Material, Formen, Figur, Licht, Kamera-Helfer."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
sin, cos, pi = math.sin, math.cos, math.pi
S = bpy.context.scene; COL = S.collection

MATS = {}
NAMED = dict(yellow='ffd23e', white='f4f4f4', black='15151c', red='e8323c', blue='2f7df0', green='37b36a', pink='f15fa6',
             purple='7a3fc4', orange='ff8a1f', grey='7c8494', brown='6b3f22', teal='17b8b0', gold='ffc928', tan='f2b98c',
             darkpurple='5b2c99', beige='d2a468', navy='35508f', light='ffddb8', dark='6f4630', skinbrown='8d5a3a', lime='a8e04a',
             darkgreen='2d6e3e', sky='9fe3ff', cream='fff0cf', maroon='8c2f2f', blond='f0c860', silver='c9ced8')
SKIN = dict(yellow='ffd23e', light='f7cda4', tan='e0a878', brown='8d5a3a', dark='6f4630', peach='f5c199')
def hexof(c, skin=False):
    c = str(c).lower().lstrip('#')
    if skin and c in SKIN: return SKIN[c]
    return NAMED.get(c, c if re.fullmatch('[0-9a-f]{6}', c) else '888888')
import re
def mat(name, hexcol='', rough=.45, emit=0):
    if name in MATS: return MATS[name]
    hexcol = hexcol or name
    c = [int(hexcol[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m
def col(c, skin=False, rough=.45, emit=0):
    h = hexof(c, skin); return mat(f'c{h}{rough}{emit}', h, rough, emit)
def _ramp(m, src, lo, hi):
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (*lo, 1); r.color_ramp.elements[1].color = (*hi, 1)
    nt.links.new(src, r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); return m
def rauh(m, scale=3, amt=.1):
    """Leichtes Rauschen auf der Grundfarbe (Asphalt, Putz, Gehweg). Koordinaten in Metern."""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if b.inputs['Base Color'].is_linked: return m
    c = b.inputs['Base Color'].default_value[:3]; tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    return _ramp(m, n.outputs['Fac'], [x * (1 - amt) for x in c], [min(1, x * (1 + amt)) for x in c])
def verlauf(name, unten, oben, rough=.08, emit=0):
    """Fensterglas: unten dunkel, oben hell wie eine Spiegelung (Generated-Z der Box)."""
    m = mat(name, oben, rough, emit); nt = m.node_tree
    if len(nt.nodes) > 2: return m
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    lin = lambda h: [(int(h[i:i+2], 16) / 255) ** 2.2 for i in (0, 2, 4)]
    return _ramp(m, sp.outputs['Z'], lin(unten), lin(oben))
def stoff(m, scale=42, tief=.16, amt=.07):
    """Gewebe: feine Webstruktur (Bump) und leichte Farbflecken. Haare: scale klein, gestreckt."""
    if m.get('stoff'): return m
    m['stoff'] = 1; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexNoise'); bu = nt.nodes.new('ShaderNodeBump')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale * .35); nt.links.new(tc.outputs['Object'], mp.inputs[0]); w.inputs['Scale'].default_value = 1; nt.links.new(mp.outputs[0], w.inputs['Vector'])
    bu.inputs['Strength'].default_value = tief; bu.inputs['Distance'].default_value = .02; nt.links.new(w.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = max(.72, b.inputs['Roughness'].default_value); return rauh(m, 2.2, amt)
def eigen(m, art):                                              # eigenes Material fuer Shirt/Hose/Haare, sonst bekommt gleiche Farbe das falsche Muster
    n = m.name + art
    if n not in MATS: MATS[n] = m.copy(); MATS[n].name = n
    return MATS[n]
def straehnen(m):
    if m.get('stoff'): return m
    m['stoff'] = 1; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].default_value[:3]
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (13, 13, 1.6); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector']); return _ramp(m, n.outputs['Fac'], [x * .62 for x in c], [min(1, x * 1.4 + .02) for x in c])
BLACK = mat('black', '15151c', .3); WHITE = mat('white', 'ffffff', .4); GLOW = mat('glow', 'ffffff', .5, .6)

def obj(name, bm, loc, m, parent=None, bevel=0, smooth=False, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.parent = parent; me.materials.append(m)
    if smooth or bevel:
        for p in me.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'; b.harden_normals = True
    return o
def box(name, size, loc, m, parent=None, bevel=.05, rot=(0, 0, 0), off=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co[i] * size[i] + off[i] for i in range(3)))
    return obj(name, bm, loc, m, parent, bevel, rot=rot)
def cone(name, r1, r2, h, loc, m, parent=None, seg=12, rot=(0, 0, 0), bevel=0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    return obj(name, bm, loc, m, parent, bevel, rot=rot)
def ball(name, r, loc, m, parent=None, scale=(1, 1, 1), low=False):
    bm = bmesh.new()
    if low: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    else: bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=r)
    o = obj(name, bm, loc, m, parent, smooth=not low); o.scale = scale; return o
def torus(name, R, r, loc, m, parent=None, rot=(0, 0, 0)):
    bm = bmesh.new(); seg, ring = 32, 10
    verts = [[bm.verts.new(((R + r * cos(b)) * cos(a), (R + r * cos(b)) * sin(a), r * sin(b))) for b in [j * 2 * pi / ring for j in range(ring)]] for a in [i * 2 * pi / seg for i in range(seg)]]
    for i in range(seg):
        for j in range(ring): bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % ring], verts[i][(j + 1) % ring]))
    return obj(name, bm, loc, m, parent, 0, True, rot)
def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); COL.objects.link(o); o.location = loc; o.parent = parent; return o
def arc(name, w, dip, thick, loc, parent):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = thick; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); n = 14; sp.points.add(n)
    for i in range(n + 1): t = i / n * 2 - 1; sp.points[i].co = (t * w, 0, dip * (t * t - 1), 1)
    o = bpy.data.objects.new(name, cu); COL.objects.link(o); cu.materials.append(BLACK); o.location = loc; o.parent = parent; return o
import glob as _g, os
FONT = bpy.data.fonts.load(next(p for p in [os.environ.get('FONT', ''), 'C:/Windows/Fonts/ariblk.ttf', *_g.glob('/usr/share/fonts/**/Roboto-Black.ttf', recursive=True), *_g.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf', recursive=True)] if p and os.path.exists(p)))
def text(name, body, size, loc, m, parent=None, rot=(pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.font = FONT; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.materials.append(m); o = bpy.data.objects.new(name, cu); COL.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
_NACH = {}                                                         # Nachkommen merken: children_recursive durchsucht jedes Mal die ganze Szene
def hide(o, h):
    if o.name not in _NACH: _NACH[o.name] = [o, *o.children_recursive]
    for c in _NACH[o.name]:
        if c.hide_render != h: c.hide_render = h                  # nur echte Aenderungen, jede kostet Blender viel Zeit

# ---------------------------------------------------------------- Figur (schaut nach -Y)
LEG, TOR = 1.2, 1.25
KNOE = .2; BEIN = (LEG - KNOE) / 2; SCHULTER = TOR - .14; OARM, UARM = .42, .58          # Knoechelhoehe, halbes Bein, Schulter, Ober- und Unterarm bis zur Handmitte
class Figure: pass
def figure(name, loc, rotz, scale, skin, shirt, pants, shoe, hair, style, mouth='smile', head=1.0):
    f = Figure(); f.name = name
    f.root = empty(name, loc); f.root.rotation_euler.z = rotz; f.root.scale = (scale,) * 3
    f.hip = empty(name + 'hip', (0, 0, LEG), f.root); sock = mat('sock', 'f4f4f4')
    f.legs, f.shins, f.feet = [], [], []; shirt, pants, hair = eigen(shirt, 'S'), eigen(pants, 'H'), eigen(hair, 'F'); stoff(shirt); stoff(pants, 60, .2, .1); straehnen(hair); naht = mat('nahtfaden', 'e9e4d8', .8)
    f.becken = box(name + 'becken', (1.17, .6, .3), (0, 0, LEG), pants, f.root, .06, off=(0, 0, -.1))
    for sx in (-1, 1):                                            # Oberschenkel, Unterschenkel und Fuss haengen an root, glied() stellt sie
        th, sh = empty(name + 'legw', (sx * .3, 0, LEG), f.root), empty(name + 'shinw', (sx * .3, 0, LEG - BEIN), f.root); f.legs.append(th); f.shins.append(sh)
        box(name + 'leg', (.56, .58, BEIN + .1), (0, 0, 0), pants, th, .05, off=(0, 0, -BEIN / 2)); box(name + 'tasche', (.22, .03, .2), (0, -.295, -.24), pants, th, .02)
        zyl = cone(name + 'knie', .285, .285, .552, (0, 0, 0), pants, sh, 20, (0, pi / 2, 0)); zyl.data.shade_smooth()
        box(name + 'wade', (.555, .575, BEIN), (0, 0, 0), pants, sh, .05, off=(0, 0, -BEIN / 2)); box(name + 'saum', (.58, .6, .05), (0, 0, -BEIN + .03), pants, sh, .015)
        box(name + 'sock', (.46, .46, .7), (0, 0, -BEIN + .3), sock, sh, .05)
        ft = empty(name + 'foot', (sx * .3, 0, 0), f.root); f.feet.append(ft)
        box(name + 'shoe', (.6, .76, .24), (0, -.07, .14), shoe, ft, .07); box(name + 'sole', (.64, .82, .07), (0, -.07, .035), mat('sohle', 'ecebe6', .7), ft, .02)
        for k in range(3): box(name + 'senkel', (.3, .035, .035), (0, -.2 - k * .09, .262), WHITE if shoe != WHITE else mat('senkel', '9aa3b5'), ft, .01, (0, 0, .12 * (-1) ** k))
        box(name + 'kappe', (.5, .16, .13), (0, -.4, .12), mat('kappe', 'f4f4f4', .5), ft, .04)
    box(name + 'torso', (1.2, .62, TOR), (0, 0, TOR / 2), shirt, f.hip, .07)
    box(name + 'belt', (1.24, .66, .14), (0, 0, .07), mat('guertel', '2b2b33', .5), f.hip, .03); box(name + 'buckle', (.24, .05, .13), (0, -.335, .07), mat('silber', 'c9ced8', .3), f.hip, .02)
    box(name + 'kragen', (.66, .5, .1), (0, -.03, TOR), shirt, f.hip, .04); box(name + 'saumt', (1.225, .645, .05), (0, 0, .19), shirt, f.hip, .02)
    f.arms, f.fore, f.hand = [], [], []; skinf = eigen(skin, 'D')
    if not skinf.get('d'): skinf['d'] = 1; q = next(n for n in skinf.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; q.default_value = [x * .55 for x in q.default_value[:3]] + [1]
    for sx in (-1, 1):                                            # Oberarm und Unterarm haengen am Oberkoerper, die Hand am Unterarm
        a, v = empty(name + 'arm', (sx * .87, 0, SCHULTER), f.hip), empty(name + 'fore', (sx * .87, 0, SCHULTER - OARM), f.hip); f.arms.append(a); f.fore.append(v)
        box(name + 'sleeve', (.5, .56, OARM + .2), (0, 0, 0), shirt, a, .06, off=(0, 0, -(OARM - .1) / 2))
        zyl = cone(name + 'elle', .262, .262, .492, (0, 0, 0), shirt, v, 20, (0, pi / 2, 0)); zyl.data.shade_smooth()
        box(name + 'sleeve2', (.495, .54, .2), (0, 0, -.1), shirt, v, .04); box(name + 'cuff', (.54, .6, .09), (0, 0, -.17), shirt, v, .03)
        box(name + 'hand', (.46, .5, .58), (0, 0, -.45), skin, v, .09); box(name + 'thumb', (.13, .17, .26), (-sx * .25, -.12, -.4), skin, v, .05)
        for k in (-1, 0, 1): box(name + 'finger', (.02, .05, .2), (k * .115, -.243, -.66), skinf, v, 0)
        f.hand.append(empty(name + 'hr', (0, 0, -UARM), v))
    f.head = empty(name + 'head', (0, 0, TOR + .02), f.hip); f.head.scale = (head,) * 3
    box(name + 'face', (1.0, .94, .94), (0, 0, .49), skin, f.head, .17)
    y = -.475; f.eyes = []
    for sx in (-1, 1):
        e = empty(name + 'eye', (sx * .2, y, .58), f.head); f.eyes.append(e)
        ball(name + 'ball', .1, (0, 0, 0), BLACK, e, (.85, .25, 1.35)); ball(name + 'shine', .035, (.025, -.022, .05), GLOW, e, (1, .4, 1))
    for sx in (-1, 1): ball(name + 'cheek', .075, (sx * .34, -.47, .38), mat('wange', 'ff9aa8', .8), f.head, (1.3, .15, .75))
    for sx in (-1, 1): box(name + 'ohr', (.1, .2, .26), (sx * .53, .02, .47), skin, f.head, .045)
    box(name + 'nase', (.1, .07, .08), (0, -.485, .45), skin, f.head, .03)
    f.brows = [box(name + 'brow', (.21, .05, .05), (sx * .2, y, .78), hair, f.head, .015) for sx in (-1, 1)]
    f.mouth = arc(name + 'smile', .16, .09, .022, (0, y - .005, .33), f.head)
    f.open = empty(name + 'openw', (0, y - .012, .3), f.head); mundform(name, f.open)
    f.lach = [arc(name + 'lach', .1, -.09, .028, (sx * .2, y - .012, .56), f.head) for sx in (-1, 1)]
    f.flat = mouth == 'flat'; f.hs = head; f.haarm = hair; f.fx = {}; f.stand = []
    top = 1.0
    if style == 'messy':
        box(name + 'h', (1.1, 1.06, .3), (0, .03, .95), hair, f.head, .12); box(name + 'h2', (1.1, .34, .75), (0, .37, .66), hair, f.head, .12)
        for sx in (-1, 1): box(name + 'h3', (.12, .55, .45), (sx * .52, .16, .76), hair, f.head, .05)
        for i in range(15):
            a = i * 2.4; r = .5 * math.sqrt((i + .3) / 15); tilt = r * 1.9
            d = Vector((cos(a) * sin(tilt), sin(a) * sin(tilt), cos(tilt)))
            cone(name + 'spike', .2, .015, .5, Vector((cos(a) * r, sin(a) * r + .03, 1.06)) + d * .14, hair, f.head, 6, d.to_track_quat('Z', 'Y').to_euler())
        for i, x in enumerate((-.36, -.12, .13, .37)): cone(name + 'fringe', .15, .01, .3, (x, -.49, .86 - .03 * (i % 2)), hair, f.head, 4, (pi, 0, .3)).scale.y = .5
        top = 1.45
    elif style == 'slab':
        box(name + 'h', (1.08, 1.0, .26), (0, .03, .96), hair, f.head, .08); box(name + 'h2', (1.08, .3, .6), (0, .38, .66), hair, f.head, .08)
        box(name + 'h3', (.7, .3, .22), (.14, -.4, 1.04), hair, f.head, .08, (0, -.15, 0)); top = 1.15
    elif style == 'bun':
        box(name + 'h', (1.08, 1.04, .24), (0, .04, .95), hair, f.head, .11); box(name + 'h3', (1.08, .3, .7), (0, .4, .66), hair, f.head, .11); ball(name + 'h2', .27, (0, .1, 1.24), hair, f.head); top = 1.5
    elif style == 'cap':
        box(name + 'h', (1.08, 1.04, .36), (0, .02, .96), hair, f.head, .14); box(name + 'h2', (.8, .5, .07), (0, -.62, .84), hair, f.head, .03); top = 1.15
    elif style == 'long':
        box(name + 'h', (1.1, 1.0, .24), (0, .04, .95), hair, f.head, .1); box(name + 'h2', (1.1, .3, 1.25), (0, .42, .38), hair, f.head, .1)
        for sx in (-1, 1): box(name + 'h3', (.14, .5, .8), (sx * .52, .2, .55), hair, f.head, .05)
        top = 1.1
    elif style == 'tophat':
        cone(name + 'h', .72, .72, .08, (0, 0, .98), hair, f.head, 24); cone(name + 'h2', .46, .5, .85, (0, 0, 1.4), hair, f.head, 24)
        cone(name + 'h3', .475, .48, .16, (0, 0, 1.1), mat('gold', 'ffc928', .3), f.head, 24); top = 1.85
    elif style == 'crown':
        box(name + 'h', (1.08, 1.0, .24), (0, .04, .95), hair, f.head, .1); top = 1.6; crown(name, f.head, 1.07)
    f.top = top
    f.hand_r = f.hand[1]; return f
def crown(name, parent, z):
    g = mat('gold', 'ffc928', .3); cone(name + 'kr', .5, .52, .3, (0, 0, z + .15), g, parent, 8)
    for i in range(8): a = i * pi / 4; cone(name + 'kz', .09, .0, .22, (cos(a) * .46, sin(a) * .46, z + .4), g, parent, 4)
def mundform(name, p):
    """Offener Mund: oben fast gerade, unten rund, mit Zaehnen und Zunge. Einheit: 1 breit, 1 hoch, haengt an p."""
    def blatt(n, pts, y, m):
        bm = bmesh.new(); vs = [bm.verts.new((x, y, z)) for x, z in pts]; f = bm.faces.new(vs); bm.normal_update()
        if f.normal.y > 0: f.normal_flip()
        obj(name + n, bm, (0, 0, 0), m, p)
    N = 18; unten = lambda t, w=1, h=1: (-.5 * w * cos(t * pi), -.86 * h * sin(t * pi) ** .8)
    oben = [(.5 * cos(i / 8 * pi), .14 * sin(i / 8 * pi)) for i in range(1, 8)]
    blatt('mund', [unten(i / N) for i in range(N + 1)] + oben, 0, mat('mouth', '5c1420', .6))
    blatt('zunge', [(.3 * cos(i / 14 * 2 * pi), -.62 + .2 * sin(i / 14 * 2 * pi)) for i in range(14)], -.004, mat('zunge', 'e8596a', .5))
    blatt('zaehne', [(-.43, -.17), (.43, -.17)] + [(.47 * cos(i / 8 * pi), .02 + .1 * sin(i / 8 * pi)) for i in range(9)], -.008, mat('zahn', 'fbfaf5', .35))
def glied(o, u, S, H, L1, L2, pol, sx=1, dehn=1.0):
    """Zwei Knochen (o, u) von S nach H mit Knick Richtung pol. Gibt den erreichten Endpunkt zurueck. sx=-1: Knick nach vorne (Knie)."""
    S, H = Vector(S), Vector(H); d = H - S; L = max(.02, d.length); a = d / L; k = min(dehn, max(1.0, L / (L1 + L2) * 1.002)); l1, l2 = L1 * k, L2 * k
    L = max(abs(l1 - l2) + .01, min(L, (l1 + l2) * .9995)); b = Vector(pol); b -= a * b.dot(a)
    if b.length < 1e-4: b = Vector((0, 1, 0)) - a * a.y
    b.normalize(); c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); c = max(-1, min(1, c)); E = S + a * (l1 * c) + b * (l1 * math.sqrt(1 - c * c)); Z = S + a * L
    x = a.cross(b) * sx
    for ob, P, Q, sk in ((o, S, E, l1 / L1), (u, E, Z, l2 / L2)):
        z = (P - Q).normalized(); y = z.cross(x).normalized(); ob.location = P; ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); ob.scale.z = sk
    return Z
def arm_zu(f, i, ziel):
    """Hand i (0 links im Bild, 1 rechts) an einen Punkt im Oberkoerper-Raum fuehren, der Ellenbogen knickt von selbst"""
    sx = (-1, 1)[i]; hoch = ss(-.75, .15, ziel[2] - SCHULTER); return glied(f.arms[i], f.fore[i], (sx * .87, 0, SCHULTER), ziel, OARM, UARM, (sx * .95 * hoch, .15 + .6 * (1 - hoch), -.4 * hoch), 1, 1.18)
def bein_zu(f, i, huefte, fuss, kipp, h):
    """Bein i von der Huefte zum Fuss, das Knie knickt nach vorne. h = Beinlaenge (1 = normal)"""
    L = (LEG * h - KNOE) / 2; sock = min(.5, max(0, h - 1) * .7); fuss = Vector(fuss); kn = fuss + Vector((0, KNOE * sin(kipp), KNOE * cos(kipp)))
    e = glied(f.legs[i], f.shins[i], huefte, kn, L, L, (0, -1, .15), -1); fuss += e - kn; f.feet[i].location = fuss; f.feet[i].rotation_euler = (-kipp, 0, 0)
    f.legs[i].scale.z = L / BEIN
    for o in f.shins[i].children:
        n = o.name
        if 'wade' in n: o.scale.z = max(.15, (L - sock) / BEIN)
        elif 'saum' in n: o.location.z = -(L - sock) + .03
        elif 'sock' in n: o.location.z = -L + .3
    f.shins[i].scale.z = 1

# ---------------------------------------------------------------- Requisiten
def prop(kind, parent):
    r = empty('prop', (0, 0, 0), parent)
    if kind == 'broccoli':
        cone('stem', .1, .14, .5, (0, 0, .1), mat('stem', 'a8d977', .8), r, 8)
        for i in range(7): a = i * 1.05; q = .2 if i else 0; ball('flo', .19, (cos(a) * q, sin(a) * q, .45 + (0 if i else .12)), mat('flo', '2f9e44', .95), r, low=True)
    elif kind == 'ball': r.rotation_euler = (0, 0, 0); ball('ball', .34, (0, -.1, .42), mat('ballo', 'f07a26', .7), r)
    elif kind == 'phone': box('ph', (.36, .06, .62), (0, -.2, .1), BLACK, r, .04); box('sc', (.3, .02, .52), (0, -.24, .1), mat('screen', '5ab8ff', .2, 1.5), r, .02)
    elif kind == 'book': box('bk', (.6, .2, .75), (0, -.1, .2), mat('book', 'c0392b', .6), r, .03); box('pg', (.55, .21, .7), (.03, -.1, .2), WHITE, r, .01)
    elif kind == 'cake': cone('ck', .35, .35, .35, (0, 0, .3), mat('cake', 'f7c7d9', .6), r, 20); cone('ic', .36, .36, .08, (0, 0, .5), WHITE, r, 20); cone('ca', .03, .03, .2, (0, 0, .64), mat('kerze', 'ff4d6d'), r, 8)
    elif kind == 'icecream': cone('cn', .02, .18, .55, (0, 0, .1), mat('waffel', 'd9a05b', .8), r, 10, (pi, 0, 0)); ball('sc', .2, (0, 0, .45), mat('eis', 'ff9ec4', .6), r)
    elif kind == 'trophy': g = mat('gold', 'ffc928', .3); cone('tb', .2, .2, .12, (0, 0, .05), g, r, 12); cone('ts', .05, .05, .3, (0, 0, .25), g, r, 8); cone('tc', .12, .3, .4, (0, 0, .58), g, r, 16)
    elif kind == 'gift': box('gf', (.5, .5, .5), (0, -.1, .25), mat('gift', '4aa8ff', .5), r, .03); box('rb', (.52, .1, .52), (0, -.1, .25), mat('rb', 'ffd23e'), r, .01)
    elif kind == 'wand': cone('wd', .03, .03, .9, (0, 0, .35), BLACK, r, 8); ball('st', .1, (0, 0, .82), mat('stern', 'fff3a0', .3, 3), r)
    return r

def extras(f, items, shirt):
    name = f.name
    for it in items or []:
        if it == 'hood':
            box('hood', (1.0, .34, .42), (0, .36, TOR - .12), shirt, f.hip, .14); box('pocket', (.7, .08, .36), (0, -.32, .3), shirt, f.hip, .03)
            for sx in (-1, 1): box('cord', (.05, .05, .36), (sx * .14, -.33, TOR - .24), WHITE, f.hip, .02)
        elif it == 'glasses':
            gm = mat('brille', '222233', .3)
            for sx in (-1, 1): torus('gl', .15, .025, (sx * .2, -.5, .58), gm, f.head, (pi / 2, 0, 0))
            box('steg', (.1, .03, .03), (0, -.52, .6), gm, f.head, 0)
        elif it == 'sash': box('sash', (.26, .04, 1.62), (0, -.335, .62), mat('gold', 'ffc928', .3), f.hip, .01, (0, .72, 0))
        elif it == 'cape': box('cape', (1.25, .06, 1.9), (0, .4, .25), mat('cape', 'c0392b', .6), f.hip, .02, (-.12, 0, 0))
        elif it == 'apron': box('apron', (.7, .05, .95), (0, -.33, .3), mat('apron', 'f6e7c8', .7), f.hip, .02); box('apron2', (.3, .06, .2), (0, -.35, .35), mat('apron2', 'e8a87c', .7), f.hip, .02)
        elif it == 'mustache': box('mu', (.5, .06, .1), (0, -.49, .43), mat('mu', '3a2416', .6), f.head, .03)
        elif it == 'crown': crown(name, f.head, 1.0); f.top = max(f.top, 1.6)

# ---------------------------------------------------------------- Welt / Licht
def world(kind='tag'):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
    co = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(co.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    sky = dict(tag=((.50, .80, 1), (.05, .25, .85)), abend=((1, .62, .38), (.28, .2, .6)), nacht=((.08, .12, .3), (.01, .02, .08)))[kind]
    ramp.color_ramp.elements[0].color = (*sky[0], 1); ramp.color_ramp.elements[1].color = (*sky[1], 1); ramp.color_ramp.elements[1].position = .75
    bg2 = nt.nodes.new('ShaderNodeBackground'); amb = dict(tag=(.80, .88, 1), abend=(1, .8, .7), nacht=(.35, .45, .8))[kind]
    bg2.inputs[0].default_value = (*amb, 1); bg2.inputs[1].default_value = dict(tag=.75, abend=.55, nacht=.42)[kind]
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg2.outputs[0], mx.inputs[1]); nt.links.new(bg.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    su = bpy.data.lights.new('sun', 'SUN'); su.angle = .03
    su.energy, su.color = dict(tag=(3.2, (1, .94, .82)), abend=(2.6, (1, .66, .4)), nacht=(1.25, (.62, .72, 1)))[kind]
    so = bpy.data.objects.new('sun', su); COL.objects.link(so)
    d = dict(tag=(.75, .6, -1), abend=(.9, .5, -.45), nacht=(.4, .7, -1))[kind]; so.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
    return so, bg2
def light(loc, energy, size=2, colr=(1, .9, .75), tgt=None, kind='AREA'):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = colr
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); COL.objects.link(o); o.location = loc
    if tgt: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

# ---------------------------------------------------------------- Mathe
def ss(a, b, x):
    x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def vl(a, b, t): return [lerp(p, q, t) for p, q in zip(a, b)]
