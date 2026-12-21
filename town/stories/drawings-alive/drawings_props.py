# Props for "Everything You Draw Comes to Life": crayon-textured doodles, dragon, eraser, crayons, papers. Parked at y=-500.
import bpy, math
from blocky import block, mat, col, empty, srgb, outline
from sets import face_plate
R = math.radians

def wax(name, rgb, light=None):
    """waxy crayon look: streaky strokes of two tints"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, rgb, 0.75); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); ns = nt.nodes.new("ShaderNodeTexNoise"); rp = nt.nodes.new("ShaderNodeValToRGB")
    mp.inputs["Rotation"].default_value = (0, R(38), 0); mp.inputs["Scale"].default_value = (22, 3, 2.2); ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 3
    c = srgb(rgb); l = srgb(light) if light else tuple(x * 0.45 + 0.55 for x in c)
    rp.color_ramp.elements[0].position = 0.42; rp.color_ramp.elements[1].position = 0.66
    rp.color_ramp.elements[0].color = (*c, 1); rp.color_ramp.elements[1].color = (*l, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    return m

def park(name):
    return empty(name, (0, -500, -60), coll=col("Props"))
def text(name, body, size, loc, parent, colour="#1d1a22", ext=0.004):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.align_x = cu.align_y = "CENTER"; cu.size = size; cu.extrude = ext
    o = bpy.data.objects.new(name, cu); col("Props").objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = (R(90), 0, 0)
    cu.materials.append(mat(f"ink_{colour}", colour, 0.5)); return o
def ink(): return mat("inkBlack", "#1d1a22", 0.6)
def white(): return mat("trim_#ffffff", "#ffffff", 0.5)

def dragon(name="Dr"):
    """~5.6 m, faces -y. Moving empties: DrNeck, DrHead, DrJaw, DrW-1, DrW1, DrT0..4 (the tail runs along +x), DrBody"""
    c = col("Props"); r = park(name); o1, ye, dk = wax("waxOrange", "#f07a1c", "#ffb45e"), wax("waxYellow", "#ffd84a", "#fff0a8"), wax("waxRed", "#d8382c", "#f08070")
    P = lambda n, s, l, b, m, p: outline(block(f"{name}_{n}", s, l, b, m, p, c), 0.035)
    bd = empty(f"{name}Body", (0, 0, 0), r, c)
    for sx in (-1, 1):
        P(f"leg{sx}", (0.85, 1.1, 1.0), (sx * 0.78, -0.05, 0.5), 0.2, o1, bd)
        for k in range(3): P(f"toe{sx}{k}", (0.2, 0.25, 0.2), (sx * 0.78 + (k - 1) * 0.27, -0.66, 0.1), 0.06, ye, bd)
        a = P(f"arm{sx}", (0.35, 0.95, 0.35), (sx * 1.1, -1.0, 2.55), 0.1, o1, bd); a.rotation_euler = (R(18), 0, R(-sx * 8))
    P("torso", (2.3, 1.8, 2.5), (0, 0, 2.05), 0.45, o1, bd); P("belly", (1.6, 0.2, 2.0), (0, -0.88, 1.95), 0.09, ye, bd)
    for k in range(3): P(f"spine{k}", (0.22, 0.4, 0.5), (0, 0.95, 1.5 + 0.7 * k), 0.08, dk, bd)
    nk = empty(f"{name}Neck", (0, -0.25, 3.05), bd, c); P("neck", (0.95, 0.95, 1.3), (0, 0, 0.45), 0.25, o1, nk)
    hd = empty(f"{name}Head", (0, -0.1, 1.05), nk, c)
    P("skull", (1.9, 1.5, 1.15), (0, -0.3, 0.6), 0.3, o1, hd); P("snout", (1.55, 1.0, 0.55), (0, -1.35, 0.35), 0.18, o1, hd)
    for sx, s in ((-1, 0.56), (1, 0.42)):   # a small child drew it: the eyes don't match
        P(f"eye{sx}", (s, 0.2, s), (sx * 0.45, -1.05, 0.98), s * 0.4, white(), hd); block(f"{name}_pup{sx}", (0.2, 0.08, 0.24), (sx * 0.4, -1.17, 0.96), 0.06, ink(), hd, c)
        P(f"horn{sx}", (0.24, 0.24, 0.7), (sx * 0.6, 0.0, 1.4), 0.1, ye, hd).rotation_euler[1] = R(sx * (14 if sx > 0 else 28))
        block(f"{name}_nos{sx}", (0.16, 0.05, 0.12), (sx * 0.3, -1.86, 0.45), 0.03, ink(), hd, c)
    for k in range(5): block(f"{name}_tu{k}", (0.17, 0.13, 0.3), (-0.6 + 0.3 * k, -1.72, 0.0), 0.05, white(), hd, c)
    block(f"{name}_roof", (1.35, 1.3, 0.08), (0, -1.05, 0.06), 0.02, mat("mouthDark", "#7a1f30", 0.7), hd, c)
    jw = empty(f"{name}Jaw", (0, -0.5, 0.02), hd, c); P("jaw", (1.45, 1.35, 0.3), (0, -0.62, -0.17), 0.1, o1, jw)
    block(f"{name}_tongue", (0.75, 1.15, 0.1), (0, -0.55, 0.02), 0.04, mat("tonguePink", "#f07a8c", 0.6), jw, c)
    for k in range(4): block(f"{name}_tl{k}", (0.17, 0.13, 0.26), (-0.48 + 0.32 * k, -1.2, 0.08), 0.05, white(), jw, c)
    for sx in (-1, 1):
        w = empty(f"{name}W{sx}", (sx * 0.85, 0.55, 2.8), bd, c)
        for k, (h, z) in enumerate(((1.0, 0.25), (1.45, 0.5), (1.1, 0.75), (0.6, 1.0))): P(f"w{sx}{k}", (0.56, 0.14, h), (sx * (0.3 + 0.5 * k), 0, z), 0.06, dk if k % 2 else ye, w)
    p = bd
    for k in range(5):
        p = empty(f"{name}T{k}", (0.95, 0.35, 0.75) if k == 0 else (0.72, 0, 0), p, c); s = 0.85 - 0.14 * k
        P(f"tail{k}", (0.9, s, s), (0.35, 0, 0), 0.16, o1, p); P(f"tsp{k}", (0.24, 0.16, 0.3), (0.35, 0, s / 2 + 0.08), 0.06, dk, p)
    return r

def eraser(name, sc=1.0):
    """a hopping white eraser in a blue sleeve, 2.2 m, face at the top, faces -y"""
    c = col("Props"); r = park(name)
    outline(block(f"{name}_w", (1.4, 0.75, 2.05), (0, 0, 1.12), 0.16, mat("eraserWhite", "#fbfaf4", 0.7), r, c), 0.02)
    outline(block(f"{name}_s", (1.46, 0.81, 0.85), (0, 0, 0.72), 0.03, mat("sleeveBlue", "#3568c8", 0.5), r, c), 0.02)
    block(f"{name}_s2", (1.47, 0.82, 0.12), (0, 0, 1.06), 0.02, mat("apple", "#d4302c", 0.3), r, c)
    text(f"{name}_t", "ERASER", 0.32, (0, -0.415, 0.7), r, "#ffffff")
    face_plate(f"{name}_face", 0.95, (0, -0.385, 1.62), r, c)
    for sx in (-1, 1): block(f"{name}_f{sx}", (0.4, 0.55, 0.16), (sx * 0.36, -0.1, 0.08), 0.06, ink(), r, c)
    return r

def crayon(name, colour, half=0):
    """0.34 m toy crayon, tip up (+z), root at its middle. half=1: bottom half only, 2: top half only"""
    c = col("Props"); r = park(name); m = wax(f"cr_{colour}", colour) if colour != "#ffffff" else mat("crWhite", "#ffffff", 0.45, emit=0.12); s = mat(f"crS_{colour}", colour if colour != "#ffffff" else "#e9e6dc", 0.6)
    z0, z1 = {0: (-0.17, 0.1), 1: (-0.17, -0.035), 2: (-0.035, 0.1)}[half]; h = z1 - z0; mid = (z0 + z1) / 2
    outline(block(f"{name}_b", (0.08, 0.08, h), (0, 0, mid), 0.016, m, r, c), 0.006)
    sa, sb = z0 + 0.03 if half != 2 else z0 + 0.008, z1 - 0.03 if half != 1 else z1 - 0.008
    block(f"{name}_s", (0.09, 0.09, sb - sa), (0, 0, (sa + sb) / 2), 0.012, s, r, c)
    for k, z in enumerate((sa + 0.012, sb - 0.012)):
        if (half, k) not in ((1, 1), (2, 0)): block(f"{name}_r{k}", (0.093, 0.093, 0.01), (0, 0, z), 0.002, ink(), r, c)
    if half != 1:
        tip = block(f"{name}_p", (0.062, 0.062, 0.08), (0, 0, 0.138), 0.008, m, r, c)
        for v in tip.data.vertices:
            if v.co.z > 0: v.co.x *= 0.38; v.co.y *= 0.38
        outline(tip, 0.006)
    return r

def crayon_box(name):
    """open yellow box, 0.44 wide, root at its base"""
    c = col("Props"); r = park(name); m = mat("boxYellow", "#ffc928", 0.5)
    for n, s, l in (("f", (0.44, 0.02, 0.26), (0, -0.09, 0.13)), ("b", (0.44, 0.02, 0.38), (0, 0.09, 0.19)), ("l", (0.02, 0.18, 0.3), (-0.21, 0, 0.15)), ("r", (0.02, 0.18, 0.3), (0.21, 0, 0.15)), ("d", (0.42, 0.18, 0.02), (0, 0, 0.01))):
        outline(block(f"{name}_{n}", s, l, 0.006, m, r, c), 0.006)
    block(f"{name}_band", (0.445, 0.022, 0.1), (0, -0.093, 0.12), 0.004, mat("bandGreen", "#2f8a4a", 0.5), r, c); text(f"{name}_t", "CRAYONS", 0.082, (0, -0.107, 0.12), r, "#ffffff", 0.002)
    return r

DRAW = {   # flat doodles on paper: (sx, sz, x, z, colour, rot)
    "Duck": [(0.42, 0.24, 0.02, -0.08, "#ffd23a", 0), (0.2, 0.2, -0.16, 0.12, "#ffd23a", 0), (0.12, 0.06, -0.31, 0.1, "#f0801e", 0), (0.035, 0.05, -0.18, 0.15, "#1d1a22", 0), (0.04, 0.1, -0.05, -0.23, "#f0801e", 0), (0.04, 0.1, 0.1, -0.23, "#f0801e", 0)],
    "Flower": [(0.05, 0.3, 0, -0.18, "#3f9a3c", 0), (0.15, 0.15, 0, 0.2, "#f06a9a", 0), (0.15, 0.15, 0.14, 0.08, "#f06a9a", 0), (0.15, 0.15, -0.14, 0.08, "#f06a9a", 0), (0.15, 0.15, 0, -0.03, "#f06a9a", 0), (0.13, 0.13, 0, 0.08, "#ffd23a", 0)],
    "Dog": [(0.4, 0.2, 0.02, 0.0, "#3f9fd5", 0), (0.2, 0.2, -0.22, 0.12, "#3f9fd5", 0), (0.03, 0.05, -0.25, 0.15, "#1d1a22", 0)] + [(0.045, 0.16, -0.14 + 0.085 * k, -0.17, "#3f9fd5", 0) for k in range(5)] + [(0.05, 0.18, 0.25, 0.13, "#3f9fd5", 0.5)],
    "Cloud": [(0.55, 0.18, 0, 0.0, "#8a4ac8", 0), (0.24, 0.22, -0.1, 0.12, "#8a4ac8", 0), (0.2, 0.18, 0.13, 0.1, "#8a4ac8", 0)] + [(0.025, 0.1, -0.2 + 0.1 * k, -0.18 - 0.03 * (k % 2), "#8a4ac8", 0.15) for k in range(5)],
    "Cat": [(0.36, 0.3, 0, 0.02, "#f06a9a", 0), (0.1, 0.12, -0.13, 0.2, "#f06a9a", 0.5), (0.1, 0.12, 0.13, 0.2, "#f06a9a", -0.5), (0.05, 0.06, -0.09, 0.08, "#1d1a22", 0), (0.05, 0.06, 0.09, 0.08, "#1d1a22", 0), (0.28, 0.1, 0, -0.06, "#1d1a22", 0)] + [(0.035, 0.045, -0.105 + 0.042 * k, -0.035 - 0.05 * (k % 2), "#ffffff", 0) for k in range(6)],
    "Dragon": [(0.26, 0.28, 0.02, -0.06, "#f07a1c", 0), (0.12, 0.18, 0.0, 0.12, "#f07a1c", 0), (0.3, 0.14, -0.07, 0.23, "#f07a1c", 0), (0.05, 0.05, -0.08, 0.25, "#1d1a22", 0), (0.2, 0.03, -0.12, 0.17, "#d8382c", 0), (0.2, 0.18, 0.2, 0.1, "#d8382c", 0.6), (0.2, 0.18, -0.19, 0.04, "#d8382c", -0.6), (0.3, 0.08, 0.28, -0.17, "#f07a1c", -0.3), (0.08, 0.1, -0.05, -0.24, "#f07a1c", 0), (0.08, 0.1, 0.09, -0.24, "#f07a1c", 0)],
    "Scrib": [(0.4, 0.025, 0.02 * (k % 3), -0.15 + 0.05 * k, ("#d8382c", "#3f9fd5", "#3f9a3c")[k % 3], (0.5, -0.4, 0.2, -0.7)[k % 4]) for k in range(8)],
    "Blank": []}
def paper(name, kind):
    """a 0.86 x 0.66 sheet facing -y, root at its centre; doodle pieces are {name}_d{k}"""
    c = col("Props"); r = park(name)
    block(f"{name}_sheet", (0.86, 0.012, 0.66), (0, 0, 0), 0.004, mat("paperWhite", "#fdfcf6", 0.8), r, c)
    for k, (sx, sz, x, z, cc, ro) in enumerate(DRAW[kind]):
        d = block(f"{name}_d{k}", (sx, 0.01, sz), (x, -0.009 - 0.0025 * k, z), min(sx, sz) * 0.3 if min(sx, sz) > 0.06 else 0.004, wax(f"dw_{cc}", cc) if cc not in ("#1d1a22", "#ffffff") else mat(f"dwp_{cc}", cc, 0.7), r, c); d.rotation_euler[1] = ro; d.visible_shadow = False
    return r

def easel(name):
    c = col("Props"); r = park(name); w = mat("wood", "#8a5a34", 0.6)
    for sx in (-1, 1): block(f"{name}_l{sx}", (0.07, 0.07, 1.65), (sx * 0.36, 0.06, 0.8), 0.015, w, r, c).rotation_euler[1] = -sx * 0.08
    block(f"{name}_b", (1.0, 0.14, 0.06), (0, 0.0, 0.74), 0.015, w, r, c); block(f"{name}_k", (0.07, 0.07, 1.6), (0, 0.5, 0.75), 0.015, w, r, c).rotation_euler[0] = 0.3
    return r

def flower(name):
    """a waist-high doodle flower with a face"""
    c = col("Props"); r = park(name); pk, gr = wax("dw_#f06a9a", "#f06a9a"), wax("dw_#3f9a3c", "#3f9a3c")
    P = lambda n, s, l, b, m: outline(block(f"{name}_{n}", s, l, b, m, r, c), 0.01)
    P("stem", (0.1, 0.1, 0.65), (0, 0, 0.33), 0.03, gr)
    for sx in (-1, 1): P(f"lf{sx}", (0.28, 0.08, 0.12), (sx * 0.17, 0, 0.32), 0.03, gr).rotation_euler[1] = -sx * 0.5
    for k in range(6): a = k * math.pi / 3; P(f"p{k}", (0.24, 0.12, 0.24), (0.24 * math.cos(a), 0.02, 0.86 + 0.24 * math.sin(a)), 0.05, pk)
    P("c", (0.34, 0.16, 0.34), (0, -0.02, 0.86), 0.07, wax("dw_#ffd23a", "#ffd23a")); face_plate(f"{name}_face", 0.32, (0, -0.108, 0.86), r, c); return r

def scribbles(name):
    """the five-legged doodle dog, faces -y, 0.6 m"""
    c = col("Props"); r = park(name); m, d = wax("dw_#3f9fd5", "#3f9fd5"), wax("scribDark", "#2a62a8")
    P = lambda n, s, l, b, mm, p=r: outline(block(f"{name}_{n}", s, l, b, mm, p, c), 0.01)
    P("body", (0.34, 0.72, 0.3), (0, 0.08, 0.42), 0.1, m)
    for k, (x, y) in enumerate(((-0.13, -0.2), (0.13, -0.2), (-0.13, 0.36), (0.13, 0.36), (0.0, 0.08))): P(f"l{k}", (0.1, 0.1, 0.3), (x, y, 0.15), 0.03, d if k == 4 else m)
    h = empty(f"{name}Head", (0, -0.3, 0.62), r, c); P("head", (0.38, 0.32, 0.34), (0, -0.05, 0.06), 0.1, m, h); P("sn", (0.2, 0.16, 0.14), (0, -0.25, -0.01), 0.05, m, h); block(f"{name}_no", (0.09, 0.04, 0.07), (0, -0.34, 0.04), 0.02, ink(), h, c)
    for sx, s in ((-1, 0.12), (1, 0.09)):
        block(f"{name}_e{sx}", (s, 0.03, s), (sx * 0.1, -0.215, 0.13), 0.03, white(), h, c); block(f"{name}_pu{sx}", (0.045, 0.02, 0.055), (sx * 0.095, -0.236, 0.13), 0.015, ink(), h, c)
        P(f"ear{sx}", (0.08, 0.14, 0.26), (sx * 0.22, -0.02, 0.03 + 0.05 * sx), 0.03, d, h)
    t = empty(f"{name}Tail", (0, 0.42, 0.52), r, c); P("tail", (0.08, 0.08, 0.32), (0, 0, 0.14), 0.03, d, t); return r

def toothy_cat(name):
    """a doodle cat with exactly twelve teeth, sitting, faces -y, 0.55 m"""
    c = col("Props"); r = park(name); m = wax("dw_#f06a9a", "#f06a9a"); d = wax("catDark", "#b83a78")
    P = lambda n, s, l, b, mm: outline(block(f"{name}_{n}", s, l, b, mm, r, c), 0.008)
    P("body", (0.3, 0.32, 0.28), (0, 0.08, 0.14), 0.08, m); P("head", (0.42, 0.3, 0.34), (0, -0.05, 0.42), 0.09, m)
    for sx in (-1, 1):
        P(f"ear{sx}", (0.11, 0.07, 0.15), (sx * 0.14, -0.03, 0.62), 0.03, d); P(f"paw{sx}", (0.1, 0.14, 0.08), (sx * 0.09, -0.12, 0.04), 0.03, m)
        block(f"{name}_e{sx}", (0.09, 0.02, 0.1), (sx * 0.1, -0.205, 0.51), 0.03, white(), r, c); block(f"{name}_pu{sx}", (0.03, 0.02, 0.07), (sx * 0.09, -0.218, 0.51), 0.01, ink(), r, c)
    block(f"{name}_m", (0.34, 0.02, 0.15), (0, -0.2, 0.36), 0.03, mat("mouthDark", "#7a1f30", 0.7), r, c)
    for k in range(6):
        for u in (0, 1): block(f"{name}_t{k}{u}", (0.044, 0.025, 0.052), (-0.13 + 0.052 * k, -0.213, 0.405 if u else 0.315), 0.008, white(), r, c)
    P("tail", (0.07, 0.07, 0.4), (0.2, 0.25, 0.3), 0.03, d).rotation_euler[1] = 0.4; return r

def toaster(name):
    c = col("Props"); r = park(name); m = mat("toasterMint", "#6fd0c8", 0.25, spec=0.8)
    outline(block(f"{name}_b", (0.42, 0.24, 0.27), (0, 0, 0.155), 0.05, m, r, c), 0.008); block(f"{name}_k", (0.4, 0.22, 0.03), (0, 0, 0.015), 0.01, ink(), r, c); block(f"{name}_lv", (0.04, 0.06, 0.03), (0.23, 0, 0.2), 0.01, ink(), r, c)
    for sy in (-1, 1):
        block(f"{name}_sl{sy}", (0.3, 0.04, 0.01), (0, sy * 0.05, 0.291), 0.0, ink(), r, c)
        q = empty(f"{name}To{sy}", (0, sy * 0.05, 0.3), r, c); block(f"{name}_to{sy}", (0.22, 0.03, 0.2), (0, 0, 0.02), 0.03, mat("toast", "#c98a4a", 0.8), q, c)
    return r

def mustache(name):
    """a runaway doodled mustache with tiny feet; 0.7 m wide"""
    c = col("Props"); r = park(name); m = wax("dwBlack", "#2a2430", "#6a6078")
    for sx in (-1, 1):
        for k, (w, h, x, z) in enumerate(((0.22, 0.2, 0.09, 0.2), (0.18, 0.14, 0.25, 0.18), (0.1, 0.16, 0.35, 0.26))): block(f"{name}_{sx}{k}", (w, 0.09, h), (sx * x, 0, z), 0.045, m, r, c)
        block(f"{name}_ft{sx}", (0.07, 0.12, 0.12), (sx * 0.12, -0.02, 0.05), 0.02, m, r, c)
    return r

def mailbox(name, x, y):
    c = col("Props"); r = empty(name, (x, y, 0), coll=c); b = mat("mailBlue", "#3f6fb5", 0.4)
    block(f"{name}_p", (0.12, 0.12, 1.1), (0, 0, 0.55), 0.02, mat("wood", "#8a5a34", 0.6), r, c); outline(block(f"{name}_b", (0.42, 0.75, 0.42), (0, 0, 1.28), 0.12, b, r, c), 0.014)
    block(f"{name}_f", (0.04, 0.06, 0.3), (0.24, 0.1, 1.45), 0.01, mat("apple", "#d4302c", 0.3), r, c); block(f"{name}_d", (0.34, 0.02, 0.3), (0, -0.385, 1.27), 0.04, white(), r, c); return r

def fence(name, x, y, n=5):
    """n pickets, each its own empty {name}k so the dragon can eat them"""
    c = col("Props"); r = empty(name, (x, y, 0), coll=c); w = mat("fence", "#f4f1ea", 0.5)
    for k in range(n):
        q = empty(f"{name}{k}", (k * 0.42, 0, 0), r, c); outline(block(f"{name}_p{k}", (0.24, 0.07, 1.15), (0, 0, 0.58), 0.05, w, q, c), 0.012)
        for z in (0.35, 0.85): block(f"{name}_r{k}{z}", (0.42, 0.05, 0.1), (0, 0.05, z), 0.01, w, q, c)
    return r
