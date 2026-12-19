# Room and prop kit for "In This Town" shorts. Every set is built at its own x offset so one Blender scene holds the
# whole story; the camera just moves between them. Units: metres, +z up, rooms open toward -y (where the camera is).
import bpy, math
from mathutils import Vector
from blocky import block, mat, col, empty, srgb

def room(name, x0, w=8, d=6, h=3.2, wall="#f2e6c9", floor="#c49a6c", trim="#ffffff", floor_rough=0.6):
    """three walls + floor + ceiling strip; the room's floor centre is (x0, 0, 0), back wall at y = +d/2"""
    c = col("Set")
    block(f"{name}_floor", (w, d, 0.1), (x0, 0, -0.05), 0, mat(f"floor_{floor}", floor, floor_rough), coll=c)
    block(f"{name}_back", (w, 0.2, h), (x0, d / 2, h / 2), 0, mat(f"wall_{wall}", wall, 0.8), coll=c)
    for sx in (-1, 1):
        block(f"{name}_side{sx}", (0.2, d, h), (x0 + sx * w / 2, 0, h / 2), 0, mat(f"wall_{wall}", wall, 0.8), coll=c)
    block(f"{name}_base", (w, 0.06, 0.18), (x0, d / 2 - 0.12, 0.09), 0.01, mat(f"trim_{trim}", trim, 0.5), coll=c)
    # ceiling (rooms are tall in the vertical frame, so the sky must never show above the walls), a bit wider than the room
    block(f"{name}_ceiling", (w + 2, d + 6, 0.12), (x0, -3, h + 0.06), 0, mat(f"ceil_{wall}", "#f7f3ea", 0.9), coll=c)
    block(f"{name}_ceilTrim", (w, 0.1, 0.16), (x0, d / 2 - 0.08, h - 0.08), 0.01, mat(f"trim_{trim}", trim, 0.5), coll=c)
    lamp = bpy.data.lights.new(f"{name}_lamp", "AREA")
    lamp.energy = 600; lamp.size = 4; lamp.color = srgb("#fff2dc")
    lo = bpy.data.objects.new(f"{name}_lamp", lamp); c.objects.link(lo)
    lo.location = (x0, -0.5, h - 0.1)
    return c

def window(name, x, y, z, w=1.4, h=1.2):
    c = col("Set")
    block(f"{name}_glass", (w, 0.05, h), (x, y - 0.11, z), 0.02, mat("glassSky", "#9fd2f5", 0.1, emit=0.6), coll=c)
    block(f"{name}_frame", (w + 0.16, 0.04, h + 0.16), (x, y - 0.1, z), 0.02, mat("trim_#ffffff", "#ffffff", 0.5), coll=c)

# ---------------- bathroom ----------------
def bathroom(x0):
    c = room("bath", x0, 6, 5, 3, wall="#8fc4dc", floor="#c9d3da")
    bpy.data.objects["bath_lamp"].data.energy = 220  # small white room: the default lamp blew it out
    block("bath_sink", (1.2, 0.6, 0.2), (x0, 2.15, 0.9), 0.06, mat("porcelain", "#f7f7f5", 0.2), coll=c)
    block("bath_sinkLeg", (0.3, 0.3, 0.85), (x0, 2.2, 0.42), 0.04, mat("porcelain", "#f7f7f5", 0.2), coll=c)
    block("bath_mirror", (1.1, 0.05, 0.9), (x0, 2.38, 1.75), 0.03, mat("mirror", "#d9eef8", 0.05), coll=c)
    block("bath_tiles", (6, 0.04, 1.0), (x0, 2.39, 0.5), 0, mat("tile", "#f4f8fa", 0.3), coll=c)
    block("bath_cup", (0.12, 0.12, 0.16), (x0 + 0.4, 2.2, 1.08), 0.03, mat("cupYellow", "#f2cf4a", 0.4), coll=c)
    return c

def toothbrush(name, parent=None):
    c = col("Props")
    root = empty(name, coll=c)
    if parent: root.parent = parent
    block(f"{name}_handle", (0.03, 0.03, 0.22), (0, 0, 0.11), 0.01, mat("brushBlue", "#3f9fd5", 0.4), root, c)
    block(f"{name}_head", (0.035, 0.05, 0.05), (0, -0.02, 0.23), 0.01, mat("bristle", "#ffffff", 0.6), root, c)
    return root

# ---------------- classroom ----------------
def classroom(x0):
    c = room("class", x0, 9, 7, 3.3, wall="#f4e7c8", floor="#b98a5a")
    block("class_board", (4.2, 0.08, 1.6), (x0, 3.35, 1.75), 0.03, mat("chalk", "#2f5a3f", 0.85), coll=c)
    block("class_boardFrame", (4.4, 0.06, 1.8), (x0, 3.37, 1.75), 0.03, mat("wood", "#8a5a34", 0.6), coll=c)
    block("class_desk", (1.8, 0.8, 0.08), (x0 - 2.4, 2.0, 0.82), 0.02, mat("wood", "#8a5a34", 0.6), coll=c)
    block("class_deskBox", (1.7, 0.7, 0.78), (x0 - 2.4, 2.05, 0.4), 0.03, mat("woodDark", "#6a4226", 0.6), coll=c)
    block("class_apple", (0.14, 0.14, 0.14), (x0 - 2.0, 1.9, 0.93), 0.06, mat("apple", "#d4302c", 0.3), coll=c)
    for r in range(2):
        for k in range(3):
            x, y = x0 - 1.0 + k * 1.6, 0.4 - r * 1.5
            block(f"class_sdesk{r}{k}", (0.9, 0.6, 0.06), (x, y, 0.7), 0.02, mat("deskTop", "#d9a36a", 0.5), coll=c)
            block(f"class_sleg{r}{k}", (0.8, 0.5, 0.66), (x, y + 0.05, 0.34), 0.02, mat("deskMetal", "#4a5a7a", 0.4), coll=c)
    window("class_win", x0 + 3.2, 3.5, 1.9)
    return c

# ---------------- schoolyard (outdoors) ----------------
def schoolyard(x0):
    c = col("Set")
    block("yard_ground", (40, 30, 0.1), (x0, 6, -0.05), 0, mat("yardTop", "#c9b48a", 0.95), coll=c)
    block("yard_wall", (24, 0.6, 6), (x0, 8, 3), 0.05, mat("brick", "#c0553f", 0.85), coll=c)
    for k in range(5):
        window(f"yard_w{k}", x0 - 8 + k * 4, 7.7, 3.6, 1.8, 1.6)
    block("yard_door", (2.2, 0.2, 2.6), (x0, 7.7, 1.3), 0.03, mat("doorBlue", "#3f6fb5", 0.5), coll=c)
    for k in range(-6, 7):
        block(f"yard_post{k}", (0.12, 0.12, 1.2), (x0 + k * 2, -3, 0.6), 0.02, mat("fence", "#f4f1ea", 0.5), coll=c)
    block("yard_rail", (26, 0.1, 0.1), (x0, -3, 1.0), 0.02, mat("fence", "#f4f1ea", 0.5), coll=c)
    block("yard_hoop", (0.15, 0.15, 3.2), (x0 + 6, 5, 1.6), 0.03, mat("pole", "#5a5f6a", 0.4), coll=c)
    block("yard_board", (1.2, 0.08, 0.8), (x0 + 6, 4.85, 3.2), 0.03, mat("trim_#ffffff", "#ffffff", 0.5), coll=c)
    return c

# ---------------- bedroom (with giant-scale props for tiny Leo) ----------------
def bedroom(x0):
    c = room("bed", x0, 8, 7, 3.0, wall="#c9d9f4", floor="#9a7556")
    block("bed_frame", (2.2, 3.2, 0.45), (x0 - 1.8, 1.6, 0.25), 0.06, mat("woodDark", "#6a4226", 0.6), coll=c)
    block("bed_mattress", (2.1, 3.0, 0.3), (x0 - 1.8, 1.6, 0.6), 0.12, mat("sheet", "#f4f1ea", 0.8), coll=c)
    block("bed_blanket", (2.14, 2.0, 0.08), (x0 - 1.8, 1.1, 0.76), 0.06, mat("blanket", "#e2453c", 0.85), coll=c)
    block("bed_pillow", (1.2, 0.5, 0.2), (x0 - 1.8, 2.75, 0.82), 0.09, mat("sheet", "#f4f1ea", 0.8), coll=c)
    block("bed_rug", (3, 2, 0.02), (x0 + 1.2, -0.2, 0.01), 0.01, mat("rug", "#5d9a5a", 0.9), coll=c)
    window("bed_win", x0 + 1.8, 3.5, 1.7)
    # a soda can and a pair of sneakers on the floor (normal size: tiny Leo stands next to them)
    can = bpy.data.objects.new("bed_can", bpy.data.meshes.new("canM"))
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.033, radius2=0.033, depth=0.122)
    bm.to_mesh(can.data); bm.free()
    for p in can.data.polygons: p.use_smooth = True
    c.objects.link(can)
    can.location = (x0 + 0.8, -0.6, 0.061)
    can.data.materials.append(mat("canRed", "#d4302c", 0.25, spec=0.8))
    for k, dx in enumerate((-0.12, 0.12)):
        block(f"bed_shoe{k}", (0.11, 0.28, 0.09), (x0 + 1.6 + dx, -0.4, 0.05), 0.03, mat("shoeWhite", "#f4f4f4", 0.5), coll=c)
        block(f"bed_shoeSole{k}", (0.115, 0.29, 0.03), (x0 + 1.6 + dx, -0.4, 0.015), 0.01, mat("shoeSole", "#3f6fb5", 0.5), coll=c)
    return c

def cat(name, x, y, rot=0.0, s=1.0):
    """a blocky orange tabby cat, about 0.3 m tall at the back"""
    c = col("Props")
    root = empty(name, (x, y, 0), coll=c)
    root.rotation_euler[2] = rot
    root.scale = (s, s, s)
    fur, dark = mat("catFur", "#e8933a", 0.85), mat("catStripe", "#b8641f", 0.85)
    block(f"{name}_body", (0.22, 0.42, 0.2), (0, 0.05, 0.22), 0.07, fur, root, c)
    block(f"{name}_head", (0.22, 0.18, 0.18), (0, -0.22, 0.33), 0.07, fur, root, c)
    for sx in (-1, 1):
        block(f"{name}_ear{sx}", (0.06, 0.04, 0.08), (sx * 0.07, -0.2, 0.45), 0.02, dark, root, c)
        block(f"{name}_eye{sx}", (0.035, 0.01, 0.045), (sx * 0.05, -0.312, 0.35), 0.01, mat("catEye", "#2a2a1a", 0.2), root, c)
    for k, (dx, dy) in enumerate(((-0.07, -0.12), (0.07, -0.12), (-0.07, 0.2), (0.07, 0.2))):
        block(f"{name}_leg{k}", (0.06, 0.06, 0.14), (dx, dy, 0.07), 0.02, fur, root, c)
    block(f"{name}_tail", (0.05, 0.05, 0.3), (0, 0.28, 0.36), 0.02, dark, root, c).rotation_euler[0] = -0.5
    for k in range(3):
        block(f"{name}_stripe{k}", (0.225, 0.04, 0.05), (0, -0.05 + k * 0.1, 0.3), 0.01, dark, root, c)
    return root

# ---------------- auditorium ----------------
def auditorium(x0):
    c = room("aud", x0, 16, 14, 6, wall="#6a3a5a", floor="#7a4a2a")
    block("aud_stage", (10, 4, 1.0), (x0, 4.8, 0.5), 0.04, mat("stageWood", "#a8723f", 0.5), coll=c)
    block("aud_stageFront", (10, 0.1, 1.0), (x0, 2.8, 0.5), 0.02, mat("woodDark", "#6a4226", 0.6), coll=c)
    for sx in (-1, 1):
        block(f"aud_curtain{sx}", (2.2, 0.3, 5.0), (x0 + sx * 4.2, 6.2, 3.5), 0.1, mat("curtain", "#b2243a", 0.9), coll=c)
    block("aud_valance", (10, 0.3, 0.8), (x0, 6.2, 5.6), 0.1, mat("curtain", "#b2243a", 0.9), coll=c)
    block("aud_backdrop", (10, 0.1, 5), (x0, 6.8, 3.5), 0, mat("backdrop", "#2a2340", 0.9), coll=c)
    for k in range(9):  # paper stars on the backdrop (no text)
        block(f"aud_star{k}", (0.35, 0.05, 0.35), (x0 - 4 + k * 1.0, 6.7, 3.0 + (k % 3) * 0.7), 0.05, mat("star", "#ffd84a", 0.3, emit=0.4), coll=c).rotation_euler[1] = 0.785
    # the microphone stand, centre stage
    block("aud_micBase", (0.4, 0.4, 0.04), (x0, 4.2, 1.02), 0.02, mat("metalDark", "#2a2a2e", 0.3), coll=c)
    block("aud_micPole", (0.04, 0.04, 1.45), (x0, 4.2, 1.75), 0.01, mat("metalDark", "#2a2a2e", 0.3), coll=c)
    block("aud_mic", (0.09, 0.09, 0.2), (x0, 4.2, 2.55), 0.04, mat("metalGrey", "#8d949c", 0.25), coll=c)
    # seats: rows facing the stage
    for r in range(6):
        for k in range(10):
            x, y = x0 - 6.3 + k * 1.4, -1.0 - r * 1.3
            block(f"aud_seat{r}_{k}", (1.0, 0.8, 0.45), (x, y, 0.3), 0.06, mat("seat", "#5a2a3a", 0.8), coll=c)
            block(f"aud_seatBack{r}_{k}", (1.0, 0.15, 0.7), (x, y - 0.38, 0.7), 0.05, mat("seat", "#5a2a3a", 0.8), coll=c)
    # the spotlight: a soft cone of light onto the stage (off until the show starts)
    sp = bpy.data.lights.new("aud_spot", "SPOT")
    sp.energy = 0; sp.spot_size = math.radians(22); sp.spot_blend = 0.4; sp.color = srgb("#fff4d6")
    so = bpy.data.objects.new("aud_spot", sp); c.objects.link(so)
    so.location = (x0, -6, 5.6)
    tgt = empty("aud_spotTarget", (x0, 4.2, 1.0), coll=c)
    # a visible soft beam: an open cone with a faint additive glow from the light down to the stage
    import bmesh
    me = bpy.data.meshes.new("aud_beamM"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=1.35, radius2=0.08, depth=1.0)
    bm.to_mesh(me); bm.free()
    beam = bpy.data.objects.new("aud_beam", me); c.objects.link(beam)
    a_, b_ = Vector((x0, -6, 5.6)), Vector((x0, 4.2, 1.0))
    beam.location = (a_ + b_) / 2
    beam.scale = (1, 1, (b_ - a_).length)
    beam.rotation_euler = (a_ - b_).to_track_quat("Z", "Y").to_euler()
    bm_ = bpy.data.materials.new("beamGlow"); bm_.use_nodes = True
    nt = bm_.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeAddShader")
    e.inputs["Color"].default_value = (1.0, 0.92, 0.7, 1); e.inputs["Strength"].default_value = 0.35
    nt.links.new(e.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], o.inputs["Surface"])
    if hasattr(bm_, "surface_render_method"): bm_.surface_render_method = "BLENDED"
    bm_.use_backface_culling = False
    beam.data.materials.append(bm_)
    beam.visible_shadow = False
    con = so.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    return c

