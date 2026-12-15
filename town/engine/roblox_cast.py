# Import Roblox Studio "Export Selection" OBJ files of R6 avatars and rig them for the town engine, so stories can pose
# them exactly like blocky.character(): pivots {name}_hipL/R, {name}_shoulderL/R, {name}_neck under a root empty at the
# feet, and a swappable face ({name}_face, blocky.face_mat expressions) curved onto the classic head.
#
# Studio side (done once): characters stand in a row along +X, 10 studs apart, facing -Z, with their face decals
# removed, and cast.json lists them in that order. Usage inside Blender:
#   import roblox_cast as RC
#   cast = RC.load("D:/clawde-factory/town/assets/roblox/cast", names=["Hero", "Sis"])   # dict name -> handles
#   B.pose(cast["Hero"], arms=(20, -20)); B.set_expr(cast["Hero"], "shock")
import bpy, json, math, os, re
from mathutils import Matrix, Vector
import blocky as B

K = 0.38            # metres per stud: an R6 avatar comes out ~1.94 m tall like the engine's adults
SLOT = 10.0         # studs between characters in the Studio lineup
SKIP = ("baseplate", "spawnlocation", "terrain", "catalogresults")


def _bake(o, M):
    """bake the object's transform and then M into its mesh, leaving the object at identity"""
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.data.transform(M)


