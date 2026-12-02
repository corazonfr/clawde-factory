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