# ---------------- kitchen (complain-cloud) ----------------
def kitchen(x0):
    c = room("kit", x0, 7, 6, 3.0, wall="#f6e3b4", floor="#d8c6a8")
    bpy.data.objects["kit_lamp"].data.energy = 380
    block("kit_counter", (5.0, 0.7, 0.9), (x0 + 0.6, 2.6, 0.45), 0.04, mat("counter", "#5d9a8a", 0.5), coll=c)
    block("kit_counterTop", (5.1, 0.75, 0.06), (x0 + 0.6, 2.6, 0.93), 0.02, mat("trim_#ffffff", "#ffffff", 0.5), coll=c)
    block("kit_fridge", (1.0, 0.8, 2.1), (x0 - 2.6, 2.5, 1.05), 0.06, mat("fridge", "#eef1f4", 0.3), coll=c)
    block("kit_fridgeH", (0.05, 0.06, 0.5), (x0 - 2.25, 2.08, 1.3), 0.02, mat("metalGrey", "#8d949c", 0.25), coll=c)
    block("kit_cupboard", (3.4, 0.4, 0.8), (x0 + 1.2, 2.75, 2.2), 0.04, mat("counter", "#5d9a8a", 0.5), coll=c)
    window("kit_win", x0 + 0.4, 3.0, 1.55, 1.3, 0.9)
    block("kit_table", (1.8, 1.1, 0.07), (x0, 0.6, 0.74), 0.03, mat("wood", "#8a5a34", 0.6), coll=c)
    for sx in (-1, 1):
        for sy in (-1, 1):
            block(f"kit_tleg{sx}{sy}", (0.07, 0.07, 0.72), (x0 + sx * 0.8, 0.6 + sy * 0.45, 0.36), 0.01, mat("wood", "#8a5a34", 0.6), coll=c)
    block("kit_cloth", (1.0, 0.7, 0.01), (x0 + 0.3, 0.8, 0.78), 0.0, mat("check", "#e2453c", 0.8), coll=c)
    block("kit_plate", (0.34, 0.34, 0.025), (x0 + 0.3, 0.85, 0.8), 0.012, mat("porcelain", "#f7f7f5", 0.2), coll=c)
    for k in range(3):
        block(f"kit_pancake{k}", (0.24, 0.24, 0.03), (x0 + 0.3, 0.85, 0.83 + k * 0.032), 0.012, mat("pancake", "#d9a35a", 0.6), coll=c)
    block("kit_butter", (0.06, 0.06, 0.03), (x0 + 0.3, 0.85, 0.94), 0.01, mat("butter", "#f7e38a", 0.4), coll=c)
    block("kit_juice", (0.08, 0.08, 0.16), (x0 - 0.2, 0.8, 0.86), 0.02, mat("juice", "#f39a2c", 0.2), coll=c)
    return c

def fork_pancake(name):
    """a fork with a floppy pancake drooping off it; local +z is the fork's length"""
    c = col("Props")
    root = empty(name, coll=c)
    block(f"{name}_handle", (0.02, 0.008, 0.18), (0, 0, 0.09), 0.004, mat("metalGrey", "#8d949c", 0.25), root, c)
    block(f"{name}_tines", (0.035, 0.008, 0.06), (0, 0, 0.2), 0.004, mat("metalGrey", "#8d949c", 0.25), root, c)
    pm = mat("pancake", "#d9a35a", 0.6)
    block(f"{name}_pcTop", (0.16, 0.12, 0.025), (0, 0, 0.24), 0.01, pm, root, c)
    for sx in (-1, 1):
        f = block(f"{name}_pcFlap{sx}", (0.1, 0.12, 0.025), (sx * 0.1, 0, 0.2), 0.01, pm, root, c)
        f.rotation_euler[1] = sx * math.radians(70)
    return root

# ---------------- park (complain-cloud picnic) ----------------
def park(x0):
    c = col("Set")
    block("park_grass", (80, 60, 0.2), (x0, 10, -0.1), 0, mat("grass", "#6cbf4f", 0.9), coll=c)
    block("park_path", (2.2, 40, 0.03), (x0 + 6, 10, 0.01), 0.01, mat("walk", "#c9c4ba", 0.8), coll=c)
    from blocky import house, tree
    for i, x in enumerate(range(-24, 25, 8)):
        house(c, x0 + x, 26, 6, 5, 4.4 + (i % 3) * 0.7, ["#f2d27a", "#9fc6e8", "#f4a3a3", "#c7e3a6", "#f4f1ea", "#e8b98a", "#b9a6e0"][i % 7], ["#a8453a", "#4a5a7a"][i % 2], face=-1)
    for (x, y, s) in ((-9, 12, 1.2), (-5, 16, 1.0), (4, 15, 1.1), (10, 11, 1.3), (-12, 4, 1.0), (13, 3, 1.1), (0, 19, 1.0)):
        tree(c, x0 + x, y, s)
    cols = ["#e2453c", "#3f9fd5", "#f2cf4a", "#9a6ad5", "#5dbf8a"]
    for k, (x, y) in enumerate(((-4.0, 3.0), (-1.2, 5.2), (2.4, 3.4), (5.0, 6.2), (-5.5, 7.4))):
        block(f"park_blanket{k}", (2.0, 1.6, 0.02), (x0 + x, y, 0.02), 0.01, mat(f"blanket{k}", cols[k], 0.85), coll=c)
        for j in range(3):  # stripes
            block(f"park_bstripe{k}{j}", (2.0, 0.16, 0.025), (x0 + x, y - 0.5 + j * 0.5, 0.025), 0.0, mat("trim_#ffffff", "#ffffff", 0.5), coll=c)
        block(f"park_basket{k}", (0.4, 0.3, 0.26), (x0 + x + 0.6, y + 0.4, 0.15), 0.04, mat("wicker", "#b07a3a", 0.8), coll=c)
    # the cake on the middle blanket
    cr = empty("Cake", (x0 - 1.2, 5.0, 0.03), coll=c)
    block("cake_base", (0.5, 0.5, 0.2), (0, 0, 0.1), 0.05, mat("sponge", "#f4d9a6", 0.6), cr, c)
    block("cake_icing", (0.52, 0.52, 0.06), (0, 0, 0.22), 0.04, mat("icing", "#f4a3c4", 0.4), cr, c)
    block("cake_top", (0.32, 0.32, 0.14), (0, 0, 0.31), 0.04, mat("sponge", "#f4d9a6", 0.6), cr, c)
    block("cake_icing2", (0.34, 0.34, 0.05), (0, 0, 0.39), 0.03, mat("icing", "#f4a3c4", 0.4), cr, c)
    block("cake_cherry", (0.07, 0.07, 0.07), (0, 0, 0.45), 0.03, mat("apple", "#d4302c", 0.3), cr, c)
    block("cake_mush", (0.7, 0.7, 0.12), (0, 0, 0.06), 0.06, mat("icingWet", "#e9b6c6", 0.15), cr, c).hide_render = True
    # kites
    for k, (x, z, colr) in enumerate(((-3.5, 7.5, "#e2453c"), (1.5, 9.0, "#f2cf4a"), (5.5, 7.0, "#3f9fd5"))):
        kr = empty(f"Kite{k}", (x0 + x, 9.0, z), coll=c)
        d = block(f"kite{k}_body", (0.9, 0.05, 0.9), (0, 0, 0), 0.02, mat(f"kite{k}", colr, 0.5), kr, c); d.rotation_euler[1] = math.radians(45)
        block(f"kite{k}_cross", (0.05, 0.06, 1.25), (0, -0.02, 0), 0.01, mat("trim_#ffffff", "#ffffff", 0.5), kr, c)
        for j in range(4):
            b = block(f"kite{k}_bow{j}", (0.12, 0.03, 0.08), (0.05 * (j % 2), 0, -0.75 - j * 0.28), 0.01, mat("trim_#ffffff", "#ffffff", 0.5), kr, c)
    return c

def raincloud(name="Cloud", drops=140):
    """Rosie's cloud: rounded puffs under a root empty (scale it), one shared material (recolour per frame),
    plus loose rain-drop streaks the story moves every frame"""
    c = col("Props")
    root = empty(name, coll=c)
    m = mat("cloudMat", "#f4f6fa", 0.9)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 0, 0.55), (0.38, 0.05, -0.06, 0.42), (-0.4, 0.02, -0.05, 0.44), (0.15, 0.1, 0.18, 0.4),
                                         (-0.18, -0.05, 0.14, 0.38), (0.62, 0, -0.12, 0.3), (-0.64, 0, -0.1, 0.3))):
        block(f"{name}_puff{k}", (r * 1.3, r * 1.1, r), (dx, dy, dz), r * 0.45, m, root, c, segs=4).visible_shadow = False
    dm = mat("rainDrop", "#9fd2f5", 0.2, emit=0.7)
    for i in range(drops):
        o = block(f"{name}_drop{i}", (0.014, 0.014, 0.14), (0, -500, -60), 0.006, dm, None, c, segs=1)
        o.visible_shadow = False
    bm_ = mat("boltMat", "#fff27a", 0.3, emit=12.0)
    br = empty(f"{name}_bolt", coll=c)
    pts = [(0, 0), (0.18, -0.25), (-0.06, -0.42), (0.16, -0.7), (-0.02, -1.0)]
    for k in range(4):
        (x1, z1), (x2, z2) = pts[k], pts[k + 1]
        L = math.hypot(x2 - x1, z2 - z1)
        o = block(f"{name}_bolt{k}", (0.07, 0.07, L), ((x1 + x2) / 2, 0, (z1 + z2) / 2), 0.02, bm_, br, c, segs=1)
        o.rotation_euler[1] = math.atan2(x2 - x1, z2 - z1)
        o.visible_shadow = False
    return root

def umbrella(name="Umbrella"):
    import bmesh
    c = col("Props")
    root = empty(name, coll=c)
    me = bpy.data.meshes.new(f"{name}_canM"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.75, radius2=0.04, depth=0.32)
    bm.to_mesh(me); bm.free()
    can = bpy.data.objects.new(f"{name}_canopy", me); c.objects.link(can); can.parent = root
    can.location = (0, 0, 1.0); can.data.materials.append(mat("umbrella", "#f2cf4a", 0.5))
    block(f"{name}_pole", (0.03, 0.03, 1.05), (0, 0, 0.5), 0.01, mat("metalDark", "#2a2a2e", 0.3), root, c)
    block(f"{name}_tip", (0.04, 0.04, 0.1), (0, 0, 1.2), 0.015, mat("metalDark", "#2a2a2e", 0.3), root, c)
    block(f"{name}_handle", (0.06, 0.06, 0.14), (0, 0, 0.02), 0.025, mat("woodDark", "#6a4226", 0.6), root, c)
    return root

def homework(name, x, y, z):
    c = col("Props")
    root = empty(name, (x, y, z), coll=c)
    block(f"{name}_sheet", (0.3, 0.4, 0.006), (0, 0, 0.003), 0.0, mat("paper", "#fbfbf6", 0.7), root, c)
    for k in range(5):
        block(f"{name}_line{k}", (0.22, 0.012, 0.002), (0, -0.14 + k * 0.06, 0.007), 0.0, mat("ink", "#3a4a8a", 0.6), root, c)
    block(f"{name}_mush", (0.34, 0.36, 0.05), (0, 0, 0.02), 0.025, mat("mush", "#7f8c9a", 0.15), root, c).hide_render = True
    return root

# ---------------- thank-you-hair: growable hair, street props, parade ----------------
def hair_rig(name, neck, colour):
    """a mane hanging down the back of a character's head. Parent: the character's neck empty. Scale the returned
    pivot's z to set the length in the character's own units (0.85 ~ mid back, 1.92 ~ the floor). Side locks: f"{name}_sides"."""
    c = col("Props")
    hm = mat(f"hair_{colour}", colour, 0.6)
    dk = mat(f"hairDark_{colour}", "#" + "".join(f"{int(int(colour[i:i + 2], 16) * 0.7):02x}" for i in (1, 3, 5)), 0.6)
    piv = empty(name, (0, 0.24, 0.5), parent=neck, coll=c)
    block(f"{name}_mane", (0.62, 0.16, 1.0), (0, 0.03, -0.5), 0.05, hm, piv, c)
    for k, x in enumerate((-0.18, -0.06, 0.06, 0.18)):
        block(f"{name}_strand{k}", (0.03, 0.02, 0.96), (x, 0.115, -0.5), 0.008, dk, piv, c)
    sides = empty(f"{name}_sides", (0, 0, 0.42), parent=neck, coll=c)
    for sx in (-1, 1):
        block(f"{name}_side{sx}", (0.08, 0.36, 1.0), (sx * 0.25, 0.03, -0.5), 0.03, hm, sides, c)
    front = empty(f"{name}_front", (0, 0, 0.04), parent=neck, coll=c)  # locks draped over the shoulders, down the chest
    for sx in (-1, 1):
        block(f"{name}_lock{sx}", (0.13, 0.07, 1.0), (sx * 0.21, -0.2, -0.5), 0.03, hm, front, c)
    piv.scale = (1, 1, 0.001); sides.scale = (1, 1, 0.001); front.scale = (1, 1, 0.001)
    return piv

def hair_trail(name, colour):
    """a carpet of hair on the ground: root at the start, runs along local +y. Scale y = length (m), x = width factor."""
    c = col("Props")
    hm = mat(f"hair_{colour}", colour, 0.6)
    dk = mat(f"hairDark_{colour}", "#" + "".join(f"{int(int(colour[i:i + 2], 16) * 0.7):02x}" for i in (1, 3, 5)), 0.6)
    root = empty(name, (0, -500, -60), coll=c)
    block(f"{name}_mat", (0.62, 1.0, 0.12), (0, 0.5, 0.06), 0.02, hm, root, c)
    for k, x in enumerate((-0.22, -0.11, 0.0, 0.11, 0.22)):
        block(f"{name}_strand{k}", (0.035, 1.0, 0.02), (x, 0.5, 0.125), 0.005, dk, root, c)
    roll = empty(f"{name}Roll", (0, -500, -60), coll=c)  # the rolling front edge
    block(f"{name}Roll_body", (0.8, 0.45, 0.42), (0, 0, 0.21), 0.2, hm, roll, c, segs=4)
    return root