def _bbox(objs):
    pts = [v.co for o in objs for v in o.data.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def _center(o):
    mn, mx = _bbox([o])
    return (mn + mx) / 2


def _shift(o, d):
    o.data.transform(Matrix.Translation(-d))


def _fix_materials(objs):
    for o in objs:
        for m in o.data.materials:
            if not m or not m.use_nodes:
                continue
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    n.interpolation = "Linear"
            b = m.node_tree.nodes.get("Principled BSDF")
            if b:
                b.inputs["Roughness"].default_value = 0.55
                if "Specular IOR Level" in b.inputs:
                    b.inputs["Specular IOR Level"].default_value = 0.35
            if hasattr(m, "surface_render_method"):
                m.surface_render_method = "DITHERED"


def _face_strip(name, head, skin, coll):
    """a curved strip hugging the front of the classic cylinder head; the face texture is transparent except features"""
    mn, mx = _bbox([head])
    c = (mn + mx) / 2
    r = (c.y - mn.y) + 0.004
    h = mx.z - mn.z
    z0, z1 = mn.z + 0.14 * h, mn.z + 0.88 * h
    me = bpy.data.meshes.new(f"{name}_faceM")
    n = 16
    span = math.radians(62)
    verts, faces, uvs = [], [], []
    for i in range(n + 1):
        a = -span + 2 * span * i / n
        x, y = c.x + r * math.sin(a), c.y - r * math.cos(a)
        verts += [(x, y, z0), (x, y, z1)]
    for i in range(n):
        faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            i, top = divmod(vi, 2)
            uv.data[li].uv = (i / n, float(top))
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(f"{name}_face", me)
    coll.objects.link(o)
    o.data.materials.append(B.face_mat("smile", skin))
    o.visible_shadow = False
    return o


def _rig(name, body, accs, skin, coll, line):
    """body: the 6 R6 part meshes (already in metres, facing -Y); accs: accessory meshes. Returns blocky-style handles."""
    zs = sorted(body, key=lambda o: _center(o).z)
    legs, mid, head = zs[:2], zs[2:5], zs[5]
    cx = sum(_center(o).x for o in mid) / 3
    torso = min(mid, key=lambda o: abs(_center(o).x - cx))
    arms = [o for o in mid if o is not torso]
    tmn, tmx = _bbox([torso])
    feet = _bbox(legs)[0].z
    base = Vector(((tmn.x + tmx.x) / 2, (tmn.y + tmx.y) / 2, feet))
    for o in body + accs:
        _shift(o, base)
    tmn, tmx = _bbox([torso])
    root = B.empty(name, coll=coll)
    out = {"root": root, "arms": [], "legs": [], "skin": skin, "name": name}
    # hips at the top centre of each leg; left is +X (the character faces -Y)
    for side in ("L", "R"):
        leg = max(legs, key=lambda o: _center(o).x) if side == "L" else min(legs, key=lambda o: _center(o).x)
        lmn, lmx = _bbox([leg])
        p = Vector(((lmn.x + lmx.x) / 2, 0, lmx.z))
        hip = B.empty(f"{name}_hip{side}", p, parent=root, coll=coll)
        _shift(leg, p); leg.parent = hip; leg.name = f"{name}_leg{side}"
        out["legs"].append(hip)
    # shoulders at the torso edge, half a stud below the top (the R6 shoulder joint)
    for side in ("L", "R"):
        arm = max(arms, key=lambda o: _center(o).x) if side == "L" else min(arms, key=lambda o: _center(o).x)
        amn, amx = _bbox([arm])
        ex = tmx.x if side == "L" else tmn.x
        p = Vector((ex, 0, amx.z - 0.5 * K))
        sh = B.empty(f"{name}_shoulder{side}", p, parent=root, coll=coll)
        _shift(arm, p); arm.parent = sh; arm.name = f"{name}_arm{side}"
        out["arms"].append(sh)
    torso.parent = root; torso.name = f"{name}_torso"
    # neck at the top of the torso; head, face and head-level accessories ride on it
    p = Vector((0, 0, tmx.z))
    neck = B.empty(f"{name}_neck", p, parent=root, coll=coll)
    out["neck"] = neck
    face = _face_strip(name, head, skin, coll)
    for o in [head, face]:
        _shift(o, p); o.parent = neck
    head.name = f"{name}_head"
    for k, o in enumerate(accs):
        o.name = f"{name}_acc{k}"
        if _center(o).z + p.z * 0 > tmx.z - 0.15 * K:   # hair, hats, scarves around the head follow the head
            _shift(o, p); o.parent = neck
        else:
            o.parent = root
    out["face"] = face
    for o in body + accs:
        o.visible_shadow = True
        if line:
            B.outline(o, 0.012)
    return out


def load(cast_dir, names=None, coll_name="Cast", line=False, spacing=1.4):
    """import cast_dir/cast.obj with cast_dir/cast.json; keep only `names` (default all). Characters stand in a row
    along +X, `spacing` m apart, until a story moves them. Kids (cast.json "kid": true) get the engine's 0.78 scale."""
    meta = json.load(open(os.path.join(cast_dir, "cast.json"), encoding="utf-8"))
    order = [c["name"] for c in meta["cast"]]
    coll = B.col(coll_name)
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=os.path.join(cast_dir, meta.get("obj", "cast.obj")), use_split_groups=True, use_split_objects=True)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    keep, drop = {n: ([], []) for n in order}, []
    for o in new:
        if o.type != "MESH" or not len(o.data.vertices) or any(o.name.lower().startswith(s) for s in SKIP):
            drop.append(o); continue
        _bake(o, Matrix.Identity(4))
        x = _center(o).x                      # Roblox X survives the importer's Y-up -> Z-up conversion
        i = int(round(x / SLOT - meta.get("x0", 0) / SLOT))
        if not 0 <= i < len(order) or abs(x - (meta.get("x0", 0) + i * SLOT)) > SLOT * 0.45:
            drop.append(o); continue
        keep[order[i]][1 if o.name.lower().startswith("handle") else 0].append(o)
    for o in drop:
        bpy.data.objects.remove(o, do_unlink=True)
    M = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(K, 4)   # face -Y like the engine, studs -> metres
    cast = {}
    for k, c in enumerate(meta["cast"]):
        n = c["name"]
        body, accs = keep[n]
        if names and n not in names:
            for o in body + accs:
                bpy.data.objects.remove(o, do_unlink=True)
            continue
        if len(body) != 6:
            print(f"roblox_cast: {n} has {len(body)} body parts, expected 6; skipped")
            for o in body + accs:
                bpy.data.objects.remove(o, do_unlink=True)
            continue
        for o in body + accs:
            _bake(o, M)
        _fix_materials(body + accs)
        h = _rig(n, body, accs, c.get("skin", "#f3c9a3"), coll, line)
        s = 0.78 if c.get("kid") else 1.0
        h["root"].scale = (s, s, s)
        h["root"].location = (len(cast) * spacing, 0, 0)
        cast[n] = h
    return cast