def hair_mound(name, colour):
    """the hairy mountain: big rounded lumps, root at the ground centre; scale it"""
    c = col("Props")
    hm = mat(f"hair_{colour}", colour, 0.6)
    dk = mat(f"hairDark_{colour}", "#" + "".join(f"{int(int(colour[i:i + 2], 16) * 0.7):02x}" for i in (1, 3, 5)), 0.6)
    root = empty(name, (0, -500, -60), coll=c)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 0.9, 1.6), (1.3, 0.3, 0.6, 1.1), (-1.3, -0.2, 0.6, 1.2), (0.4, -0.9, 0.45, 0.9),
                                         (-0.5, 0.9, 0.55, 1.0), (0.2, 0.1, 1.9, 0.9), (1.9, -0.6, 0.35, 0.7), (-2.0, 0.6, 0.35, 0.7))):
        block(f"{name}_lump{k}", (r * 1.4, r * 1.3, r * 1.15), (dx, dy, dz), r * 0.45, hm if k % 3 else dk, root, c, segs=4)
    return root

def hair_loop(name, colour):
    """a ring of hair wrapped round a waist (tangled drummer); root at the ring centre"""
    c = col("Props")
    hm = mat(f"hair_{colour}", colour, 0.6)
    root = empty(name, (0, -500, -60), coll=c)
    for k, (x, y, sx, sy) in enumerate(((0, -0.34, 0.86, 0.12), (0, 0.34, 0.86, 0.12), (-0.43, 0, 0.12, 0.8), (0.43, 0, 0.12, 0.8))):
        block(f"{name}_b{k}", (sx, sy, 0.14), (x, y, 0), 0.05, hm, root, c)
        block(f"{name}_c{k}", (sx, sy, 0.12), (x, y, 0.32), 0.05, hm, root, c).rotation_euler[1] = 0.12 * (1 - 2 * (k % 2))
    return root

def ice_cart(name, x, y, rot=0.0):
    c = col("Props")
    root = empty(name, (x, y, 0), coll=c); root.rotation_euler[2] = rot
    wm, pk = mat("cartWhite", "#f7f4ee", 0.4), mat("cartPink", "#f48fb1", 0.45)
    block(f"{name}_box", (1.7, 0.9, 0.9), (0, 0, 0.75), 0.06, wm, root, c)
    block(f"{name}_stripe", (1.72, 0.92, 0.16), (0, 0, 0.85), 0.03, pk, root, c)
    block(f"{name}_lid", (1.76, 0.96, 0.08), (0, 0, 1.24), 0.03, pk, root, c)
    for sx in (-1, 1):
        block(f"{name}_wheel{sx}", (0.08, 0.5, 0.5), (sx * 0.62, 0, 0.27), 0.2, mat("tyre", "#2a2a2e", 0.7), root, c, segs=4)
        block(f"{name}_pole{sx}", (0.05, 0.05, 1.2), (sx * 0.78, 0.38, 1.85), 0.01, mat("metalGrey", "#8d949c", 0.25), root, c)
    for k in range(5):
        block(f"{name}_awn{k}", (0.4, 1.3, 0.1), (-0.8 + k * 0.4, 0.2, 2.5), 0.03, pk if k % 2 else wm, root, c)
    for k, colr in enumerate(("#f48fb1", "#f7e38a", "#8a5a34")):
        block(f"{name}_scoop{k}", (0.22, 0.22, 0.2), (-0.4 + k * 0.4, 0, 1.38), 0.09, mat(f"scoop{k}", colr, 0.4), root, c, segs=4)
    return root

def cone(name):
    """an ice cream cone; local +z is up the cone"""
    c = col("Props")
    root = empty(name, coll=c)
    block(f"{name}_wafer", (0.09, 0.09, 0.18), (0, 0, 0.09), 0.02, mat("wafer", "#d9a35a", 0.6), root, c)
    block(f"{name}_scoop", (0.15, 0.15, 0.13), (0, 0, 0.23), 0.06, mat("scoop0", "#f48fb1", 0.4), root, c, segs=4)
    return root

def car(name, colour="#3f9fd5"):
    """a blocky car, ~3.8 m long along local +y (the front)"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    body = mat(f"car_{colour}", colour, 0.35)
    block(f"{name}_body", (1.8, 3.8, 0.7), (0, 0, 0.6), 0.12, body, root, c)
    block(f"{name}_cabin", (1.6, 2.0, 0.65), (0, -0.25, 1.25), 0.12, body, root, c)
    gl = mat("carGlass", "#2f3f5a", 0.1, spec=0.8)
    block(f"{name}_wind", (1.5, 0.05, 0.5), (0, 0.77, 1.27), 0.03, gl, root, c).rotation_euler[0] = -0.35
    for sx in (-1, 1):
        block(f"{name}_sideWin{sx}", (0.04, 1.7, 0.45), (sx * 0.8, -0.25, 1.28), 0.02, gl, root, c)
        block(f"{name}_light{sx}", (0.3, 0.05, 0.16), (sx * 0.6, 1.9, 0.7), 0.03, mat("headlight", "#fff6c8", 0.2, emit=1.5), root, c)
        for sy in (-1, 1):
            block(f"{name}_wheel{sx}{sy}", (0.3, 0.66, 0.66), (sx * 0.82, sy * 1.2, 0.33), 0.25, mat("tyre", "#2a2a2e", 0.7), root, c, segs=4)
    block(f"{name}_grill", (1.0, 0.05, 0.22), (0, 1.91, 0.5), 0.03, mat("metalGrey", "#8d949c", 0.25), root, c)
    return root

def dog(name):
    """a blocky brown-and-white dog, faces local -y, ~0.45 m tall"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    fur, wh = mat("dogFur", "#a8703a", 0.85), mat("dogWhite", "#f4f1ea", 0.85)
    block(f"{name}_body", (0.28, 0.55, 0.26), (0, 0.05, 0.3), 0.09, fur, root, c)
    block(f"{name}_head", (0.26, 0.24, 0.24), (0, -0.3, 0.48), 0.08, fur, root, c)
    block(f"{name}_snout", (0.14, 0.14, 0.11), (0, -0.46, 0.43), 0.04, wh, root, c)
    block(f"{name}_nose", (0.06, 0.03, 0.05), (0, -0.535, 0.47), 0.015, mat("dogNose", "#1d1a1a", 0.3), root, c)
    for sx in (-1, 1):
        block(f"{name}_ear{sx}", (0.05, 0.1, 0.18), (sx * 0.15, -0.28, 0.46), 0.02, mat("dogEar", "#6a4226", 0.85), root, c)
        block(f"{name}_eye{sx}", (0.04, 0.01, 0.05), (sx * 0.06, -0.425, 0.53), 0.01, mat("catEye", "#2a2a1a", 0.2), root, c)
    for k, (dx, dy) in enumerate(((-0.09, -0.15), (0.09, -0.15), (-0.09, 0.24), (0.09, 0.24))):
        block(f"{name}_leg{k}", (0.08, 0.08, 0.2), (dx, dy, 0.1), 0.02, wh, root, c)
    block(f"{name}_tail", (0.05, 0.05, 0.24), (0, 0.36, 0.45), 0.02, fur, root, c).rotation_euler[0] = 0.6
    return root

def parade_float(name):
    """a parade float on a skirted platform, ~5 m long along local x; root on the ground"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    block(f"{name}_deck", (5.0, 2.8, 0.25), (0, 0, 0.95), 0.05, mat("floatDeck", "#f2cf4a", 0.5), root, c)
    cols = ["#e2453c", "#f2cf4a", "#3f9fd5", "#5dbf8a", "#9a6ad5"]
    for k in range(10):
        block(f"{name}_skirt{k}", (0.5, 2.9, 0.82), (-2.25 + k * 0.5, 0, 0.42), 0.02, mat(f"skirt{k % 5}", cols[k % 5], 0.7), root, c)
    star = block(f"{name}_star", (1.8, 0.4, 1.8), (0, 0, 2.6), 0.12, mat("floatStar", "#ffd23f", 0.35, emit=0.15), root, c)
    star.rotation_euler[1] = math.radians(45)
    block(f"{name}_star2", (1.8, 0.38, 1.8), (0, 0, 2.6), 0.12, mat("floatStar", "#ffd23f", 0.35, emit=0.15), root, c)
    block(f"{name}_post", (0.25, 0.25, 1.4), (0, 0, 1.6), 0.03, mat("floatPost", "#f4f1ea", 0.5), root, c)
    for k, x in enumerate((-2.0, -1.2, 1.2, 2.0)):
        block(f"{name}_flower{k}", (0.4, 0.4, 0.4), (x, -0.9, 1.3), 0.17, mat(f"skirt{(k + 2) % 5}", cols[(k + 2) % 5], 0.7), root, c, segs=4)
    return root

def balloon(name, colour):
    """a balloon on a 1.3 m string; root at the bottom of the string"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    block(f"{name}_body", (0.42, 0.42, 0.52), (0, 0, 1.55), 0.19, mat(f"balloon_{colour}", colour, 0.25), root, c, segs=4)
    block(f"{name}_string", (0.012, 0.012, 1.3), (0, 0, 0.65), 0.004, mat("trim_#ffffff", "#ffffff", 0.5), root, c, segs=1)
    return root

def drum(name):
    c = col("Props")
    root = empty(name, coll=c)
    block(f"{name}_shell", (0.55, 0.55, 0.36), (0, 0, 0), 0.2, mat("drumRed", "#d4302c", 0.4), root, c, segs=4)
    for z in (-0.18, 0.18):
        block(f"{name}_rim{z}", (0.57, 0.57, 0.05), (0, 0, z), 0.2, mat("trim_#ffffff", "#ffffff", 0.5), root, c, segs=4)
    return root

def hand_prop(name, kind):
    """small things held in a hand; local +z points along the forearm's grip"""
    c = col("Props")
    root = empty(name, coll=c)
    if kind == "jug":
        block(f"{name}_body", (0.16, 0.14, 0.26), (0, -0.08, 0.0), 0.03, mat("jugGlass", "#cfe8f0", 0.1), root, c)
        block(f"{name}_juice", (0.15, 0.13, 0.16), (0, -0.08, -0.04), 0.03, mat("juice", "#f39a2c", 0.2), root, c)
    elif kind == "glass":
        block(f"{name}_body", (0.08, 0.08, 0.14), (0, -0.06, 0.0), 0.02, mat("juice", "#f39a2c", 0.2), root, c)
    elif kind == "pencil":
        block(f"{name}_body", (0.025, 0.025, 0.2), (0, -0.06, 0.0), 0.006, mat("pencil", "#f2c12e", 0.5), root, c)
        block(f"{name}_tip", (0.018, 0.018, 0.04), (0, -0.06, 0.12), 0.006, mat("wafer", "#d9a35a", 0.6), root, c)
        block(f"{name}_rub", (0.026, 0.026, 0.03), (0, -0.06, -0.11), 0.006, mat("scoop0", "#f48fb1", 0.4), root, c)
    elif kind == "comb":
        block(f"{name}_spine", (0.04, 0.02, 0.2), (0, -0.07, 0.0), 0.006, mat("comb", "#3fc1b0", 0.3), root, c)
        for k in range(7):
            block(f"{name}_tooth{k}", (0.05, 0.012, 0.012), (0.04, -0.07, -0.08 + k * 0.027), 0.002, mat("comb", "#3fc1b0", 0.3), root, c, segs=1)
    return root

# ---------------- interrupt-colour: duck, stage, fireworks, lamp posts, more hand props ----------------
def duck(name):
    """a blocky white duck, faces local -y, ~0.4 m tall; root on the ground"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    wh, org = mat("duckWhite", "#f7f6f0", 0.7), mat("duckBeak", "#f39a2c", 0.45)
    block(f"{name}_body", (0.26, 0.4, 0.22), (0, 0.04, 0.2), 0.09, wh, root, c, segs=4)
    block(f"{name}_tail", (0.14, 0.1, 0.1), (0, 0.26, 0.28), 0.04, wh, root, c).rotation_euler[0] = -0.5
    block(f"{name}_neck", (0.11, 0.11, 0.16), (0, -0.13, 0.33), 0.04, wh, root, c)
    block(f"{name}_head", (0.17, 0.17, 0.15), (0, -0.15, 0.44), 0.06, wh, root, c, segs=4)
    block(f"{name}_beak", (0.1, 0.11, 0.04), (0, -0.27, 0.42), 0.015, org, root, c)
    for sx in (-1, 1):
        block(f"{name}_eye{sx}", (0.01, 0.03, 0.04), (sx * 0.085, -0.19, 0.47), 0.005, mat("catEye", "#2a2a1a", 0.2), root, c)
        block(f"{name}_foot{sx}", (0.07, 0.1, 0.02), (sx * 0.06, -0.02, 0.01), 0.005, org, root, c)
        block(f"{name}_leg{sx}", (0.025, 0.025, 0.1), (sx * 0.06, 0.02, 0.06), 0.005, org, root, c)
    return root

def lamp_post(name, x, y, colour="#ffe2a8", energy=120.0):
    """a street lamp with a glowing head and a real point light (cut off at 25 m so it never reaches other sets)"""
    c = col("Set")
    block(f"{name}_pole", (0.14, 0.14, 3.6), (x, y, 1.8), 0.03, mat("metalDark", "#2a2a2e", 0.3), coll=c)
    block(f"{name}_head", (0.42, 0.42, 0.36), (x, y, 3.75), 0.1, mat("lampGlow", colour, 0.3, emit=4.0), coll=c)
    L = bpy.data.lights.new(f"{name}_light", "POINT"); L.energy = energy; L.color = srgb(colour); L.shadow_soft_size = 0.3
    if hasattr(L, "use_custom_distance"):
        L.use_custom_distance = True; L.cutoff_distance = 25
    o = bpy.data.objects.new(f"{name}_light", L); c.objects.link(o); o.location = (x, y, 3.5)
    return o

def stage(x0, y0):
    """an outdoor stage facing -y with a podium, a bunting string and bulbs; platform top at z 0.8"""
    c = col("Set")
    block("stg_deck", (8, 4, 0.8), (x0, y0, 0.4), 0.04, mat("stageWood", "#a8723f", 0.5), coll=c)
    block("stg_front", (8.05, 0.08, 0.8), (x0, y0 - 2.0, 0.4), 0.02, mat("stgSkirt", "#2f4f8a", 0.7), coll=c)
    block("stg_back", (8, 0.2, 3.6), (x0, y0 + 1.9, 2.6), 0.04, mat("stgBack", "#5a2a6a", 0.8), coll=c)
    for k in range(7):  # paper stars on the back wall
        block(f"stg_star{k}", (0.4, 0.05, 0.4), (x0 - 3 + k, y0 + 1.78, 2.6 + (k % 2) * 0.8), 0.05, mat("star", "#ffd84a", 0.3, emit=0.6), coll=c).rotation_euler[1] = 0.785
    block("stg_podium", (0.8, 0.6, 1.15), (x0, y0 - 0.9, 0.8 + 0.575), 0.04, mat("podium", "#7a4a2a", 0.55), coll=c)
    block("stg_podTop", (0.9, 0.7, 0.06), (x0, y0 - 0.9, 1.98), 0.02, mat("podTop", "#5a3420", 0.5), coll=c)
    block("stg_seal", (0.36, 0.04, 0.36), (x0, y0 - 1.21, 1.45), 0.08, mat("seal", "#f2cf4a", 0.3, emit=0.3), coll=c)
    block("stg_micPole", (0.03, 0.03, 0.4), (x0, y0 - 1.1, 2.15), 0.01, mat("metalDark", "#2a2a2e", 0.3), coll=c)
    block("stg_mic", (0.08, 0.08, 0.14), (x0, y0 - 1.2, 2.38), 0.03, mat("metalGrey", "#8d949c", 0.25), coll=c)
    cols = ["#e2453c", "#f2cf4a", "#3f9fd5", "#5dbf8a", "#9a6ad5"]
    for k in range(17):  # bunting along the top of the back wall, and glowing bulbs
        x = x0 - 4 + k * 0.5
        f = block(f"stg_flag{k}", (0.3, 0.03, 0.3), (x, y0 + 1.7, 4.15), 0.01, mat(f"skirt{k % 5}", cols[k % 5], 0.7), coll=c)
        f.rotation_euler[1] = 0.785
        block(f"stg_bulb{k}", (0.1, 0.1, 0.1), (x + 0.25, y0 + 1.7, 4.45), 0.04, mat("bulb", "#ffe9a8", 0.3, emit=6.0), coll=c, segs=2)
    L = bpy.data.lights.new("stg_wash", "AREA"); L.energy = 900; L.size = 5; L.color = srgb("#ffe6c0")
    o = bpy.data.objects.new("stg_wash", L); c.objects.link(o); o.location = (x0, y0 - 5, 5.5)
    o.rotation_euler = (math.radians(50), 0, 0)
    return c

def firework(name, colour, n=48):
    """a burst: n glowing sparks on a unit sphere round the root (scale the root = radius); its own material, so the
    story can fade the emission strength"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    m = bpy.data.materials.get(f"fw_{name}") or mat(f"fw_{name}", colour, 0.3, emit=10.0)
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; r = math.sqrt(1 - z * z); a = i * ga
        p = Vector((r * math.cos(a), r * math.sin(a), z))
        o = block(f"{name}_s{i}", (0.1, 0.1, 0.55), tuple(p), 0.02, m, root, c, segs=1)
        o.rotation_euler = p.to_track_quat("Z", "Y").to_euler()
        o.visible_shadow = False
    return root

def bowl_prop(name):
    """a cereal bowl held flat; local +z along the forearm"""
    c = col("Props")
    root = empty(name, coll=c)
    block(f"{name}_bowl", (0.24, 0.24, 0.1), (0, -0.12, 0.0), 0.04, mat("bowlBlue", "#f4f1ea", 0.3), root, c)
    block(f"{name}_cereal", (0.2, 0.2, 0.03), (0, -0.12, 0.045), 0.01, mat("cereal", "#e8b04a", 0.7), root, c)
    block(f"{name}_spoon", (0.02, 0.02, 0.2), (0.06, -0.12, 0.09), 0.006, mat("metalGrey", "#8d949c", 0.25), root, c).rotation_euler[1] = 0.5
    return root

def letter_prop(name):
    c = col("Props")
    root = empty(name, coll=c)
    block(f"{name}_env", (0.24, 0.015, 0.16), (0, -0.07, 0.04), 0.004, mat("paper", "#fbfbf6", 0.7), root, c)
    block(f"{name}_stamp", (0.04, 0.017, 0.05), (0.08, -0.071, 0.08), 0.002, mat("apple", "#d4302c", 0.3), root, c)
    return root

def bread_prop(name):
    c = col("Props")
    root = empty(name, coll=c)
    block(f"{name}_loaf", (0.12, 0.12, 0.42), (0, -0.08, 0.06), 0.05, mat("bread", "#d9a35a", 0.6), root, c)
    for k in range(3):
        block(f"{name}_cut{k}", (0.125, 0.04, 0.03), (0, -0.115, -0.06 + k * 0.11), 0.01, mat("breadCut", "#f4d9a6", 0.6), root, c)
    return root

# ---------------- hum-plants: things that grow (scale the root; every root sits at the base) ----------------
def pot_plant(name, x=0.0, y=0.0, z=0.0, leaf="#3fa34a", pot="#c8643a"):
    """a potted plant ~0.45 m tall; scale the empty `name` to grow it (the pot is a separate object that stays put)"""
    c = col("Props")
    block(f"{name}_pot", (0.2, 0.2, 0.18), (x, y, z + 0.09), 0.04, mat(f"pot_{pot}", pot, 0.7), coll=c)
    root = empty(name, (x, y, z + 0.17), coll=c)
    lm, dm = mat(f"leaf_{leaf}", leaf, 0.75), mat("leafDark", "#2c7a34", 0.75)
    block(f"{name}_stem", (0.04, 0.04, 0.3), (0, 0, 0.15), 0.01, dm, root, c)
    for k, (dx, dz, a) in enumerate(((-0.08, 0.12, 0.6), (0.08, 0.17, -0.6), (-0.06, 0.24, 0.5), (0.07, 0.28, -0.5))):
        b = block(f"{name}_lf{k}", (0.14, 0.03, 0.07), (dx, 0, dz), 0.02, lm, root, c); b.rotation_euler[1] = a
    block(f"{name}_top", (0.14, 0.14, 0.12), (0, 0, 0.33), 0.05, lm, root, c, segs=3)
    return root

def fern(name, x, y, z, leaf="#4fb04a"):
    """a blocky fern bursting up from a point; scale the root to grow it"""
    c = col("Props")
    root = empty(name, (x, y, z), coll=c)
    lm = mat(f"leaf_{leaf}", leaf, 0.75)
    for k in range(7):
        a = k * 2 * math.pi / 7
        b = block(f"{name}_fr{k}", (0.08, 0.03, 0.6), (0.16 * math.cos(a), 0.16 * math.sin(a), 0.26), 0.015, lm, root, c)
        b.rotation_euler = (0.55 * math.sin(a), -0.55 * math.cos(a), 0)
    block(f"{name}_core", (0.1, 0.1, 0.35), (0, 0, 0.17), 0.03, mat("leafDark", "#2c7a34", 0.75), root, c)
    return root

def grow_tree(name, x, y, s=1.0):
    """the town tree, but parented to an empty at its foot so it can grow; scale the root"""
    c = col("Props")
    root = empty(name, (x, y, 0), coll=c)
    root.scale = (s, s, s)
    block(f"{name}_trunk", (0.35, 0.35, 2.2), (0, 0, 1.1), 0.05, mat("trunk", "#7a5234", 0.8), root, c)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 3.0, 1.5), (0.6, 0.3, 2.6, 1.1), (-0.6, -0.2, 2.7, 1.1))):
        block(f"{name}_lf{k}", (r * 1.4, r * 1.4, r * 1.2), (dx, dy, dz), 0.35, mat("leaf", "#3f9a3c", 0.8), root, c, segs=4)
    return root

def rose(name, x, y, z):
    """a rose ~0.3 m tall on a table; at scale 12 the bloom is as big as a bus"""
    c = col("Props")
    root = empty(name, (x, y, z), coll=c)
    stem, leaf = mat("roseStem", "#2f8a3a", 0.7), mat("leaf_#4fb04a", "#4fb04a", 0.75)
    red, dark = mat("rosePetal", "#e0284a", 0.5), mat("rosePetalDk", "#a81a38", 0.5)
    block(f"{name}_stem", (0.02, 0.02, 0.24), (0, 0, 0.12), 0.006, stem, root, c)
    for sx in (-1, 1):
        b = block(f"{name}_leaf{sx}", (0.07, 0.02, 0.035), (sx * 0.035, 0, 0.1 + 0.03 * sx), 0.01, leaf, root, c)
        b.rotation_euler[1] = -0.5 * sx
    block(f"{name}_core", (0.06, 0.06, 0.06), (0, 0, 0.27), 0.02, dark, root, c)
    for k in range(5):
        a = k * 2 * math.pi / 5
        b = block(f"{name}_pt{k}", (0.055, 0.02, 0.06), (0.035 * math.cos(a), 0.035 * math.sin(a), 0.265), 0.01, red, root, c)
        b.rotation_euler = (0, 0, a + math.pi / 2)
        b.rotation_euler[0] = 0.3
    return root

def show_table(name, x, y, w=2.2, colour="#f4f1ea"):
    """a trestle table with a cloth (top at z 0.78); scale the root's z to flatten it"""
    c = col("Props")
    root = empty(name, (x, y, 0), coll=c)
    block(f"{name}_top", (w, 0.8, 0.06), (0, 0, 0.76), 0.02, mat("wood", "#8a5a34", 0.6), root, c)
    block(f"{name}_cloth", (w + 0.04, 0.84, 0.3), (0, 0, 0.64), 0.01, mat(f"cloth_{colour}", colour, 0.85), root, c)
    for sx in (-1, 1):
        block(f"{name}_leg{sx}", (0.07, 0.6, 0.74), (sx * (w / 2 - 0.15), 0, 0.37), 0.01, mat("wood", "#8a5a34", 0.6), root, c)
    return root

def ribbon(name):
    """a blue prize rosette, face toward -y"""
    c = col("Props")
    root = empty(name, coll=c)
    blue = mat("ribbonBlue", "#2f6fdc", 0.45)
    block(f"{name}_disc", (0.16, 0.03, 0.16), (0, 0, 0), 0.07, blue, root, c, segs=4)
    block(f"{name}_mid", (0.08, 0.035, 0.08), (0, -0.005, 0), 0.035, mat("seal", "#f2cf4a", 0.3, emit=0.3), root, c, segs=3)
    for sx in (-1, 1):
        b = block(f"{name}_tail{sx}", (0.05, 0.02, 0.16), (sx * 0.03, 0.005, -0.13), 0.005, blue, root, c); b.rotation_euler[1] = 0.25 * sx
    return root

def crib(name, x, y):
    """a baby's cot (mattress top z 0.55), open toward -y, with a blue blanket"""
    c = col("Set")
    wd = mat("cribWood", "#f4f1ea", 0.5)
    block(f"{name}_base", (1.3, 0.75, 0.12), (x, y, 0.45), 0.02, wd, coll=c)
    block(f"{name}_mat", (1.22, 0.68, 0.1), (x, y, 0.55), 0.04, mat("sheet", "#f4f1ea", 0.8), coll=c)
    for sx in (-1, 1):
        block(f"{name}_end{sx}", (0.06, 0.8, 1.0), (x + sx * 0.66, y, 0.5), 0.02, wd, coll=c)
    block(f"{name}_rail", (1.3, 0.05, 0.05), (x, y + 0.38, 0.98), 0.01, wd, coll=c)
    for k in range(9):
        block(f"{name}_bar{k}", (0.03, 0.03, 0.45), (x - 0.56 + k * 0.14, y + 0.38, 0.75), 0.005, wd, coll=c)
    block(f"{name}_blanket", (0.9, 0.5, 0.24), (x, y - 0.12, 0.68), 0.06, mat("babyBlanket", "#8fc4f0", 0.85), coll=c)
    return c

def music_note(name, colour="#2a2a5a"):
    """a blocky eighth note ~0.22 m tall for the humming; scale/move the root"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    m = mat(f"note_{colour}", colour, 0.3, emit=0.4)
    block(f"{name}_head", (0.09, 0.03, 0.07), (0, 0, 0), 0.03, m, root, c)
    block(f"{name}_stem", (0.018, 0.02, 0.2), (0.038, 0, 0.1), 0.004, m, root, c)
    b = block(f"{name}_flag", (0.07, 0.02, 0.025), (0.07, 0, 0.17), 0.006, m, root, c); b.rotation_euler[1] = 0.6
    for o in root.children:
        o.visible_shadow = False
    return root

# ---------------- brag-head: cap, sandwiches, small kite ----------------
def cap_prop(name, colour="#3f6fb5"):
    """a loose baseball cap that fits over a character's hair; parent it to the neck at z 0.53"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    m = mat(f"cap_{colour}", colour, 0.55)
    block(f"{name}_dome", (0.56, 0.52, 0.2), (0, 0.01, 0.02), 0.08, m, root, c, segs=4)
    block(f"{name}_brim", (0.46, 0.26, 0.04), (0, -0.33, -0.05), 0.015, m, root, c)
    block(f"{name}_button", (0.07, 0.07, 0.04), (0, 0.01, 0.13), 0.015, mat("trim_#ffffff", "#ffffff", 0.5), root, c)
    return root

def sandwich(name, x, y, z=0.0):
    """a fat picnic sandwich ~0.3 m wide; squash the root's z to flatten it"""
    c = col("Props")
    root = empty(name, (x, y, z), coll=c)
    for k, (w, h, zz, key, hexc) in enumerate(((0.34, 0.06, 0.03, "breadCut", "#f4d9a6"), (0.38, 0.03, 0.075, "lettuce", "#6cc24a"),
                                               (0.34, 0.03, 0.105, "cheese", "#f7c531"), (0.33, 0.04, 0.14, "ham", "#f08a94"),
                                               (0.34, 0.06, 0.19, "breadCut", "#f4d9a6"))):
        block(f"{name}_l{k}", (w, w, h), (0, 0, zz), 0.015, mat(key, hexc, 0.6), root, c)
    return root