def _sock(socks, ident):
    return next(x for x in socks if x.identifier == ident)


def _fx_material(m, key):
    """copy m and splice colour mixers between its texture and the BSDF: W (to white), G (to green), S (to stone)"""
    nm = f"{m.name}__{key}"
    if nm in bpy.data.materials:
        return bpy.data.materials[nm]
    c = m.copy(); c.name = nm
    nt = c.node_tree
    b = nt.nodes.get("Principled BSDF")
    if not b:
        return c
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    prev = src
    for tag, col in (("W", (0.93, 0.93, 0.95, 1)), ("G", (0.18, 0.75, 0.12, 1)), ("S", (0.55, 0.56, 0.58, 1))):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.name = tag; mx.blend_type = "MIX"
        _sock(mx.inputs, "Factor_Float").default_value = 0.0
        if prev is not None:
            nt.links.new(prev, _sock(mx.inputs, "A_Color"))
        else:
            _sock(mx.inputs, "A_Color").default_value = b.inputs["Base Color"].default_value
        _sock(mx.inputs, "B_Color").default_value = col
        prev = _sock(mx.outputs, "Result_Color")
    nt.links.new(prev, b.inputs["Base Color"])
    return c


def _fx_objects(name, hair_only):
    o = bpy.data.objects
    if hair_only:
        return [x for x in o if x.name.startswith(f"{name}_acc") and x.parent and x.parent.name == f"{name}_neck"]
    return [x for x in o if x.type == "MESH" and (x.name.startswith(f"{name}_") or x.name == name) and not x.name.endswith("_face")]


def _set_fx(objs, key, tag, v):
    for ob in objs:
        for i, m in enumerate(ob.data.materials):
            if not m or not m.use_nodes or m.name == "Outline":
                continue
            if not m.name.endswith(f"__{key}"):
                m = _fx_material(m, key); ob.data.materials[i] = m
            n = m.node_tree.nodes.get(tag)
            if n:
                _sock(n.inputs, "Factor_Float").default_value = v


def hair(h, white=0.0, green=0.0):
    """tint a character's head accessories (hair, hats, glasses, moustache) toward white and/or green, 0..1"""
    objs = _fx_objects(h["name"], True)
    _set_fx(objs, f"hair{h['name']}", "W", white)
    _set_fx(objs, f"hair{h['name']}", "G", green)


def stone(h, k=0.0):
    """turn a whole character toward grey stone, 0..1 (the hair keeps its own tint on top)"""
    objs = [x for x in _fx_objects(h["name"], False) if not x.name.startswith(f"{h['name']}_acc")]
    _set_fx(objs, f"body{h['name']}", "S", k)
    _set_fx(_fx_objects(h["name"], True), f"hair{h['name']}", "S", k)


def handles(name):
    """rebuild the handle dict for an already-imported character (after a Blender reconnect)"""
    o = bpy.data.objects
    return {"root": o[name], "neck": o[f"{name}_neck"], "arms": [o[f"{name}_shoulderL"], o[f"{name}_shoulderR"]],
            "legs": [o[f"{name}_hipL"], o[f"{name}_hipR"]], "face": o[f"{name}_face"], "name": name,
            "skin": o[f"{name}_face"].data.materials[0].name.split("_")[-1]}