def small_kite(name, colour="#9a6ad5"):
    """a child's kite ~0.9 m across with a bow tail; root at the kite's centre, face toward -y"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    wh = mat("trim_#ffffff", "#ffffff", 0.5)
    d = block(f"{name}_body", (0.64, 0.04, 0.64), (0, 0, 0), 0.02, mat(f"kite_{colour}", colour, 0.5, emit=0.15), root, c); d.rotation_euler[1] = math.radians(45)
    block(f"{name}_v", (0.035, 0.05, 0.88), (0, -0.01, 0), 0.005, wh, root, c)
    block(f"{name}_h", (0.88, 0.05, 0.035), (0, -0.01, 0), 0.005, wh, root, c)
    for j in range(4):
        block(f"{name}_bow{j}", (0.14, 0.03, 0.08), (0.05 * (1 if j % 2 else -1), 0, -0.6 - j * 0.17), 0.01, mat("kiteBow", "#f2cf4a", 0.5), root, c)
    return root

# ---------------- door-gravity: hinged doors, cat flap, town hall, clouds, giant cake ----------------
def swing_door(name, x, y, w=1.1, h=2.25, colour="#c8643a", frame="#ffffff", inside="#3a2a2a", flap=False):
    """a hinged door on a wall that faces -y (wall face at y). Rotate the empty `name`'s z by -angle to open it toward
    the camera. flap=True adds a cat flap: the empty f"{name}_flap" hinges at its top edge (rotate x, negative = inward)."""
    c = col("Set")
    fm = mat(f"trim_{frame}", frame, 0.5)
    block(f"{name}_hole", (w, 0.03, h), (x, y - 0.015, h / 2), 0, mat(f"doorIn_{inside}", inside, 0.9), coll=c)
    for sx in (-1, 1):
        block(f"{name}_jamb{sx}", (0.1, 0.12, h + 0.1), (x + sx * (w / 2 + 0.05), y - 0.05, h / 2 + 0.05), 0.02, fm, coll=c)
    block(f"{name}_lintel", (w + 0.2, 0.12, 0.1), (x, y - 0.05, h + 0.05), 0.02, fm, coll=c)
    piv = empty(name, (x - w / 2, y - 0.07, 0), coll=c)
    dm = mat(f"doorLeaf_{colour}", colour, 0.5)
    dk = mat(f"doorPanel_{colour}", "#" + "".join(f"{int(int(colour[i:i + 2], 16) * 0.75):02x}" for i in (1, 3, 5)), 0.5)
    block(f"{name}_leaf", (w - 0.02, 0.07, h - 0.03), (w / 2, 0, h / 2), 0.02, dm, piv, c)
    for z in ((0.7,) if flap else (0.3, 0.7)):
        for sy in (-1, 1):
            block(f"{name}_pan{z}{sy}", (w * 0.66, 0.02, h * 0.3), (w / 2, sy * 0.036, h * z), 0.01, dk, piv, c)
    for sy in (-1, 1):
        block(f"{name}_knob{sy}", (0.1, 0.1, 0.1), (w - 0.14, sy * 0.08, h * 0.45), 0.04, mat("brass", "#f2c040", 0.25), piv, c)
    if flap:
        block(f"{name}_fhole", (0.5, 0.02, 0.6), (w / 2, -0.04, 0.34), 0, mat("flapDark", "#14101a", 0.9), piv, c)
        for sx in (-1, 1):
            block(f"{name}_fside{sx}", (0.05, 0.04, 0.68), (w / 2 + sx * 0.27, -0.045, 0.34), 0.01, fm, piv, c)
        block(f"{name}_ftop", (0.59, 0.05, 0.06), (w / 2, -0.045, 0.67), 0.01, fm, piv, c)
        fp = empty(f"{name}_flap", (w / 2, -0.06, 0.64), parent=piv, coll=c)
        block(f"{name}_fleaf", (0.48, 0.03, 0.58), (0, 0, -0.29), 0.01, mat("flapLeaf", "#f2cf4a", 0.4), fp, c)
        block(f"{name}_fpaw", (0.14, 0.015, 0.12), (0, -0.018, -0.32), 0.04, mat("flapPaw", "#7a4a2a", 0.6), fp, c)
        for k in (-1, 0, 1):
            block(f"{name}_ftoe{k}", (0.05, 0.015, 0.05), (k * 0.075, -0.018, -0.22 + (0.02 if k == 0 else 0)), 0.02, mat("flapPaw", "#7a4a2a", 0.6), fp, c)
    return piv

def fridge_door(name, x0):
    """a hinged door + lit inside for the kitchen() fridge; rotate the empty's z by -angle to open"""
    c = col("Set")
    x, y = x0 - 2.6, 2.1
    bpy.data.objects["kit_fridgeH"].hide_render = True
    block(f"{name}_in", (0.86, 0.02, 1.94), (x, y - 0.012, 1.05), 0, mat("fridgeIn", "#dff3ff", 0.5, emit=0.7), coll=c)
    for k, (dx, z, cc) in enumerate(((-0.2, 0.5, "#e2453c"), (0.15, 0.5, "#5dbf8a"), (-0.1, 1.0, "#f2cf4a"), (0.22, 1.0, "#f39a2c"), (0.0, 1.5, "#9a6ad5"))):
        block(f"{name}_food{k}", (0.2, 0.06, 0.24), (x + dx, y - 0.04, z), 0.03, mat(f"food{k}", cc, 0.5), coll=c)
        block(f"{name}_shelf{k}", (0.86, 0.06, 0.02), (x, y - 0.03, z - 0.13), 0, mat("metalGrey", "#8d949c", 0.25), coll=c)
    piv = empty(name, (x - 0.5, y - 0.05, 0), coll=c)
    block(f"{name}_leaf", (1.0, 0.09, 2.06), (0.5, 0, 1.05), 0.03, mat("fridge", "#eef1f4", 0.3), piv, c)
    block(f"{name}_grip", (0.05, 0.07, 0.6), (0.9, -0.08, 1.25), 0.02, mat("metalGrey", "#8d949c", 0.25), piv, c)
    for k, cc in enumerate(("#e2453c", "#3f9fd5", "#f2cf4a")):
        block(f"{name}_mag{k}", (0.1, 0.02, 0.1), (0.3 + 0.13 * k, -0.05, 1.5 + 0.1 * (k % 2)), 0.02, mat(f"mag{k}", cc, 0.4), piv, c)
    return piv

def town_hall(x0):
    """a plaza with the new town hall: facade at y = 8, giant double doors (empties HallL / HallR, hinged at x0 -/+ 2.2;
    open with z = -angle / +angle), columns, bunting, houses behind"""
    from blocky import house, tree
    c = col("Set")
    block("hall_grass", (120, 100, 0.2), (x0, 20, -0.13), 0, mat("grass", "#6cbf4f", 0.9), coll=c)
    block("hall_plaza", (22, 30, 0.1), (x0, -2, -0.05), 0, mat("plaza", "#dcd2bd", 0.85), coll=c)
    for k in range(-5, 6):
        block(f"hall_joint{k}", (0.06, 30, 0.01), (x0 + k * 2, -2, 0.002), 0, mat("plazaLine", "#bfb39a", 0.9), coll=c)
        block(f"hall_jointx{k}", (22, 0.06, 0.01), (x0, -2 + k * 2, 0.002), 0, mat("plazaLine", "#bfb39a", 0.9), coll=c)
    wall, wh = mat("hallWall", "#f0c987", 0.75), mat("trim_#ffffff", "#ffffff", 0.5)
    block("hall_body", (14, 5, 7.6), (x0, 10.5, 3.8), 0.08, wall, coll=c)
    block("hall_inside", (4.4, 0.04, 5.2), (x0, 7.98, 2.6), 0, mat("hallDark", "#4a3040", 0.9), coll=c)
    block("hall_lintel", (5.2, 0.4, 0.45), (x0, 7.9, 5.45), 0.05, wh, coll=c)
    for sx in (-1, 1):
        block(f"hall_jamb{sx}", (0.4, 0.4, 5.3), (x0 + sx * 2.42, 7.9, 2.65), 0.04, wh, coll=c)
        for j, dx in enumerate((3.4, 6.4)):
            block(f"hall_col{sx}{j}", (0.7, 0.7, 6.9), (x0 + sx * dx, 7.0, 3.45), 0.16, wh, coll=c)
            block(f"hall_cap{sx}{j}", (1.0, 1.0, 0.3), (x0 + sx * dx, 7.0, 6.9), 0.06, wh, coll=c)
            block(f"hall_foot{sx}{j}", (1.0, 1.0, 0.3), (x0 + sx * dx, 7.0, 0.15), 0.06, wh, coll=c)
        for z in (2.0, 4.8):
            block(f"hall_winF{sx}{z}", (1.6, 0.1, 1.8), (x0 + sx * 4.9, 7.97, z), 0.03, wh, coll=c)
            block(f"hall_win{sx}{z}", (1.35, 0.12, 1.55), (x0 + sx * 4.9, 7.95, z), 0.03, mat("window", "#a8d4f0", 0.15, spec=0.8), coll=c)
    roof = mat("hallRoof", "#3f6fb5", 0.6)
    for k, (w, z) in enumerate(((15, 7.4), (11.5, 8.1), (8, 8.8), (4.5, 9.5))):
        block(f"hall_roof{k}", (w, 5.6 - 0.3 * k, 0.75), (x0, 9.6, z), 0.06, wh if k == 0 else roof, coll=c)
    st = block("hall_star", (1.0, 0.2, 1.0), (x0, 6.75, 8.45), 0.06, mat("brass", "#f2c040", 0.25), coll=c); st.rotation_euler[1] = math.radians(45)
    cols = ["#e2453c", "#f2cf4a", "#3f9fd5", "#5dbf8a", "#9a6ad5"]
    for k in range(25):
        u = k / 24
        f = block(f"hall_flag{k}", (0.34, 0.03, 0.34), (x0 - 6.4 + 12.8 * u, 6.55, 6.5 - 0.5 * abs(math.sin(u * 4 * math.pi))), 0.01, mat(f"skirt{k % 5}", cols[k % 5], 0.7), coll=c)
        f.rotation_euler[1] = 0.785
    leafm, pan = mat("hallDoor", "#b5402f", 0.45), mat("hallDoorDk", "#8a2c22", 0.5)
    for nm, sx in (("HallL", -1), ("HallR", 1)):
        p = empty(nm, (x0 + sx * 2.2, 7.85, 0), coll=c)
        block(f"{nm}_leaf", (2.18, 0.16, 5.15), (-sx * 1.09, 0, 2.6), 0.03, leafm, p, c)
        for z in (1.0, 2.6, 4.2):
            block(f"{nm}_pan{z}", (1.5, 0.04, 1.15), (-sx * 1.0, -0.085, z), 0.02, pan, p, c)
        block(f"{nm}_grip", (0.09, 0.09, 0.9), (-sx * 2.0, -0.22, 1.6), 0.035, mat("brass", "#f2c040", 0.25), p, c)
        for z in (1.25, 1.95):
            block(f"{nm}_gm{z}", (0.07, 0.16, 0.07), (-sx * 2.0, -0.14, z), 0.02, mat("brass", "#f2c040", 0.25), p, c)
    for i, x in enumerate((-24, -15, 15, 24)):
        house(c, x0 + x, 16, 7, 5, 4.6 + (i % 2), ["#9fc6e8", "#f4a3a3", "#c7e3a6", "#b9a6e0"][i], ["#a8453a", "#4a5a7a"][i % 2], face=-1)
    for (x, y, s) in ((-9.5, 8, 1.1), (9.5, 8, 1.1), (-13, 3, 1.0), (13, 3, 1.0)):
        tree(c, x0 + x, y, s)
    return c

def sky_cloud(name, x, y, z, w=6.0, d=6.0):
    """a blocky cloud with a flat underside at z (people can stand on it upside down); casts no shadow"""
    c = col("Set")
    m = mat("cloudWhite", "#dbe7f5", 0.95)
    for k, (dx, dy, sx, sy, h) in enumerate(((0, 0, 1.0, 1.0, 0.9), (-0.2, 0.1, 0.6, 0.7, 1.7), (0.22, -0.05, 0.5, 0.6, 1.4), (-0.42, 0, 0.35, 0.6, 0.7), (0.43, 0.05, 0.35, 0.6, 0.6))):
        block(f"{name}_p{k}", (w * sx, d * sy, h), (x + dx * w, y + dy * d, z + h / 2 + 0.02 * k), 0.3, m, coll=c, segs=4).visible_shadow = False

def big_cake(name):
    """a 1.7 m three-tier party cake; root at its base centre"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    sp, ic = mat("sponge", "#f4d9a6", 0.6), mat("icing", "#f4a3c4", 0.4)
    z = 0.0
    for k, (w, h) in enumerate(((1.5, 0.5), (1.08, 0.45), (0.66, 0.4))):
        block(f"{name}_t{k}", (w, w, h), (0, 0, z + h / 2), 0.06, sp, root, c)
        block(f"{name}_i{k}", (w + 0.06, w + 0.06, 0.16), (0, 0, z + h - 0.04), 0.06, ic, root, c, segs=4)
        n = 4
        for j in range(n):
            for s_ in (-1, 1):
                block(f"{name}_d{k}{j}{s_}", (0.12, 0.07, 0.2), ((j - 1.5) * w / n, s_ * (w / 2 + 0.02), z + h - 0.18), 0.03, ic, root, c)
                block(f"{name}_c{k}{j}{s_}", (0.09, 0.09, 0.09), ((j - 1.5) * w / n, s_ * (w / 2 - 0.06), z + h + 0.07), 0.04, mat("apple", "#d4302c", 0.3), root, c)
        z += h
    block(f"{name}_cherry", (0.2, 0.2, 0.2), (0, 0, z + 0.12), 0.09, mat("apple", "#d4302c", 0.3), root, c, segs=4)
    return root

def trumpet(name):
    """a toy trumpet along local -y from the mouthpiece (root)"""
    c = col("Props")
    root = empty(name, coll=c)
    m = mat("brass", "#f2c040", 0.25)
    block(f"{name}_tube", (0.05, 0.5, 0.05), (0, -0.25, 0), 0.02, m, root, c)
    block(f"{name}_loop", (0.04, 0.26, 0.14), (0, -0.24, -0.06), 0.02, m, root, c)
    block(f"{name}_bell", (0.2, 0.1, 0.2), (0, -0.52, 0), 0.04, m, root, c)
    for k in range(3):
        block(f"{name}_v{k}", (0.03, 0.03, 0.1), (0, -0.18 - 0.06 * k, 0.06), 0.01, mat("trim_#ffffff", "#ffffff", 0.5), root, c)
    return root

# ---------------- not-me-copies: baked clones, statue, portrait, cookie jar, tripod, ladder ----------------
def bake(name, objs, inv):
    """join the evaluated meshes of `objs` (outlines and all) into one mesh in the space of `inv`, for cheap instances"""
    import bmesh
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new(); mats = []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        me.transform(inv @ o.matrix_world)
        remap = []
        for m in me.materials:
            m = bpy.data.materials[m.name]
            if m not in mats: mats.append(m)
            remap.append(mats.index(m))
        for p in me.polygons: p.material_index = remap[min(p.material_index, len(remap) - 1)]
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for m in mats: out.materials.append(m)
    out.use_fake_user = True
    return out

def portrait(name, x, y, z):
    """a framed picture of the teacher on a wall facing -y; the empty f"{name}_mo" holds a drawn-on moustache (scale it)"""
    c = col("Set")
    B_ = lambda n, sz, dx, dz, dy, k, h, bev=0.02: block(f"{name}_{n}", sz, (x + dx, y - dy, z + dz), bev, mat(k, h, 0.6), coll=c)
    B_("frame", (1.3, 0.08, 1.6), 0, 0, 0.04, "brass", "#f2c040", 0.03); B_("bg", (1.1, 0.02, 1.4), 0, 0, 0.09, "porBg", "#8fc4dc", 0)
    B_("body", (0.86, 0.03, 0.36), 0, -0.5, 0.11, "porShirt", "#5a7ab5", 0.01); B_("hairb", (0.74, 0.02, 0.72), 0, 0.14, 0.105, "porHair", "#2a201a", 0.009)
    B_("bun", (0.3, 0.02, 0.22), 0, 0.55, 0.105, "porHair", "#2a201a", 0.009); B_("face", (0.6, 0.04, 0.62), 0, 0.04, 0.12, "porSkin", "#e0a77f", 0.015)
    B_("fringe", (0.62, 0.03, 0.14), 0, 0.34, 0.14, "porHair", "#2a201a", 0.01)
    for sx in (-1, 1):
        B_(f"eye{sx}", (0.07, 0.02, 0.12), sx * 0.14, 0.12, 0.145, "porInk", "#1d1a22", 0.009)
    B_("mouth", (0.2, 0.02, 0.035), 0, -0.17, 0.145, "porInk", "#1d1a22", 0.009)
    mo = empty(f"{name}_mo", (x, y - 0.165, z - 0.06), coll=c); ik = mat("moInk", "#17141c", 0.5)
    for sx in (-1, 1):
        for k, (dx, dz, w, a) in enumerate(((0.1, 0.0, 0.24, 0.25), (0.28, 0.0, 0.2, -0.35), (0.38, 0.09, 0.14, -1.2))):
            block(f"{name}_mo{sx}{k}", (w, 0.03, 0.085 - 0.015 * k), (sx * dx, 0, dz), 0.012, ik, mo, c).rotation_euler[1] = sx * a
    return mo

def cookie_jar(name):
    """a jar ~0.36 m tall, root at its base; lid = the empty f"{name}_lid"; the inside is a dark disc with three crumbs"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    block(f"{name}_body", (0.32, 0.32, 0.3), (0, 0, 0.15), 0.07, mat("jarCream", "#f7ead0", 0.3), root, c, segs=4)
    block(f"{name}_band", (0.33, 0.33, 0.08), (0, 0, 0.13), 0.035, mat("jarBlue", "#3f6fb5", 0.35), root, c, segs=4)
    block(f"{name}_ck", (0.14, 0.02, 0.14), (0, -0.167, 0.14), 0.05, mat("cookie", "#c98a45", 0.7), root, c, segs=4)
    for k, (dx, dz) in enumerate(((-0.03, 0.02), (0.03, 0.03), (0.0, -0.03))):
        block(f"{name}_chip{k}", (0.025, 0.02, 0.025), (dx, -0.175, 0.14 + dz), 0.005, mat("choc", "#4a2a1a", 0.5), root, c)
    block(f"{name}_rim", (0.28, 0.28, 0.05), (0, 0, 0.305), 0.02, mat("jarCream", "#f7ead0", 0.3), root, c)
    block(f"{name}_in", (0.23, 0.23, 0.01), (0, 0, 0.328), 0, mat("jarDark", "#2a1c18", 0.9), root, c)
    for k, (dx, dy, s) in enumerate(((-0.05, 0.02, 0.022), (0.04, -0.04, 0.016), (0.06, 0.05, 0.013))):
        block(f"{name}_cr{k}", (s, s, s * 0.7), (dx, dy, 0.337), 0.004, mat("cookie", "#c98a45", 0.7), root, c)
    lid = empty(f"{name}_lid", (0, 0, 0.33), parent=root, coll=c)
    block(f"{name}_lidT", (0.31, 0.31, 0.05), (0, 0, 0.025), 0.02, mat("jarBlue", "#3f6fb5", 0.35), lid, c)
    block(f"{name}_lidK", (0.08, 0.08, 0.06), (0, 0, 0.075), 0.025, mat("jarCream", "#f7ead0", 0.3), lid, c)
    return root

def tripod_camera(name):
    """a big old photo camera on a tripod, lens toward +y; root on the ground"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c); dk = mat("metalDark", "#2a2a2e", 0.3)
    block(f"{name}_box", (0.5, 0.42, 0.42), (0, 0, 1.6), 0.04, mat("camWood", "#8a4a2a", 0.5), root, c)
    block(f"{name}_lens", (0.26, 0.2, 0.26), (0, 0.28, 1.6), 0.08, dk, root, c)
    block(f"{name}_back", (0.4, 0.04, 0.32), (0, -0.22, 1.6), 0.02, dk, root, c)
    block(f"{name}_flashP", (0.04, 0.04, 0.4), (0.3, 0.05, 1.95), 0.01, dk, root, c)
    block(f"{name}_flash", (0.3, 0.1, 0.2), (0.3, 0.05, 2.2), 0.03, mat("lampGlow", "#ffe2a8", 0.3, emit=4.0), root, c)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.5
        l = block(f"{name}_leg{k}", (0.05, 0.05, 1.5), (0.26 * math.cos(a), 0.26 * math.sin(a), 0.7), 0.01, mat("wood", "#8a5a34", 0.6), root, c)
        l.rotation_euler = (0.34 * math.sin(a), -0.34 * math.cos(a), 0)
    return root

def step_ladder(name, h=1.7):
    """a ladder standing at the root, climbing face toward -y"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c); m = mat("ladder", "#e0a040", 0.5)
    for sx in (-1, 1):
        block(f"{name}_rail{sx}", (0.07, 0.1, h), (sx * 0.34, 0, h / 2), 0.015, m, root, c)
        block(f"{name}_leg{sx}", (0.06, 0.06, h), (sx * 0.34, 0.28, h / 2), 0.015, m, root, c).rotation_euler[0] = 0.2
    for k in range(5):
        block(f"{name}_rung{k}", (0.66, 0.12, 0.05), (0, 0, h * (k + 0.5) / 5), 0.01, m, root, c)
    block(f"{name}_top", (0.8, 0.5, 0.07), (0, 0.06, h), 0.02, m, root, c)
    return root

# ---------------- five-more-minutes: a nine-scoop cone, a party hat, duck wings ----------------
def tall_cone(name, n=9):
    """an ice cream cone with n stacked scoops; local +z is up. Scoop k is f"{name}_sc{k}" (scale it to pop it in)."""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    block(f"{name}_wafer", (0.11, 0.11, 0.2), (0, 0, 0.06), 0.025, mat("wafer", "#d9a35a", 0.6), root, c)
    for k in range(n):
        h = ["#f48fb1", "#f7e38a", "#8a5a34", "#7fd6b4", "#f4f1ea", "#9a6ad5", "#f39a2c", "#e2453c", "#4ab0e8"][k % 9]
        block(f"{name}_sc{k}", (0.2, 0.2, 0.15), (0, 0, 0.22 + 0.115 * k), 0.07, mat(f"icecream{k % 9}", h, 0.4), root, c, segs=4)
    return root

def party_hat(name, neck):
    """a striped cone hat that sits on a character's hair; parent: the neck empty"""
    import bmesh
    c = col("Props")
    root = empty(name, (0, 0, 0.56), parent=neck, coll=c)
    for k, (r1, r2, z, h) in enumerate(((0.17, 0.115, 0.06, "#f2cf4a"), (0.115, 0.06, 0.18, "#e2453c"), (0.06, 0.005, 0.3, "#f2cf4a"))):
        me = bpy.data.meshes.new(f"{name}_m{k}"); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r1, radius2=r2, depth=0.12)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f"{name}_c{k}", me); c.objects.link(o); o.parent = root; o.location = (0, 0, z)
        o.data.materials.append(mat(f"hat_{h}", h, 0.5))
    block(f"{name}_pom", (0.1, 0.1, 0.1), (0, 0, 0.38), 0.045, mat("trim_#ffffff", "#ffffff", 0.5), root, c, segs=4)
    return root

def duck_wings(name):
    """two flapping wings for duck(name): empties f"{name}_wing-1" / f"{name}_wing1", rotate y to flap"""
    c = col("Props")
    for sx in (-1, 1):
        w = empty(f"{name}_wing{sx}", (sx * 0.11, 0.03, 0.27), parent=bpy.data.objects[name], coll=c)
        block(f"{name}_wingB{sx}", (0.36, 0.24, 0.05), (sx * 0.18, 0.0, 0), 0.02, mat("duckWhite", "#f7f6f0", 0.7), w, c)

def monkey_bars(name, x, y, length=4.0, h=2.3, colour="#e2453c"):
    """playground monkey bars along x, centred on (x, y); rungs across y at height h (hang a character from a rung)"""
    c = col("Set")
    m, rg = mat(f"mbar_{colour}", colour, 0.35), mat("mbarRung", "#f2cf4a", 0.35)
    for sy in (-1, 1):
        block(f"{name}_rail{sy}", (length + 0.2, 0.08, 0.08), (x, y + sy * 0.32, h + 0.05), 0.02, m, coll=c)
        for sx in (-1, 1):
            block(f"{name}_post{sx}{sy}", (0.1, 0.1, h + 0.1), (x + sx * length / 2, y + sy * 0.32, (h + 0.1) / 2), 0.02, m, coll=c)
    n = int(length / 0.4)
    for k in range(n + 1):
        block(f"{name}_rung{k}", (0.05, 0.64, 0.05), (x - length / 2 + k * length / n, y, h + 0.05), 0.02, rg, coll=c)
    block(f"{name}_mulch", (length + 2.0, 3.0, 0.03), (x, y, 0.015), 0.01, mat("mulch", "#b0844f", 0.95), coll=c)
    return c

def dentist_room(x0):
    """a dentist's surgery: reclining chair at (x0, 1.0), lamp arm, a SMILE poster; floor centre (x0, 0, 0)"""
    c = room("dent", x0, 7, 6, 3.2, wall="#cfe9ef", floor="#e4e4e0")
    ch = mat("dentChair", "#3f9fd5", 0.35)
    block("dent_seat", (0.75, 0.9, 0.16), (x0, 0.9, 0.5), 0.06, ch, coll=c)
    back = block("dent_back", (0.75, 0.16, 1.0), (x0, 1.45, 0.95), 0.06, ch, coll=c); back.rotation_euler[0] = math.radians(-35)
    block("dent_foot", (0.6, 0.7, 0.12), (x0, 0.2, 0.36), 0.05, ch, coll=c)
    block("dent_base", (0.3, 0.3, 0.44), (x0, 0.9, 0.22), 0.03, mat("metalGrey", "#8d949c", 0.25), coll=c)
    block("dent_armPole", (0.08, 0.08, 2.0), (x0 + 0.9, 1.6, 1.0), 0.02, mat("metalGrey", "#8d949c", 0.25), coll=c)
    block("dent_armTop", (0.9, 0.08, 0.08), (x0 + 0.5, 1.6, 2.0), 0.02, mat("metalGrey", "#8d949c", 0.25), coll=c)
    block("dent_lamp", (0.4, 0.25, 0.14), (x0 + 0.1, 1.5, 1.92), 0.05, mat("dentLamp", "#fff6d8", 0.3, emit=2.0), coll=c)
    block("dent_tray", (0.6, 0.4, 0.05), (x0 - 1.0, 0.9, 1.0), 0.02, mat("trim_#ffffff", "#ffffff", 0.5), coll=c)
    block("dent_trayPole", (0.06, 0.06, 1.0), (x0 - 1.0, 0.9, 0.5), 0.01, mat("metalGrey", "#8d949c", 0.25), coll=c)
    window("dent_win", x0 - 2.0, 3.0, 1.9)
    return c

# ---------------- secret-heavy: sink holes, weights, rabbit, bell, gift, swim ring, basement, grandpa's garden ----------------
def sink_hole(name, dirt="#7a5234", r=0.46):
    """broken ground round someone who sinks: a dark patch, cracks and a ring of clods; root at ground level, scale it"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    dk, dm = mat("holeDark", "#2a1d16", 0.95), mat(f"dirt_{dirt}", dirt, 0.95)
    block(f"{name}_dark", (r * 1.9, r * 1.6, 0.012), (0, 0, 0.012), 0.0, dk, root, c, segs=1)
    for k in range(9):  # cracks
        a = k / 9 * 2 * math.pi + 0.3; L = 0.5 + 0.25 * (k % 3)
        b = block(f"{name}_crack{k}", (L, 0.035, 0.008), (math.cos(a) * (r + L * 0.35), math.sin(a) * (r + L * 0.35), 0.012), 0.0, dk, root, c, segs=1)
        b.rotation_euler[2] = a + 0.25 * (-1) ** k
    for k in range(13):  # clods
        a = k / 13 * 2 * math.pi; s = 0.15 + 0.07 * ((k * 7) % 4) / 3
        b = block(f"{name}_clod{k}", (s, s * 0.9, s * 0.75), (math.cos(a) * r * 1.05, math.sin(a) * r * 0.92, s * 0.22), 0.03, dm, root, c)
        b.rotation_euler = (0.3 * (k % 3), 0.25 * (k % 4), a)
    return root

def weight_prop(name, label="1 LB"):
    """a cartoon iron weight ~0.3 m tall with its label facing -y; root at its base"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    iron = mat("iron", "#3a3f4a", 0.4)
    block(f"{name}_base", (0.4, 0.28, 0.14), (0, 0, 0.07), 0.03, iron, root, c)
    block(f"{name}_top", (0.32, 0.24, 0.14), (0, 0, 0.19), 0.03, iron, root, c)
    block(f"{name}_knob", (0.12, 0.1, 0.07), (0, 0, 0.29), 0.03, iron, root, c)
    cu = bpy.data.curves.new(f"{name}_txt", "FONT"); cu.body = label; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = 0.15; cu.extrude = 0.004
    o = bpy.data.objects.new(f"{name}_txt", cu); c.objects.link(o); o.parent = root
    o.location = (0, -0.15, 0.1); o.rotation_euler = (math.radians(90), 0, 0); o.data.materials.append(mat("ink_#ffffff", "#ffffff", 0.5))
    return root

def rabbit(name):
    """a blocky white rabbit facing -y, ~0.5 m to the ear tips"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    w, pk, ey = mat("rabbitFur", "#f7f5f0", 0.85), mat("rabbitPink", "#f4a3b4", 0.6), mat("catEye", "#2a2a1a", 0.2)
    block(f"{name}_body", (0.24, 0.26, 0.24), (0, 0.06, 0.13), 0.09, w, root, c)
    block(f"{name}_head", (0.22, 0.2, 0.19), (0, -0.04, 0.31), 0.07, w, root, c)
    block(f"{name}_nose", (0.045, 0.02, 0.035), (0, -0.145, 0.3), 0.01, pk, root, c)
    for sx in (-1, 1):
        block(f"{name}_ear{sx}", (0.06, 0.05, 0.22), (sx * 0.055, -0.02, 0.49), 0.02, w, root, c)
        block(f"{name}_earIn{sx}", (0.03, 0.01, 0.15), (sx * 0.055, -0.046, 0.49), 0.004, pk, root, c)
        block(f"{name}_eye{sx}", (0.035, 0.01, 0.045), (sx * 0.055, -0.143, 0.35), 0.01, ey, root, c)
        block(f"{name}_paw{sx}", (0.07, 0.1, 0.06), (sx * 0.07, -0.1, 0.03), 0.02, w, root, c)
    return root

def town_bell(name, x, y):
    """a brass bell hung between two posts; swing the empty `name` (pivot at the beam, z 2.75) about y; pull rope included"""
    c = col("Set"); wd, br = mat("wood", "#8a5a34", 0.6), mat("brass", "#f2c040", 0.25)
    for sx in (-1, 1):
        block(f"{name}_post{sx}", (0.18, 0.18, 2.9), (x + sx * 0.85, y, 1.45), 0.03, wd, coll=c)
    block(f"{name}_beam", (2.1, 0.22, 0.2), (x, y, 2.9), 0.03, wd, coll=c)
    block(f"{name}_roof", (2.4, 0.8, 0.14), (x, y, 3.08), 0.04, mat("roof_#a8453a", "#a8453a", 0.7), coll=c)
    root = empty(name, (x, y, 2.78), coll=c)
    for k, (w, z, h) in enumerate(((0.34, -0.16, 0.2), (0.5, -0.36, 0.28), (0.64, -0.54, 0.16), (0.74, -0.64, 0.08))):
        block(f"{name}_b{k}", (w, w, h), (0, 0, z), w * 0.3, br, root, c, segs=4)
    block(f"{name}_clap", (0.14, 0.14, 0.14), (0, 0, -0.74), 0.06, mat("iron", "#3a3f4a", 0.4), root, c)
    block(f"{name}_rope", (0.035, 0.035, 0.9), (0, 0, -1.2), 0.01, mat("rope", "#d9b77a", 0.8), root, c)
    return root

def gift(name, tag="LEO"):
    """a wrapped present ~0.45 m with a bow and a name tag on its +y side; root at its centre"""
    c = col("Props")
    root = empty(name, (0, -500, -60), coll=c)
    rb = mat("giftRibbon", "#f2cf4a", 0.4)
    block(f"{name}_box", (0.46, 0.36, 0.38), (0, 0, 0), 0.02, mat("giftPaper", "#3f9fd5", 0.45), root, c)
    block(f"{name}_r1", (0.08, 0.37, 0.39), (0, 0, 0), 0.01, rb, root, c)
    block(f"{name}_r2", (0.47, 0.37, 0.07), (0, 0, 0.04), 0.01, rb, root, c)
    for sx in (-1, 1):
        b = block(f"{name}_bow{sx}", (0.18, 0.09, 0.11), (sx * 0.1, 0, 0.24), 0.04, rb, root, c); b.rotation_euler[1] = -0.35 * sx
    block(f"{name}_tag", (0.3, 0.015, 0.13), (0, 0.195, -0.1), 0.005, mat("trim_#ffffff", "#ffffff", 0.5), root, c)
    cu = bpy.data.curves.new(f"{name}_txt", "FONT"); cu.body = tag; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = 0.12; cu.extrude = 0.002
    o = bpy.data.objects.new(f"{name}_txt", cu); c.objects.link(o); o.parent = root
    o.location = (0, 0.206, -0.1); o.rotation_euler = (math.radians(90), 0, math.radians(180)); o.data.materials.append(mat("ink_#c8302c", "#c8302c", 0.5))
    return root

def swim_ring(name):
    """a yellow-and-white rubber ring, worn round the waist; root at its centre"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c)
    for k in range(14):
        a = k / 14 * 2 * math.pi
        b = block(f"{name}_s{k}", (0.17, 0.24, 0.22), (0.5 * math.cos(a), 0.42 * math.sin(a), 0), 0.08,
                  mat("ringYellow", "#f2cf4a", 0.3) if k % 4 < 2 else mat("trim_#ffffff", "#ffffff", 0.5), root, c); b.rotation_euler[2] = a
    return root

def basement(x0):
    c = room("cellar", x0, 6, 5, 2.7, wall="#8d8a94", floor="#6f6a70")
    bpy.data.objects["cellar_lamp"].data.energy = 260
    for k in range(5):
        for j in range(3):
            block(f"cellar_brick{k}{j}", (0.7, 0.04, 0.22), (x0 - 2.3 + k * 1.15 + 0.3 * (j % 2), 2.4, 0.6 + j * 0.75), 0.02, mat("cellarBrick", "#a5a1ac", 0.9), coll=c)
    wd = mat("wood", "#8a5a34", 0.6)
    for j in range(2):
        block(f"cellar_shelf{j}", (2.0, 0.4, 0.06), (x0 - 1.7, 2.2, 1.0 + j * 0.7), 0.01, wd, coll=c)
        for k in range(5):
            block(f"cellar_jar{j}{k}", (0.2, 0.2, 0.28), (x0 - 2.45 + k * 0.38, 2.2, 1.17 + j * 0.7), 0.05, mat(f"jam{k % 3}", ["#d4302c", "#f39a2c", "#7a4ab0"][k % 3], 0.25), coll=c)
    block("cellar_hole", (1.0, 0.9, 0.04), (x0 + 0.5, 0.6, 2.69), 0.02, mat("glassSky", "#9fd2f5", 0.1, emit=0.6), coll=c)
    return c

def garden(x0, gy):
    """grandpa's garden on top of park(): hides the picnic, adds his house, fences, flower beds; the lawn spot is (x0, gy)"""
    from blocky import house, tree
    c = col("Set")
    for n in list(bpy.data.objects):
        if n.name.startswith(("park_blanket", "park_bstripe", "park_basket", "kite", "cake_")):
            n.hide_render = True
        elif n.name.startswith(("Trunk", "Leaf")):
            for (tx, ty) in ((4, 15), (-5, 16), (0, 19)):
                if n.name.startswith((f"Trunk{x0 + tx}_{ty}", f"Leaf{x0 + tx}_{ty}")): n.hide_render = True
    house(c, x0 - 0.5, gy + 8.5, 8, 5, 4.0, "#f4e3b0", "#a8453a", face=-1)
    fm = mat("fence", "#f4f1ea", 0.5)
    for sx in (-1, 1):
        for k in range(0 if sx < 0 else 4, 9):  # the right side stays open for the car
            block(f"gar_post{sx}{k}", (0.1, 0.16, 0.95), (x0 + sx * 4.4, gy - 1.5 + k * 0.85, 0.47), 0.03, fm, coll=c)
        for z in (0.35, 0.72):
            block(f"gar_rail{sx}{z}", (0.05, 7.2 if sx < 0 else 3.8, 0.08), (x0 + sx * 4.4, gy + (1.9 if sx < 0 else 3.6), z), 0.01, fm, coll=c)
    cols = ["#e2453c", "#f2cf4a", "#9a6ad5", "#f08ab8", "#ffffff"]
    for sx in (-1, 1):
        block(f"gar_bed{sx}", (2.6, 0.8, 0.12), (x0 - 0.5 + sx * 2.3, gy + 5.4, 0.05), 0.04, mat("soil", "#6a4a32", 0.95), coll=c)
        for k in range(7):
            x, y = x0 - 0.5 + sx * 2.3 - 1.1 + k * 0.36, gy + 5.4 + 0.15 * (-1) ** k
            block(f"gar_stem{sx}{k}", (0.04, 0.04, 0.4), (x, y, 0.28), 0.01, mat("stem", "#3f9a3c", 0.8), coll=c)
            block(f"gar_fl{sx}{k}", (0.22, 0.2, 0.2), (x, y, 0.5 + 0.06 * (k % 3)), 0.07, mat(f"gflower{k % 5}", cols[k % 5], 0.5), coll=c)
    for (x, y) in ((-6, -10), (3, -14), (8, -9), (-1, -18)):
        tree(c, x0 + x, gy + y, 1.1)
    return c

# ---------------- yawn-night: the sun with a face, stars, jail, boring book, coffee, clothespin, high chair, ice, buckets ----------------
def sun_face(name="SunBall"):
    """a big blocky sun (8 m) facing -y; swap its face with blocky.face_mat on f"{name}_face"; the body material is sunBody"""
    from blocky import face_mat
    c = col("Props"); root = empty(name, coll=c)
    m = mat("sunBody", "#ffd23a", 0.6, emit=1.0)
    parts = [block(f"{name}_body", (8, 2, 8), (0, 0, 0), 1.6, m, root, c, segs=5)]
    for k in range(8):
        a = k / 8 * 2 * math.pi
        r = block(f"{name}_ray{k}", (1.3, 0.8, 2.2), (6.0 * math.sin(a), 0.2, 6.0 * math.cos(a)), 0.3, m, root, c); r.rotation_euler[1] = a; parts.append(r)
    me = bpy.data.meshes.new(f"{name}_faceM")
    me.from_pydata([(-3.4, -1.1, -3.4), (3.4, -1.1, -3.4), (3.4, -1.1, 3.4), (-3.4, -1.1, 3.4)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for l, (a, b) in zip(uv.data, ((1, 0), (0, 0), (0, 1), (1, 1))): l.uv = (a, b)
    f = bpy.data.objects.new(f"{name}_face", me); c.objects.link(f); f.parent = root
    me.materials.append(face_mat("smile", "sun")); parts.append(f)
    for p in parts: p.visible_shadow = False
    return root

def stars(name="Stars", n=90):
    """a dome of little square stars in front of +y, 75 m out; put the root at the camera"""
    c = col("Props"); root = empty(name, coll=c); m = mat("starGlow", "#fff6d0", 0.5, emit=3.0)
    for k in range(n):
        h = lambda j: (math.sin(k * 127.1 + j * 311.7) * 43758.5453) % 1.0
        az, el = math.radians(-38 + 76 * h(1)), math.radians(9 + 48 * h(2)); s = 0.18 + 0.32 * h(3) ** 2
        b = block(f"{name}{k}", (s, s, s), (75 * math.sin(az) * math.cos(el), 75 * math.cos(az) * math.cos(el), 75 * math.sin(el)), 0, m, root, c)
        b.rotation_euler = (0.6, 0.78, az); b.visible_shadow = False
    return root

def book(name, title="GRAVEL"):
    """a fat grey book, 0.5 x 0.62 m, cover toward -y; root at its centre"""
    c = col("Props"); root = empty(name, coll=c)
    block(f"{name}_cover", (0.5, 0.04, 0.62), (0, -0.07, 0), 0.015, mat("bookGrey", "#8b8d90", 0.8), root, c)
    block(f"{name}_back", (0.5, 0.04, 0.62), (0, 0.07, 0), 0.015, mat("bookGrey", "#8b8d90", 0.8), root, c)
    block(f"{name}_spine", (0.04, 0.17, 0.62), (-0.24, 0, 0), 0.015, mat("bookSpine", "#6f7174", 0.8), root, c)
    block(f"{name}_pages", (0.45, 0.11, 0.57), (0.01, 0, 0), 0.01, mat("paper", "#f7f3e4", 0.8), root, c)
    block(f"{name}_label", (0.42, 0.02, 0.17), (0, -0.09, 0.14), 0.01, mat("paper", "#f7f3e4", 0.8), root, c)
    for txt, z, sz in ((title, 0.14, 0.105), ("VOLUME 1", -0.08, 0.06), ("(OF 90)", -0.17, 0.05)):
        cu = bpy.data.curves.new(f"{name}_t{z}", "FONT"); cu.body = txt; cu.align_x = cu.align_y = "CENTER"; cu.size = sz; cu.extrude = 0.003
        o = bpy.data.objects.new(f"{name}_t{z}", cu); c.objects.link(o); o.parent = root
        o.location = (0, -0.105 if z > 0 else -0.095, z); o.rotation_euler = (math.radians(90), 0, 0)
        cu.materials.append(mat("ink_#1d1a22", "#1d1a22", 0.5))
    return root

def jail(x0, y0):
    """a one-cell town jail whose barred front is at y0 (faces -y); the empty JailBars hinges the bars at the left; book shelf top z 1.0"""
    c = col("Set"); st, dk = mat("jailStone", "#9a9ca6", 0.9), mat("jailDark", "#5a5d6a", 0.9)
    block("jail_floor", (3.6, 3, 0.12), (x0, y0 + 1.5, 0.06), 0, dk, coll=c)
    block("jail_back", (3.6, 0.2, 3.2), (x0, y0 + 3.0, 1.6), 0, dk, coll=c)
    for sx in (-1, 1):
        block(f"jail_side{sx}", (0.2, 3, 3.2), (x0 + sx * 1.8, y0 + 1.5, 1.6), 0, dk, coll=c)
        block(f"jail_front{sx}", (0.8, 0.3, 3.2), (x0 + sx * 1.6, y0, 1.6), 0.04, st, coll=c)
    block("jail_top", (4.2, 3.4, 0.9), (x0, y0 + 1.45, 3.35), 0.05, st, coll=c)
    for k in range(5): block(f"jail_cren{k}", (0.5, 0.4, 0.4), (x0 - 1.8 + k * 0.9, y0 - 0.05, 3.95), 0.03, st, coll=c)
    block("jail_shelf", (0.8, 0.6, 0.9), (x0, y0 + 1.1, 0.56), 0.03, mat("wood", "#8a5a34", 0.6), coll=c)
    b = empty("JailBars", (x0 - 1.2, y0 - 0.02, 0), coll=c); mt = mat("barMetal", "#3c3f48", 0.3)
    for k in range(7): block(f"jail_bar{k}", (0.07, 0.07, 2.7), (0.12 + k * 0.36, 0, 1.45), 0.02, mt, b, c)
    for z in (0.25, 2.72): block(f"jail_rail{z}", (2.4, 0.09, 0.09), (1.2, 0, z), 0.02, mt, b, c)
    L = bpy.data.lights.new("jail_light", "POINT"); L.energy = 45; L.color = srgb("#ffe2a8"); L.shadow_soft_size = 0.3
    if hasattr(L, "use_custom_distance"): L.use_custom_distance = True; L.cutoff_distance = 8
    o = bpy.data.objects.new("jail_light", L); c.objects.link(o); o.location = (x0, y0 + 0.7, 2.6)

def coffee(name):
    """a mug of coffee ~0.2 m tall; root at its base"""
    c = col("Props"); r = empty(name, coll=c)
    block(f"{name}_mug", (0.17, 0.17, 0.2), (0, 0, 0.1), 0.04, mat("mugWhite", "#ffffff", 0.3), r, c)
    block(f"{name}_cof", (0.13, 0.13, 0.02), (0, 0, 0.2), 0.02, mat("coffeeBrown", "#4a2a16", 0.2), r, c)
    block(f"{name}_han", (0.06, 0.04, 0.1), (0.11, 0, 0.1), 0.015, mat("mugWhite", "#ffffff", 0.3), r, c)
    return r

def clothespin(name):
    """a wooden clothespin biting a mouth: long axis x -> points toward -y; root at the jaws"""
    c = col("Props"); r = empty(name, coll=c); w = mat("pinWood", "#e0b070", 0.6)
    for s in (-1, 1):
        b = block(f"{name}_leg{s}", (0.075, 0.26, 0.032), (0, -0.12, s * 0.034), 0.01, w, r, c); b.rotation_euler[0] = -s * 0.12
    block(f"{name}_spring", (0.095, 0.035, 0.085), (0, -0.09, 0), 0.012, mat("metalGrey", "#8d949c", 0.25), r, c)
    return r

def high_chair(name, x, y):
    """a baby's high chair facing -y, seat z 0.75, tray z 0.92"""
    c = col("Set"); w = mat("chairMint", "#7fd0c0", 0.5)
    block(f"{name}_seat", (0.5, 0.45, 0.08), (x, y, 0.71), 0.02, w, coll=c)
    block(f"{name}_back", (0.5, 0.07, 0.62), (x, y + 0.24, 1.0), 0.04, w, coll=c)
    block(f"{name}_tray", (0.66, 0.3, 0.05), (x, y - 0.36, 0.9), 0.02, mat("trim_#ffffff", "#ffffff", 0.5), coll=c)
    for sx in (-1, 1):
        for sy in (-1, 1): block(f"{name}_leg{sx}{sy}", (0.06, 0.06, 0.72), (x + sx * 0.23, y + sy * 0.2, 0.35), 0.01, w, coll=c)
        block(f"{name}_arm{sx}", (0.05, 0.5, 0.05), (x + sx * 0.27, y - 0.1, 0.9), 0.01, w, coll=c)

def ice_block(name, size=(0.95, 0.95, 1.0)):
    """a see-through block of ice; root at its base"""
    c = col("Props"); r = empty(name, coll=c); m = mat("iceClear", "#a8dcff", 0.08, spec=0.9)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.42
    if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"
    b = block(f"{name}_b", size, (0, 0, size[2] / 2), 0.07, m, r, c); b.visible_shadow = False
    for k in range(5): block(f"{name}_ic{k}", (0.07, 0.07, 0.22 + 0.1 * (k % 3)), (-0.4 + 0.2 * k, -size[1] / 2 - 0.03, -0.1), 0.03, mat("icicle", "#d8f1ff", 0.1), r, c)
    return r

def bucket(name):
    """a tin bucket, opening up (+z); root at its middle"""
    c = col("Props"); r = empty(name, coll=c)
    block(f"{name}_b", (0.36, 0.36, 0.36), (0, 0, 0), 0.04, mat("tinBlue", "#4a7fc0", 0.3), r, c)
    block(f"{name}_w", (0.3, 0.3, 0.02), (0, 0, 0.18), 0.01, mat("waterBlue", "#7cc8f4", 0.1), r, c)
    return r

# ---------------- name-turns: goat, pumpkin, snail, honey jar, giant hammer, star man, tutu, cape, hand mirror ----------------
def face_plate(name, size, loc, parent, c, key="prop"):
    """a swappable blocky.face_mat face on a plane facing -y; swap with obj.data.materials[0] = face_mat(expr, key)"""
    from blocky import face_mat
    h = size / 2; me = bpy.data.meshes.new(f"{name}M")
    me.from_pydata([(-h, 0, -h), (h, 0, -h), (h, 0, h), (-h, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for l, (a, b) in zip(uv.data, ((1, 0), (0, 0), (0, 1), (1, 1))): l.uv = (a, b)
    f = bpy.data.objects.new(name, me); c.objects.link(f); f.parent = parent; f.location = loc
    me.materials.append(face_mat("smile", key)); f.visible_shadow = False
    return f

def pumpkin(name, face=False, loc=(0, -500, -60), s=1.0):
    """a blocky ribbed pumpkin ~0.6 m wide, root at its CENTRE (so it can roll); face=True adds f"{name}_face" toward -y"""
    c = col("Props"); root = empty(name, loc, coll=c); root.scale = (s, s, s)
    a, b = mat("pumpkinA", "#f0801e", 0.5), mat("pumpkinB", "#d9661a", 0.55)
    for k, x in enumerate((-0.22, -0.11, 0.0, 0.11, 0.22)):
        d = (0.4, 0.54, 0.6, 0.54, 0.4)[k]
        block(f"{name}_rib{k}", (0.17, d, (0.4, 0.5, 0.53, 0.5, 0.4)[k]), (x, 0, 0), 0.075, b if k % 2 else a, root, c, segs=4)
    block(f"{name}_stem", (0.1, 0.1, 0.18), (0.01, 0, 0.32), 0.03, mat("stem", "#3f9a3c", 0.8), root, c).rotation_euler[1] = 0.25
    block(f"{name}_leaf", (0.2, 0.14, 0.03), (0.13, -0.02, 0.28), 0.012, mat("leaf", "#3f9a3c", 0.8), root, c).rotation_euler[1] = 0.3
    if face: face_plate(f"{name}_face", 0.44, (0, -0.306, 0.0), root, c)
    return root

def goat(name):
    """grandpa as a goat: white fur, green striped jumper, horns, moustache and beard. Faces -y, ~1.15 m to the horns, root on
    the ground. Pivots: f"{name}_neck" (nod x, turn z), f"{name}_jaw" (open x), f"{name}_l0..3" (legs, swing x), f"{name}_tongue" (scale)"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c)
    fur, horn, ink = mat("goatFur", "#eceae4", 0.85), mat("goatHorn", "#8a7a66", 0.6), mat("catEye", "#2a2a1a", 0.2)
    block(f"{name}_body", (0.46, 0.86, 0.44), (0, 0.06, 0.64), 0.13, fur, root, c, segs=4)
    block(f"{name}_jump", (0.49, 0.66, 0.47), (0, -0.09, 0.645), 0.13, mat("shirt_#4f8a6a", "#4f8a6a", 0.5), root, c, segs=4)
    for k in (-0.26, 0.06): block(f"{name}_str{k}", (0.505, 0.08, 0.485), (0, k, 0.645), 0.13, mat("acc_#f2dfb0", "#f2dfb0", 0.5), root, c, segs=4)
    block(f"{name}_tail", (0.1, 0.16, 0.1), (0, 0.52, 0.8), 0.04, fur, root, c).rotation_euler[0] = 0.7
    for k, (dx, dy) in enumerate(((-0.15, -0.24), (0.15, -0.24), (-0.15, 0.36), (0.15, 0.36))):
        l = empty(f"{name}_l{k}", (dx, dy, 0.48), root, c)
        block(f"{name}_leg{k}", (0.13, 0.13, 0.42), (0, 0, -0.2), 0.035, fur, l, c); block(f"{name}_hoof{k}", (0.15, 0.16, 0.1), (0, -0.01, -0.43), 0.03, horn, l, c)
    n = empty(f"{name}_neck", (0, -0.34, 0.78), root, c)
    block(f"{name}_nk", (0.24, 0.24, 0.36), (0, -0.04, 0.1), 0.07, fur, n, c)
    block(f"{name}_head", (0.36, 0.34, 0.34), (0, -0.12, 0.36), 0.1, fur, n, c, segs=4)
    block(f"{name}_snout", (0.25, 0.22, 0.15), (0, -0.36, 0.32), 0.05, mat("goatSnout", "#f3d9c4", 0.7), n, c)
    block(f"{name}_nose", (0.11, 0.04, 0.05), (0, -0.47, 0.37), 0.015, mat("dogNose", "#1d1a1a", 0.3), n, c)
    j = empty(f"{name}_jaw", (0, -0.24, 0.25), n, c)
    block(f"{name}_jawB", (0.21, 0.2, 0.06), (0, -0.1, -0.01), 0.02, mat("goatSnout", "#f3d9c4", 0.7), j, c)
    block(f"{name}_beard", (0.12, 0.08, 0.2), (0, -0.1, -0.13), 0.03, fur, j, c)
    tg = empty(f"{name}_tongue", (0, -0.12, 0.03), j, c); block(f"{name}_tng", (0.11, 0.34, 0.03), (0, -0.17, 0), 0.012, mat("tonguePink", "#ee7f92", 0.4), tg, c)
    for sx in (-1, 1):
        m = block(f"{name}_mo{sx}", (0.15, 0.05, 0.06), (sx * 0.075, -0.475, 0.315), 0.02, mat("hair_#eceae4", "#ffffff", 0.6), n, c); m.rotation_euler[1] = 0.35 * sx
        e = block(f"{name}_ear{sx}", (0.2, 0.06, 0.1), (sx * 0.26, -0.05, 0.4), 0.03, fur, n, c); e.rotation_euler[1] = 0.35 * sx
        h = block(f"{name}_horn{sx}", (0.08, 0.1, 0.26), (sx * 0.1, -0.02, 0.6), 0.03, horn, n, c); h.rotation_euler[0] = -0.45
        block(f"{name}_ew{sx}", (0.12, 0.03, 0.14), (sx * 0.095, -0.29, 0.44), 0.02, mat("trim_#ffffff", "#ffffff", 0.5), n, c)
        block(f"{name}_eye{sx}", (0.06, 0.03, 0.08), (sx * 0.085, -0.305, 0.435), 0.012, ink, n, c)
        b = block(f"{name}_brow{sx}", (0.13, 0.03, 0.035), (sx * 0.09, -0.295, 0.53), 0.01, mat("goatBrow", "#b5ae9e", 0.7), n, c); b.rotation_euler[1] = -0.25 * sx
    return root

def snail(name, colour="#e2453c", num="1"):
    """a racing snail ~0.9 m long facing -y with a shirt-coloured shell and a sweatband; root on the ground"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c); sk = mat("snailSkin", "#e8c48f", 0.5); sh = mat(f"snail_{colour}", colour, 0.4)
    block(f"{name}_foot", (0.3, 0.95, 0.14), (0, 0, 0.07), 0.06, sk, root, c); block(f"{name}_nk", (0.24, 0.22, 0.42), (0, -0.36, 0.26), 0.08, sk, root, c)
    block(f"{name}_hd", (0.34, 0.3, 0.28), (0, -0.4, 0.52), 0.1, sk, root, c, segs=4); block(f"{name}_band", (0.36, 0.32, 0.06), (0, -0.4, 0.61), 0.02, sh, root, c)
    for k, (s, x) in enumerate(((0.6, 0), (0.42, 0.0), (0.22, 0.0))): block(f"{name}_sh{k}", (0.32 + 0.06 * k, s, s), (0, 0.12, 0.4), 0.14 * s / 0.6, sh if k % 2 == 0 else mat("trim_#ffffff", "#ffffff", 0.5), root, c, segs=4)
    for sx in (-1, 1): block(f"{name}_st{sx}", (0.05, 0.05, 0.24), (sx * 0.1, -0.4, 0.74), 0.015, sk, root, c); block(f"{name}_ball{sx}", (0.1, 0.1, 0.1), (sx * 0.1, -0.4, 0.87), 0.04, mat("trim_#ffffff", "#ffffff", 0.5), root, c); block(f"{name}_pu{sx}", (0.05, 0.03, 0.06), (sx * 0.1, -0.45, 0.87), 0.012, mat("catEye", "#2a2a1a", 0.2), root, c)
    face_plate(f"{name}_face", 0.3, (0, -0.556, 0.47), root, c)
    return root

def honey_jar(name):
    """a 0.5 m jar of honey with a face and mum's hair on the lid; root at its base"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c); hr = mat("hair_#7a4a2a", "#7a4a2a", 0.6)
    block(f"{name}_body", (0.38, 0.36, 0.42), (0, 0, 0.21), 0.09, mat("honey", "#f2a81e", 0.12, spec=0.8), root, c, segs=4)
    block(f"{name}_lid", (0.36, 0.34, 0.08), (0, 0, 0.45), 0.02, mat("shirt_#5dbf8a", "#5dbf8a", 0.5), root, c)
    block(f"{name}_h0", (0.42, 0.4, 0.1), (0, 0.01, 0.52), 0.04, hr, root, c); block(f"{name}_h1", (0.42, 0.12, 0.4), (0, 0.2, 0.32), 0.04, hr, root, c)
    for sx in (-1, 1): block(f"{name}_h{sx}s", (0.07, 0.3, 0.36), (sx * 0.22, 0.07, 0.34), 0.03, hr, root, c)
    face_plate(f"{name}_face", 0.3, (0, -0.186, 0.23), root, c)
    return root

def giant_hammer(name, x, y, z=2.25, L=3.0):
    """a fairground mallet on a post: rotate the empty `name` about y by +angle to raise it; the head hangs at x - L"""
    c = col("Props"); st = col("Set"); blue = mat("hamBlue", "#3f6fb5", 0.5)
    for sy in (-1, 1): block(f"{name}_post{sy}", (0.4, 0.22, z + 0.3), (x, y + sy * 0.32, (z + 0.3) / 2), 0.05, blue, coll=st)
    block(f"{name}_foot", (1.5, 1.5, 0.22), (x, y, 0.11), 0.05, blue, coll=st)
    root = empty(name, (x, y, z), coll=c); red, yel = mat("hamRed", "#d4302c", 0.35), mat("hamYel", "#f2cf4a", 0.4)
    block(f"{name}_handle", (L + 0.5, 0.24, 0.24), (-L / 2 + 0.2, 0, 0), 0.05, mat("wood", "#8a5a34", 0.6), root, c)
    block(f"{name}_head", (1.15, 1.15, 1.2), (-L, 0, 0), 0.16, red, root, c, segs=4)
    for s in (-1, 1): block(f"{name}_ring{s}", (1.25, 1.25, 0.26), (-L, 0, s * 0.6), 0.1, yel, root, c, segs=4)
    return root

def star_man(name):
    """a glowing star ~2 m wide with a face and a mailman's cap; root at its centre, faces -y"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c); m = mat("starMan", "#ffd84a", 0.5, emit=1.3)
    for k in range(5):
        a = k / 5 * 2 * math.pi; b = block(f"{name}_p{k}", (0.62, 0.4, 0.95), (0.72 * math.sin(a), 0.1, 0.72 * math.cos(a)), 0.18, m, root, c, segs=4); b.rotation_euler[1] = a
    block(f"{name}_mid", (1.25, 0.5, 1.2), (0, 0, 0), 0.3, m, root, c, segs=5)
    cp = mat("cap_#2f4f9a", "#2f4f9a", 0.5); block(f"{name}_cap", (0.9, 0.6, 0.34), (0, 0, 0.92), 0.12, cp, root, c); block(f"{name}_brim", (0.8, 0.4, 0.07), (0, -0.4, 0.78), 0.03, cp, root, c)
    face_plate(f"{name}_face", 1.05, (0, -0.262, 0.02), root, c)
    return root

def tutu(name):
    """a pink ballet skirt; root at the waist centre"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c); pk = [mat("tutuA", "#f7a6c9", 0.7), mat("tutuB", "#ffd3e4", 0.7)]
    for k in range(14):
        a = k / 14 * 2 * math.pi; b = block(f"{name}{k}", (0.3, 0.5, 0.05), (0.46 * math.sin(a), -0.4 * math.cos(a), 0.0 + 0.03 * (k % 2)), 0.02, pk[k % 2], root, c); b.rotation_euler = (0.18, 0, a)
    block(f"{name}_w", (0.68, 0.4, 0.14), (0, 0, 0.07), 0.04, pk[0], root, c)
    return root

def cape(name, colour="#d4302c"):
    """a hero's cape hanging behind a figure; root at the shoulders (z 1.42 on an adult), hangs along -z at local +y"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c); m = mat(f"cape_{colour}", colour, 0.7)
    for k in range(4): block(f"{name}{k}", (0.66 + 0.1 * k, 0.05, 0.34), (0, 0.2 + 0.09 * k, -0.14 - 0.27 * k), 0.02, m, root, c).rotation_euler[0] = 0.32
    block(f"{name}_col", (0.68, 0.38, 0.1), (0, 0.0, 0.02), 0.03, m, root, c)
    return root

def hand_mirror(name, colour="#9a6ad5"):
    """a hand mirror, glass toward +y (its back toward the camera when the holder faces it); root at the grip"""
    c = col("Props"); root = empty(name, (0, -500, -60), coll=c); m = mat(f"mir_{colour}", colour, 0.4)
    block(f"{name}_h", (0.06, 0.05, 0.24), (0, 0, 0.0), 0.02, m, root, c); block(f"{name}_f", (0.36, 0.05, 0.42), (0, 0, 0.3), 0.12, m, root, c, segs=4)
    block(f"{name}_g", (0.28, 0.075, 0.34), (0, 0, 0.3), 0.03, mat("mirGlass", "#cfeefc", 0.08, emit=0.25), root, c, segs=4)
    return root
