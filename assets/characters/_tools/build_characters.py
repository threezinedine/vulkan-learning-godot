"""Dựng 16 nhân vật của game học Vulkan trong Blender, theo design doc
design-docs/thiet-ke-2d-asset-game-hoc-vulkan.pptx (bản 2).

Chạy (mỗi nhân vật một tiến trình Blender):
    blender -b --factory-startup -P assets/characters/_tools/build_characters.py -- chr_buffalo   (hoặc tên gốc nv_trau)
    blender -b --factory-startup -P assets/characters/_tools/build_characters.py -- all

Quy tắc lấy từ slide "Quy tắc dựng 3D và animation":
  * 1 đơn vị = 1 m, trục Y lên (glTF), mặt trước nhìn về -Z của Godot
    (trong Blender: nhân vật nhìn về +Y, bên phải nhân vật là +X).
  * Gốc toạ độ ở sàn, giữa hai chân.
  * Rig mảnh cứng: mỗi mảnh là 1 mesh riêng gắn vào đúng 1 khớp, không skin.
  * Vật liệu phẳng, chỉ có màu nền (bóng và viền do shader toon trong Godot).
  * Animation khoá 12 hình/giây, vòng lặp bắt đầu và kết thúc ở tư thế gốc.
  * Trong script dùng tên gốc (nv_<ten>, mảnh nv_<ten>_<manh>); trước khi xuất mọi tên được đổi
    sang tiếng Anh theo _shared_tools/naming.py: chr_<animal>.glb, chr_<animal>_<part>, _R = bên phải.
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(OUT_ROOT, "..", "_shared_tools"))
import naming  # noqa: E402  tên tiếng Anh cho mọi thứ xuất ra

FPS = 24
STEP = 2  # 1 key mỗi 2 frame ở 24 fps = 12 hình/giây, nội suy CONSTANT
TAU = 2 * math.pi
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SIDES = (("R", 1), ("L", -1))  # bên phải nhân vật là +X

# ---------------------------------------------------------------- bảng màu
PAL = dict(
    ink="2B2D42", office="7A4E82", factory="2F7F86", school="C4664C", road="46628A",
    office_lt="9B79A2", factory_lt="6DA5AA", school_lt="D9917B",
    cream="E8DCC2", paper="FFF8EA", wood="B49B7A", wood_dk="7E6A55", metal="8F9BAB",
    brass="C9A043", glass="BFD7DF", slate="3A4550", stone="A9A39A",
    peach="E3A58A", comb="A33A3A", command="F4CC3A", descriptor="F29B3F",
    eye="FFF8EA", blush="E9A8A0", brick="A8452B",
    # màu lông riêng từng con (lấy theo hình trong slide nhân vật)
    owl="A56F45", owl_dk="7E5235", owl_belly="E8D5B5",
    buffalo="6E7385", buffalo_muzzle="B8A9A8", hoof="4A4A55",
    rabbit="DCCFC0", rabbit_ear="E9A8A0",
    hen="F5F0E6", tail_feather="2F5257",
    duck="F2E19A",
    ant="4F3A35",
    squirrel="8E9099", squirrel_belly="E6E1D8",
    frog="8FA24F", frog_belly="E6E2BF",
    horse="D4B483", horse_muzzle="E3CFA6", mane="5B4038",
    sparrow="8C5A3C", sparrow_dk="6B4430",
    parrot="9A9DA5", parrot_beak="4A4D57", parrot_face="EDEDED",
    beaver="6B4430", beaver_belly="E3CFA6", beaver_tail="4A3B33", tooth="FFFBF2",
    hedgehog="7A5A42", hedgehog_face="E9D7B5",
    woodpecker="2E3240", wp_belly="F3EFE6",
)


def hex_to_linear(h):
    def ch(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (ch(int(h[0:2], 16)), ch(int(h[2:4], 16)), ch(int(h[4:6], 16)), 1.0)


# ---------------------------------------------------------------- mô tả nhân vật
class Part:
    def __init__(self, name, bone, bm, mat, smooth):
        self.name, self.bone, self.bm, self.mat, self.smooth = name, bone, bm, mat, smooth


class Char:
    def __init__(self, name, height, budget, segs=12, rings=8, kind="biped"):
        self.name, self.H, self.budget = name, height, budget
        self.segs, self.rings, self.kind = segs, rings, kind
        self.bones = []  # (name, head, tail, parent)
        self.parts = []
        self.A = dict(leg=0.45, leg_run=0.85, knee=0.55, knee_run=0.95, arm=0.45, arm_run=0.9,
                      elbow=0.35, elbow_run=1.1, bob=0.02, hop=0.05, sway=0.06, rock=0.03,
                      lean_run=0.18, nod=0.04, ear=0.15, tail=0.3, neck=0.08, wing=0.25,
                      walk_keys=12, run_keys=8, idle_keys=24)

    # --- xương
    def bone(self, name, head, tail, parent=None):
        self.bones.append((name, Vector(head), Vector(tail), parent))

    def has(self, name):
        return any(b[0] == name for b in self.bones)

    def pos(self, name, end="head"):
        for b in self.bones:
            if b[0] == name:
                return b[1] if end == "head" else b[2]
        raise KeyError(name)

    # --- hình khối cơ bản (toạ độ: x phải, y trước, z lên, mét)
    def _add(self, name, bone, bm, mat, smooth):
        self.parts.append(Part(name, bone, bm, mat, smooth))

    def ellipsoid(self, name, bone, center, radii, mat, rot=(0, 0, 0), segs=None, rings=None):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs or self.segs, v_segments=rings or self.rings, radius=1.0)
        M = (Matrix.Translation(center) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
             @ Matrix.Diagonal((*radii, 1.0)))
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        self._add(name, bone, bm, mat, True)

    def capsule(self, name, bone, p1, p2, r, mat, r2=None, flat=1.0, segs=None, rings=None):
        """Ống bo tròn hai đầu từ p1 tới p2, bán kính r (đầu p2 là r2). flat < 1 làm dẹt theo trục x local."""
        p1, p2 = Vector(p1), Vector(p2)
        d = p2 - p1
        L = d.length
        r2 = r if r2 is None else r2
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs or max(6, self.segs - 2),
                                  v_segments=rings or max(4, self.rings - 2), radius=1.0)
        for v in bm.verts:
            top = v.co.z > 1e-5
            rr = r2 if top else r
            v.co.x *= rr * flat
            v.co.y *= rr
            v.co.z = v.co.z * rr + (L if top else 0.0)
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        M = Matrix.Translation(p1) @ q.to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        self._add(name, bone, bm, mat, True)

    def cone(self, name, bone, base, tip, r, mat, segs=None, r_tip=0.0, smooth=True):
        base, tip = Vector(base), Vector(tip)
        d = tip - base
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs or max(6, self.segs - 2),
                              radius1=r, radius2=r_tip, depth=d.length)
        bmesh.ops.translate(bm, vec=(0, 0, d.length / 2), verts=bm.verts)
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        bmesh.ops.transform(bm, matrix=Matrix.Translation(base) @ q.to_matrix().to_4x4(), verts=bm.verts)
        self._add(name, bone, bm, mat, smooth)

    def cyl(self, name, bone, center, r, depth, mat, rot=(0, 0, 0), scale=(1, 1, 1), segs=None):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs or self.segs,
                              radius1=r, radius2=r, depth=depth)
        M = (Matrix.Translation(center) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
             @ Matrix.Diagonal((*scale, 1.0)))
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        self._add(name, bone, bm, mat, False)

    def box(self, name, bone, center, size, mat, rot=(0, 0, 0), bevel=0.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES")
        M = Matrix.Translation(center) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        self._add(name, bone, bm, mat, False)

    # --- cặp đối xứng: fn(S, sx) với sx = +1 bên phải, -1 bên trái
    def sym(self, fn):
        for S, sx in SIDES:
            fn(S, sx)

    # --- mắt chung: hạt đậu + chấm sáng (dựng 1 cách cho cả dàn)
    def eyes(self, bone, x, y, z, r, white=True, look=0.0, pupil_scale=0.55, seg=8, shine=True):
        def one(S, sx):
            if white:
                self.ellipsoid(f"mat_trang_{S}", bone, (sx * x, y, z), (r, r * 0.45, r * 1.05), "eye",
                               segs=seg, rings=6)
                pr = r * pupil_scale
                self.ellipsoid(f"mat_{S}", bone, (sx * x + look, y + r * 0.4, z - r * 0.05),
                               (pr, pr * 0.45, pr * 1.2), "ink", segs=seg, rings=5)
                hl = pr * 0.35
                if shine:
                    self.ellipsoid(f"mat_sang_{S}", bone, (sx * x + look + pr * 0.35, y + r * 0.62, z + pr * 0.45),
                                   (hl, hl * 0.5, hl), "eye", segs=6, rings=4)
            else:
                self.ellipsoid(f"mat_{S}", bone, (sx * x, y, z), (r * 0.6, r * 0.35, r * 0.8), "ink",
                               segs=seg, rings=5)
        self.sym(one)


# ---------------------------------------------------------------- khung xương mẫu
def biped(c, hip, leg_x, ankle, top, chest, neck, knee=None, foot_len=0.08,
          sh=None, elbow=None, hand=None, hand_len=0.05, necks=(), arm_names=("vai", "khuyu", "tay")):
    """Khung người/thú đứng 2 chân + chim. necks: các z của xương cổ (co hoặc co1, co2)."""
    c.bone("goc", (0, 0, 0), (0, 0.12 * c.H, 0))
    c.bone("hong", (0, 0, hip), (0, 0, chest), "goc")
    c.bone("nguc", (0, 0, chest), (0, 0, necks[0] if necks else neck), "hong")
    parent = "nguc"
    zs = list(necks) + [neck]
    for i, zn in enumerate(necks):
        name = "co" if len(necks) == 1 else f"co{i + 1}"
        c.bone(name, (0, 0, zn), (0, 0, zs[i + 1]), parent)
        parent = name
    c.bone("dau", (0, 0, neck), (0, 0, top), parent)

    def leg(S, sx):
        x = sx * leg_x
        c.bone(f"dui_{S}", (x, 0, hip), (x, 0, knee if knee else ankle), "hong")
        prev = f"dui_{S}"
        if knee:
            c.bone(f"goi_{S}", (x, 0, knee), (x, 0, ankle), prev)
            prev = f"goi_{S}"
        c.bone(f"chan_{S}", (x, 0, ankle), (x, foot_len, 0.0), prev)
    c.sym(leg)

    if sh:
        vai, khuyu, tay = arm_names

        def arm(S, sx):
            s = (sx * sh[0], 0, sh[1])
            h = (sx * hand[0], 0, hand[1])
            if elbow:
                e = (sx * elbow[0], 0, elbow[1])
                c.bone(f"{vai}_{S}", s, e, "nguc")
                c.bone(f"{khuyu}_{S}", e, h, f"{vai}_{S}")
                c.bone(f"tay_{S}", h, (h[0], 0, h[2] - hand_len), f"{khuyu}_{S}")
            else:
                c.bone(f"{vai}_{S}", s, h, "nguc")
                c.bone(f"tay_{S}", h, (h[0], 0, h[2] - hand_len), f"{vai}_{S}")
        c.sym(arm)


def socket(c, name, parent, at, size=0.04):
    at = Vector(at)
    c.bone(name, at, at + Vector((0, 0, size)), parent)


# ---------------------------------------------------------------- 16 nhân vật
def glove(c, S, sx, bone, at, r, mat):
    """Găng 3 ngón chung cho thú: lòng bàn tay + ngón cái."""
    at = Vector(at)
    c.ellipsoid(f"tay_{S}", bone, at, (r, r * 0.9, r * 1.05), mat, segs=8, rings=6)
    c.ellipsoid(f"tay_ngon_cai_{S}", bone, at + Vector((0, r * 0.75, r * 0.2)), (r * 0.4, r * 0.4, r * 0.5), mat,
                segs=6, rings=4)


def wing_tip(c, S, sx, bone, at, r, mat):
    """Đầu cánh chim: 3 lông mút làm ngón."""
    at = Vector(at)
    for i, dy in enumerate((-0.7, 0.0, 0.7)):
        c.capsule(f"canh_ngon{i}_{S}", bone, at, at + Vector((0, dy * r, -r * 1.6)), r * 0.32, mat,
                  segs=6, rings=4)


def make_cu():
    c = Char("nv_cu", 1.5, 5000)
    biped(c, hip=0.26, leg_x=0.15, ankle=0.06, top=1.45, chest=0.45, neck=0.82,
          sh=(0.40, 0.88), hand=(0.47, 0.24), hand_len=0.06, arm_names=("canh", "", ""))
    socket(c, "dinh_dau", "dau", (0, 0, 1.45))
    c.ellipsoid("than", "nguc", (0, 0, 0.56), (0.42, 0.38, 0.50), "owl")
    c.ellipsoid("bung", "nguc", (0, 0.17, 0.52), (0.30, 0.24, 0.38), "owl_belly")
    c.ellipsoid("dau", "dau", (0, 0.0, 1.06), (0.44, 0.36, 0.36), "owl")
    c.ellipsoid("mat_nen", "dau", (0, 0.20, 1.04), (0.36, 0.18, 0.24), "owl_belly")
    c.sym(lambda S, sx: c.cone(f"tai_{S}", "dau", (sx * 0.28, -0.02, 1.30), (sx * 0.40, -0.04, 1.55), 0.09, "owl_dk",
                               segs=6))
    c.eyes("dau", 0.16, 0.34, 1.07, 0.11)
    c.sym(lambda S, sx: c.cyl(f"kinh_{S}", "dau", (sx * 0.16, 0.36, 1.07), 0.13, 0.015, "brass",
                              rot=(90, 0, 0), segs=12))
    c.cone("mo", "dau", (0, 0.36, 0.98), (0, 0.44, 0.90), 0.05, "peach", segs=6)
    # nơ tím (món màu phe văn phòng)
    c.sym(lambda S, sx: c.cone(f"no_{S}", "nguc", (0, 0.37, 0.80), (sx * 0.12, 0.37, 0.80), 0.05, "office", segs=6))
    c.ellipsoid("no_giua", "nguc", (0, 0.39, 0.80), (0.03, 0.025, 0.03), "office", segs=6, rings=4)
    # mũ hiệu trưởng
    c.cyl("mu_de", "dau", (0, 0, 1.38), 0.17, 0.08, "office")
    c.box("mu_tam", "dau", (0, 0, 1.43), (0.50, 0.50, 0.035), "office", rot=(0, 0, 45))
    c.capsule("mu_tua", "dau", (0.0, 0.0, 1.45), (0.22, 0.12, 1.30), 0.012, "brass", segs=6, rings=4)

    def wing(S, sx):
        c.ellipsoid(f"canh_{S}", f"canh_{S}", (sx * 0.47, -0.02, 0.56), (0.10, 0.20, 0.34), "owl_dk", rot=(0, sx * -8, 0))
        wing_tip(c, S, sx, "tay_" + S, (sx * 0.47, 0.0, 0.26), 0.06, "owl_dk")
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.15, 0.08, 0.035), (0.10, 0.13, 0.04), "peach", segs=8, rings=5)
    c.sym(wing)
    c.A.update(leg=0.35, leg_run=0.6, rock=0.08, bob=0.015, hop=0.04, wing=0.3)
    return c


def make_trau():
    c = Char("nv_trau", 1.8, 5000)
    biped(c, hip=0.62, leg_x=0.17, knee=0.38, ankle=0.08, top=1.66, chest=0.86, neck=1.28, foot_len=0.15,
          sh=(0.38, 1.18), elbow=(0.48, 0.92), hand=(0.50, 0.66), hand_len=0.08)
    socket(c, "that_lung", "hong", (0.22, 0.12, 0.70))
    socket(c, "tai", "dau", (0.36, 0.0, 1.55))

    def legs(S, sx):
        x = sx * 0.17
        c.capsule(f"dui_{S}", f"dui_{S}", (x, 0, 0.66), (x, 0, 0.38), 0.13, "factory")
        c.capsule(f"goi_{S}", f"goi_{S}", (x, 0, 0.38), (x, 0, 0.12), 0.12, "factory")
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (x, 0.05, 0.07), (0.13, 0.18, 0.075), "hoof")
        c.capsule(f"vai_{S}", f"vai_{S}", (sx * 0.38, 0, 1.18), (sx * 0.48, 0, 0.92), 0.10, "buffalo")
        c.capsule(f"khuyu_{S}", f"khuyu_{S}", (sx * 0.48, 0, 0.92), (sx * 0.50, 0, 0.70), 0.09, "buffalo")
        glove(c, S, sx, f"tay_{S}", (sx * 0.50, 0.0, 0.64), 0.10, "buffalo")
        c.capsule(f"quai_{S}", "nguc", (sx * 0.17, 0.25, 0.95), (sx * 0.20, 0.10, 1.20), 0.035, "factory_lt",
                  segs=6, rings=4)
        c.ellipsoid(f"cuc_{S}", "nguc", (sx * 0.17, 0.28, 0.99), (0.03, 0.02, 0.03), "brass", segs=6, rings=4)
        c.ellipsoid(f"tai_{S}", "dau", (sx * 0.30, -0.02, 1.47), (0.12, 0.05, 0.065), "buffalo", rot=(0, sx * 15, 0))
        c.capsule(f"sung_{S}", "dau", (sx * 0.14, -0.02, 1.58), (sx * 0.42, -0.02, 1.68), 0.065, "cream", r2=0.05)
        c.capsule(f"sung_ngon_{S}", "dau", (sx * 0.42, -0.02, 1.68), (sx * 0.50, -0.02, 1.80), 0.05, "cream", r2=0.03)
        c.ellipsoid(f"mui_{S}", "dau", (sx * 0.06, 0.29, 1.39), (0.025, 0.015, 0.02), "ink", segs=6, rings=4)
    c.sym(legs)
    c.ellipsoid("bung", "hong", (0, 0, 0.80), (0.36, 0.30, 0.30), "factory")
    c.ellipsoid("nguc", "nguc", (0, -0.01, 1.07), (0.38, 0.29, 0.22), "buffalo")
    c.box("yem", "nguc", (0, 0.24, 0.98), (0.34, 0.08, 0.26), "factory_lt", bevel=0.02)
    c.box("tui", "nguc", (0.05, 0.29, 1.00), (0.12, 0.02, 0.10), "factory")
    c.ellipsoid("dau", "dau", (0, 0.02, 1.45), (0.24, 0.22, 0.22), "buffalo")
    c.ellipsoid("mom", "dau", (0, 0.20, 1.38), (0.18, 0.10, 0.11), "buffalo_muzzle")
    c.eyes("dau", 0.11, 0.19, 1.52, 0.055)
    c.A.update(leg=0.4, leg_run=0.75)
    return c


def make_tho():
    c = Char("nv_tho", 1.2, 5000)
    biped(c, hip=0.20, leg_x=0.09, ankle=0.06, top=0.86, chest=0.30, neck=0.50, foot_len=0.10,
          sh=(0.17, 0.44), elbow=(0.24, 0.37), hand=(0.29, 0.29), hand_len=0.04)
    ear_tilt = {"R": 0.0, "L": math.radians(55)}  # tai trái cụp ra ngoài ở tư thế gốc
    for S, sx in SIDES:
        tl = ear_tilt[S]
        base = Vector((sx * 0.09, 0, 0.80))
        c.bone(f"tai_{S}", base, base + Vector((sx * math.sin(tl), 0, math.cos(tl))) * 0.36, "dau")
    socket(c, "tran", "dau", (0, 0.16, 0.74))
    c.ellipsoid("than", "nguc", (0, 0, 0.32), (0.20, 0.18, 0.19), "factory")
    c.ellipsoid("cuc_ao", "nguc", (0.0, 0.17, 0.30), (0.04, 0.02, 0.04), "eye", segs=8, rings=5)
    c.cyl("khan", "nguc", (0, 0, 0.47), 0.16, 0.06, "factory_lt")
    c.ellipsoid("dau", "dau", (0, 0.02, 0.66), (0.20, 0.18, 0.18), "rabbit")
    c.eyes("dau", 0.085, 0.16, 0.66, 0.045)
    c.ellipsoid("mui", "dau", (0, 0.20, 0.61), (0.02, 0.012, 0.015), "blush", segs=6, rings=4)
    c.ellipsoid("duoi", "hong", (0, -0.20, 0.24), (0.06, 0.06, 0.06), "eye", segs=8, rings=5)
    c.cyl("dai_kinh", "dau", (0, 0.0, 0.75), 0.19, 0.04, "factory", rot=(-12, 0, 0))

    def side(S, sx):
        c.ellipsoid(f"ma_{S}", "dau", (sx * 0.12, 0.15, 0.61), (0.035, 0.015, 0.025), "blush", segs=6, rings=4)
        c.cyl(f"kinh_{S}", "dau", (sx * 0.07, 0.15, 0.78), 0.045, 0.02, "glass", rot=(78, 0, 0), segs=10)
        # tai: bên phải dựng thẳng, bên trái cụp ra ngoài (giữ dáng cụp ở tư thế gốc)
        tl = ear_tilt[S]
        d = Vector((sx * math.sin(tl), 0, math.cos(tl)))
        base = Vector((sx * 0.09, 0, 0.80))
        rot = (0, math.degrees(sx * tl), 0)
        c.ellipsoid(f"tai_{S}", f"tai_{S}", base + d * 0.18, (0.055, 0.03, 0.18), "rabbit", rot=rot)
        c.ellipsoid(f"tai_trong_{S}", f"tai_{S}", base + d * 0.18 + Vector((0, 0.02, 0)), (0.03, 0.015, 0.13),
                    "rabbit_ear", rot=rot, segs=8, rings=5)
        c.capsule(f"vai_{S}", f"vai_{S}", (sx * 0.17, 0, 0.44), (sx * 0.24, 0, 0.37), 0.05, "rabbit")
        c.capsule(f"khuyu_{S}", f"khuyu_{S}", (sx * 0.24, 0, 0.37), (sx * 0.28, 0, 0.30), 0.045, "rabbit")
        glove(c, S, sx, f"tay_{S}", (sx * 0.29, 0.0, 0.28), 0.045, "rabbit")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.09, 0, 0.20), (sx * 0.09, 0, 0.08), 0.06, "rabbit")
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.10, 0.05, 0.035), (0.075, 0.11, 0.04), "rabbit", segs=8, rings=5)
    c.sym(side)
    c.A.update(leg=0.5, leg_run=0.9, ear=0.25, hop=0.06, bob=0.025)
    return c


def make_ga():
    c = Char("nv_ga", 1.0, 3000, segs=10, rings=7)
    biped(c, hip=0.28, leg_x=0.06, ankle=0.04, top=0.92, chest=0.40, neck=0.72, foot_len=0.07,
          sh=(0.13, 0.52), hand=(0.19, 0.38), necks=(0.62,), arm_names=("canh", "", ""))
    socket(c, "co_ao", "co", (0, 0.10, 0.64))
    c.ellipsoid("than", "nguc", (0, 0, 0.46), (0.20, 0.22, 0.20), "hen")
    c.cyl("dai", "nguc", (0, 0, 0.40), 0.205, 0.05, "office", rot=(-10, 0, 0))
    for i, (x, ang, roll) in enumerate(((-0.06, -25, -15), (0.0, -35, 0), (0.06, -25, 15))):
        c.ellipsoid(f"duoi{i}", "hong", (x, -0.21, 0.60), (0.035, 0.05, 0.15), "tail_feather",
                    rot=(ang, roll, 0), segs=8, rings=5)
    c.capsule("co", "co", (0, 0, 0.58), (0, 0.02, 0.72), 0.075, "hen")
    c.ellipsoid("dau", "dau", (0, 0.03, 0.80), (0.12, 0.11, 0.12), "hen")
    for i, (dy, dz) in enumerate(((0.06, 0.92), (0.0, 0.95), (-0.06, 0.92))):
        c.ellipsoid(f"mao{i}", "dau", (0, dy, dz), (0.025, 0.035, 0.045), "comb", segs=8, rings=5)
    c.cone("mo", "dau", (0, 0.12, 0.80), (0, 0.21, 0.78), 0.035, "peach", segs=6)
    c.ellipsoid("yem_mao", "dau", (0, 0.13, 0.72), (0.02, 0.02, 0.045), "comb", segs=6, rings=4)
    c.eyes("dau", 0.075, 0.08, 0.83, 0.03, seg=6)

    def side(S, sx):
        c.ellipsoid(f"canh_{S}", f"canh_{S}", (sx * 0.19, -0.02, 0.46), (0.06, 0.15, 0.11), "hen")
        wing_tip(c, S, sx, f"tay_{S}", (sx * 0.20, 0.03, 0.38), 0.035, "hen")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.06, 0, 0.30), (sx * 0.06, 0, 0.04), 0.02, "peach", segs=6, rings=4)
        for i, ang in enumerate((-30, 0, 30)):
            a = math.radians(ang)
            c.capsule(f"chan_ngon{i}_{S}", f"chan_{S}", (sx * 0.06, 0.0, 0.015),
                      (sx * 0.06 + math.sin(a) * 0.06, math.cos(a) * 0.06, 0.012), 0.013, "peach", segs=6, rings=4)
    c.sym(side)
    c.A.update(neck=0.2, nod=0.0, leg=0.55, leg_run=0.9, rock=0.04)
    return c


def make_co():
    c = Char("nv_co", 1.45, 3000, segs=10, rings=7)
    biped(c, hip=0.62, leg_x=0.04, knee=0.30, ankle=0.03, top=1.44, chest=0.80, neck=1.28, foot_len=0.07,
          sh=(0.12, 0.84), hand=(0.18, 0.66), necks=(0.92, 1.12), arm_names=("canh", "", ""))
    socket(c, "hong_L", "hong", (-0.17, 0.0, 0.70))
    c.ellipsoid("than", "nguc", (0, -0.03, 0.78), (0.17, 0.25, 0.17), "hen")
    c.ellipsoid("duoi", "hong", (0, -0.27, 0.80), (0.10, 0.10, 0.05), "slate", rot=(-15, 0, 0), segs=8, rings=5)
    c.cyl("khan", "nguc", (0, 0.04, 0.94), 0.075, 0.05, "school")
    c.cone("khan_duoi", "nguc", (0.03, 0.10, 0.93), (0.07, 0.13, 0.82), 0.03, "school", segs=6)
    c.capsule("co1", "co1", (0, 0.0, 0.88), (0, 0.0, 1.12), 0.05, "hen")
    c.capsule("co2", "co2", (0, 0.0, 1.12), (0, 0.0, 1.28), 0.045, "hen")
    c.ellipsoid("dau", "dau", (0, 0.0, 1.35), (0.10, 0.10, 0.10), "hen")
    c.cone("mo", "dau", (0, 0.07, 1.35), (0, 0.36, 1.30), 0.035, "peach", segs=6)
    c.eyes("dau", 0.06, 0.06, 1.38, 0.025, seg=6)

    def side(S, sx):
        c.ellipsoid(f"canh_{S}", f"canh_{S}", (sx * 0.17, -0.05, 0.77), (0.05, 0.22, 0.12), "hen")
        c.ellipsoid(f"canh_mut_{S}", f"canh_{S}", (sx * 0.17, -0.22, 0.74), (0.045, 0.10, 0.08), "slate",
                    segs=8, rings=5)
        wing_tip(c, S, sx, f"tay_{S}", (sx * 0.18, 0.05, 0.68), 0.03, "hen")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.04, 0, 0.64), (sx * 0.04, 0, 0.30), 0.025, "peach", segs=6, rings=4)
        c.capsule(f"goi_{S}", f"goi_{S}", (sx * 0.04, 0, 0.30), (sx * 0.04, 0, 0.03), 0.022, "peach", segs=6, rings=4)
        for i, ang in enumerate((-30, 0, 30)):
            a = math.radians(ang)
            c.capsule(f"chan_ngon{i}_{S}", f"chan_{S}", (sx * 0.04, 0.0, 0.012),
                      (sx * 0.04 + math.sin(a) * 0.07, math.cos(a) * 0.07, 0.01), 0.012, "peach", segs=6, rings=4)
    c.sym(side)
    # chân cò gập ra sau: đảo dấu đầu gối
    c.A.update(leg=0.45, leg_run=0.7, knee=-0.6, knee_run=-0.9, neck=0.1, bob=0.012)
    return c


def make_vit():
    # Hàng nghìn con trên khán đài: ngân sách 500 tam giác, ít cạnh.
    c = Char("nv_vit", 0.5, 500, segs=8, rings=5)
    biped(c, hip=0.08, leg_x=0.07, ankle=0.03, top=0.50, chest=0.12, neck=0.28, foot_len=0.07,
          sh=(0.13, 0.29), hand=(0.16, 0.19), arm_names=("canh", "", ""))
    c.ellipsoid("than", "nguc", (0, 0, 0.17), (0.16, 0.16, 0.15), "duck")
    c.cyl("khan", "nguc", (0, 0, 0.28), 0.12, 0.05, "school", segs=8)
    c.ellipsoid("dau", "dau", (0, 0.02, 0.40), (0.11, 0.11, 0.11), "duck")
    c.ellipsoid("mo", "dau", (0, 0.13, 0.37), (0.065, 0.05, 0.022), "peach", segs=6, rings=4)
    c.sym(lambda S, sx: c.ellipsoid(f"mat_{S}", "dau", (sx * 0.05, 0.10, 0.43), (0.014, 0.01, 0.022), "ink",
                                    segs=4, rings=3))

    def side(S, sx):
        c.ellipsoid(f"canh_{S}", f"canh_{S}", (sx * 0.15, 0.0, 0.22), (0.04, 0.07, 0.07), "duck", segs=6, rings=4)
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.07, 0.04, 0.02), (0.05, 0.07, 0.02), "peach", segs=6, rings=4)
    c.sym(side)
    socket(c, "que_bien", "tay_L", (-0.16, 0.0, 0.17), 0.03)
    c.A.update(leg=0.4, leg_run=0.7, rock=0.10, hop=0.04, bob=0.02)
    return c


def _ant(c, variant=False):
    biped(c, hip=0.15, leg_x=0.03, knee=0.08, ankle=0.015, top=0.34, chest=0.17, neck=0.21, foot_len=0.03,
          sh=(0.04, 0.20), hand=(0.09, 0.14), hand_len=0.015)
    for S, sx in SIDES:
        c.bone(f"giua_{S}", (sx * 0.04, -0.01, 0.17), (sx * 0.09, -0.01, 0.10), "nguc")
        c.bone(f"rau_{S}", (sx * 0.03, 0.02, 0.33), (sx * 0.08, 0.02, 0.40), "dau")
    body = "ant"
    c.ellipsoid("nguc", "nguc", (0, 0, 0.175), (0.04, 0.04, 0.05), body)
    if variant:  # kiến ba khoang: bụng dài, vạch nâu gạch
        c.ellipsoid("bung", "hong", (0, -0.11, 0.15), (0.045, 0.11, 0.045), body)
        c.cyl("vach", "hong", (0, -0.10, 0.15), 0.047, 0.04, "brick", rot=(90, 0, 0), segs=8)
    else:
        c.ellipsoid("bung", "hong", (0, -0.09, 0.16), (0.06, 0.08, 0.06), body)
    c.ellipsoid("dau", "dau", (0, 0.01, 0.27), (0.07, 0.065, 0.065), body)
    c.ellipsoid("mu", "dau", (0, 0.0, 0.315), (0.06, 0.06, 0.03), "factory", segs=8, rings=4)
    c.box("mu_luoi", "dau", (0, 0.06, 0.31), (0.07, 0.05, 0.01), "factory")
    c.box("mu_so", "dau", (0, 0.045, 0.33), (0.035, 0.01, 0.02), "paper")
    c.eyes("dau", 0.03, 0.05, 0.27, 0.022, seg=5, shine=False, pupil_scale=0.6 if not variant else 0.45)

    def side(S, sx):
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.03, 0, 0.15), (sx * 0.03, 0, 0.08), 0.013, body, segs=5, rings=4)
        c.capsule(f"goi_{S}", f"goi_{S}", (sx * 0.03, 0, 0.08), (sx * 0.03, 0, 0.02), 0.012, body, segs=5, rings=4)
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.03, 0.01, 0.01), (0.015, 0.022, 0.01), body, segs=5, rings=4)
        c.capsule(f"vai_{S}", f"vai_{S}", (sx * 0.04, 0, 0.20), (sx * 0.09, 0, 0.14), 0.011, body, segs=5, rings=4)
        c.ellipsoid(f"tay_{S}", f"tay_{S}", (sx * 0.09, 0, 0.135), (0.014, 0.014, 0.014), body, segs=5, rings=4)
        c.capsule(f"giua_{S}", f"giua_{S}", (sx * 0.04, -0.01, 0.17), (sx * 0.09, -0.01, 0.10), 0.01, body,
                  segs=5, rings=4)
        c.capsule(f"rau_{S}", f"rau_{S}", (sx * 0.03, 0.02, 0.33), (sx * 0.08, 0.02, 0.40), 0.006, body,
                  segs=4, rings=4)
        c.ellipsoid(f"rau_dau_{S}", f"rau_{S}", (sx * 0.08, 0.02, 0.40), (0.01, 0.01, 0.01), body, segs=4, rings=3)
    c.sym(side)
    c.A.update(leg=0.5, leg_run=0.85, knee=0.6, bob=0.01, hop=0.05, ear=0.25)


def make_kien():
    c = Char("nv_kien", 0.4, 900, segs=7, rings=5)
    _ant(c)
    return c


def make_kien_ba_khoang():
    c = Char("nv_kien_ba_khoang", 0.4, 900, segs=7, rings=5)
    _ant(c, variant=True)
    return c


def make_soc():
    c = Char("nv_soc", 0.82, 3000, segs=10, rings=7)
    biped(c, hip=0.14, leg_x=0.07, ankle=0.04, top=0.66, chest=0.22, neck=0.42, foot_len=0.08,
          sh=(0.12, 0.36), elbow=(0.16, 0.30), hand=(0.17, 0.24), hand_len=0.03)
    c.bone("duoi", (0, -0.14, 0.18), (0, -0.20, 0.62), "hong")
    c.ellipsoid("than", "nguc", (0, 0, 0.28), (0.15, 0.13, 0.17), "squirrel")
    c.ellipsoid("bung", "nguc", (0, 0.08, 0.26), (0.10, 0.07, 0.13), "squirrel_belly")
    c.ellipsoid("dau", "dau", (0, 0.02, 0.52), (0.13, 0.12, 0.11), "squirrel")
    c.ellipsoid("mom", "dau", (0, 0.12, 0.49), (0.06, 0.04, 0.04), "squirrel_belly", segs=8, rings=5)
    c.ellipsoid("mui", "dau", (0, 0.16, 0.51), (0.015, 0.01, 0.012), "ink", segs=6, rings=4)
    c.eyes("dau", 0.06, 0.09, 0.54, 0.035, seg=6)
    c.cyl("mu", "dau", (0, -0.01, 0.62), 0.11, 0.04, "office_lt", rot=(-8, 0, 0))
    c.cyl("mu_dai", "dau", (0, -0.01, 0.60), 0.115, 0.02, "office", rot=(-8, 0, 0))
    c.ellipsoid("duoi_goc", "duoi", (0, -0.17, 0.30), (0.08, 0.08, 0.14), "squirrel", rot=(-15, 0, 0))
    c.ellipsoid("duoi_ngon", "duoi", (0, -0.20, 0.55), (0.11, 0.10, 0.15), "squirrel", rot=(20, 0, 0))

    def side(S, sx):
        c.cone(f"tai_{S}", "dau", (sx * 0.08, 0.0, 0.59), (sx * 0.10, 0.0, 0.68), 0.03, "squirrel", segs=6)
        c.ellipsoid(f"ma_{S}", "dau", (sx * 0.09, 0.09, 0.48), (0.025, 0.01, 0.018), "blush", segs=6, rings=4)
        c.capsule(f"vai_{S}", f"vai_{S}", (sx * 0.12, 0.02, 0.36), (sx * 0.16, 0.03, 0.30), 0.035, "squirrel")
        c.capsule(f"khuyu_{S}", f"khuyu_{S}", (sx * 0.16, 0.03, 0.30), (sx * 0.17, 0.04, 0.25), 0.03, "squirrel")
        glove(c, S, sx, f"tay_{S}", (sx * 0.17, 0.04, 0.23), 0.03, "squirrel")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.07, 0, 0.15), (sx * 0.07, 0, 0.06), 0.045, "squirrel")
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.07, 0.04, 0.025), (0.05, 0.08, 0.03), "squirrel_belly",
                    segs=8, rings=5)
    c.sym(side)
    c.A.update(tail=0.25, hop=0.05)
    return c


def make_ech():
    c = Char("nv_ech", 0.58, 3000, segs=10, rings=7)
    biped(c, hip=0.12, leg_x=0.13, knee=0.08, ankle=0.03, top=0.56, chest=0.20, neck=0.32, foot_len=0.1,
          sh=(0.20, 0.30), elbow=(0.25, 0.20), hand=(0.27, 0.10), hand_len=0.03)
    c.ellipsoid("than", "nguc", (0, 0, 0.22), (0.25, 0.20, 0.19), "frog")
    c.ellipsoid("bung", "nguc", (0, 0.10, 0.20), (0.17, 0.12, 0.14), "frog_belly")
    c.ellipsoid("dau", "dau", (0, 0.03, 0.39), (0.23, 0.18, 0.11), "frog")
    c.cyl("dai_kinh", "dau", (0, 0.03, 0.47), 0.21, 0.03, "factory", scale=(1, 0.8, 1))

    def side(S, sx):
        c.ellipsoid(f"u_mat_{S}", "dau", (sx * 0.10, 0.06, 0.48), (0.07, 0.065, 0.065), "frog", segs=8, rings=6)
        c.cyl(f"kinh_{S}", "dau", (sx * 0.10, 0.12, 0.49), 0.05, 0.02, "factory", rot=(90, 0, 0), segs=10)
    c.sym(side)
    c.eyes("dau", 0.10, 0.12, 0.49, 0.04, seg=6)

    def limbs(S, sx):
        c.capsule(f"vai_{S}", f"vai_{S}", (sx * 0.20, 0.02, 0.30), (sx * 0.25, 0.04, 0.20), 0.04, "frog")
        c.capsule(f"khuyu_{S}", f"khuyu_{S}", (sx * 0.25, 0.04, 0.20), (sx * 0.27, 0.06, 0.11), 0.035, "frog")
        glove(c, S, sx, f"tay_{S}", (sx * 0.27, 0.07, 0.09), 0.035, "frog")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.13, 0, 0.12), (sx * 0.18, 0.02, 0.08), 0.06, "frog")
        c.capsule(f"goi_{S}", f"goi_{S}", (sx * 0.18, 0.02, 0.08), (sx * 0.14, 0, 0.03), 0.04, "frog")
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.14, 0.07, 0.015), (0.09, 0.12, 0.015), "frog", segs=8, rings=5)
    c.sym(limbs)
    c.A.update(leg=0.4, leg_run=0.7, knee=0.5, hop=0.08, rock=0.05)
    return c


def make_ngua():
    c = Char("nv_ngua", 1.32, 3000, segs=10, rings=7, kind="quad")
    c.bone("goc", (0, 0, 0), (0, 0.16, 0))
    c.bone("hong", (0, -0.22, 0.66), (0, 0.20, 0.66), "goc")
    c.bone("nguc", (0, 0.20, 0.66), (0, 0.28, 0.80), "hong")
    c.bone("co", (0, 0.28, 0.80), (0, 0.40, 1.02), "nguc")
    c.bone("dau", (0, 0.40, 1.02), (0, 0.60, 1.00), "co")
    c.bone("duoi", (0, -0.32, 0.76), (0, -0.42, 0.45), "hong")
    for S, sx in SIDES:
        x = sx * 0.11
        c.bone(f"chan_truoc_{S}", (x, 0.22, 0.60), (x, 0.22, 0.30), "nguc")
        c.bone(f"goi_truoc_{S}", (x, 0.22, 0.30), (x, 0.22, 0.03), f"chan_truoc_{S}")
        c.bone(f"chan_sau_{S}", (x, -0.22, 0.60), (x, -0.22, 0.30), "hong")
        c.bone(f"goi_sau_{S}", (x, -0.22, 0.30), (x, -0.22, 0.03), f"chan_sau_{S}")
        socket(c, f"ach_{S}", "nguc", (sx * 0.17, 0.18, 0.62))
    socket(c, "yen", "hong", (0, 0, 0.84))
    c.ellipsoid("than", "hong", (0, 0, 0.66), (0.20, 0.35, 0.19), "horse")
    c.capsule("co", "co", (0, 0.26, 0.76), (0, 0.40, 1.02), 0.10, "horse")
    c.capsule("bom", "co", (0, 0.21, 0.86), (0, 0.34, 1.12), 0.05, "mane", flat=0.6)
    c.ellipsoid("dau", "dau", (0, 0.46, 1.07), (0.11, 0.17, 0.11), "horse", rot=(-12, 0, 0))
    c.ellipsoid("mom", "dau", (0, 0.60, 1.03), (0.095, 0.08, 0.08), "horse_muzzle")
    c.eyes("dau", 0.085, 0.46, 1.12, 0.032, seg=6)
    c.capsule("duoi", "duoi", (0, -0.32, 0.76), (0, -0.40, 0.45), 0.04, "mane", r2=0.025)
    c.cyl("dai_nguc", "hong", (0, 0.18, 0.66), 0.20, 0.06, "factory", rot=(90, 0, 0))
    c.box("yen", "hong", (0, 0.0, 0.84), (0.30, 0.26, 0.04), "factory", bevel=0.01)

    def side(S, sx):
        x = sx * 0.11
        c.cone(f"tai_{S}", "dau", (sx * 0.05, 0.40, 1.15), (sx * 0.06, 0.38, 1.30), 0.03, "horse", segs=6)
        c.box(f"tui_{S}", "hong", (sx * 0.21, -0.02, 0.66), (0.05, 0.16, 0.14), "wood_dk", bevel=0.01)
        for pos in ("truoc", "sau"):
            y = 0.22 if pos == "truoc" else -0.22
            c.capsule(f"chan_{pos}_{S}", f"chan_{pos}_{S}", (x, y, 0.62), (x, y, 0.30), 0.07, "horse")
            c.capsule(f"goi_{pos}_{S}", f"goi_{pos}_{S}", (x, y, 0.30), (x, y, 0.08), 0.06, "horse")
            c.cyl(f"mong_{pos}_{S}", f"goi_{pos}_{S}", (x, y, 0.04), 0.065, 0.08, "hoof", segs=10)
    c.sym(side)
    c.A.update(leg=0.35, leg_run=0.6, knee=0.5, knee_run=0.8, bob=0.012, hop=0.04, tail=0.35)
    return c


def make_chim_se():
    c = Char("nv_chim_se", 0.42, 3000, segs=10, rings=7)
    biped(c, hip=0.11, leg_x=0.04, ankle=0.03, top=0.44, chest=0.16, neck=0.30, foot_len=0.04,
          sh=(0.11, 0.26), hand=(0.14, 0.16), arm_names=("canh", "", ""), hand_len=0.03)
    c.ellipsoid("than", "nguc", (0, 0, 0.22), (0.12, 0.12, 0.12), "sparrow")
    c.ellipsoid("bung", "nguc", (0, 0.06, 0.20), (0.085, 0.07, 0.09), "command")
    for i, z in enumerate((0.17, 0.22)):
        c.cyl(f"soc{i}", "nguc", (0, 0.06, z), 0.083, 0.015, "ink", scale=(1.0, 0.85, 1), segs=10)
    c.cyl("khan", "nguc", (0, 0, 0.31), 0.06, 0.03, "factory")
    c.ellipsoid("dau", "dau", (0, 0.02, 0.36), (0.08, 0.08, 0.075), "sparrow")
    c.ellipsoid("ma", "dau", (0, 0.07, 0.34), (0.055, 0.03, 0.04), "owl_belly", segs=8, rings=5)
    c.cone("mo", "dau", (0, 0.08, 0.36), (0, 0.13, 0.355), 0.018, "ink", segs=6)
    c.eyes("dau", 0.035, 0.07, 0.375, 0.02, seg=6)

    def side(S, sx):
        c.ellipsoid(f"canh_{S}", f"canh_{S}", (sx * 0.125, -0.01, 0.21), (0.04, 0.08, 0.07), "sparrow_dk")
        wing_tip(c, S, sx, f"tay_{S}", (sx * 0.13, 0.01, 0.16), 0.02, "sparrow_dk")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.04, 0, 0.12), (sx * 0.04, 0, 0.03), 0.012, "peach", segs=6, rings=4)
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.04, 0.02, 0.012), (0.022, 0.03, 0.01), "peach", segs=6, rings=4)
    c.sym(side)
    c.ellipsoid("duoi", "hong", (0, -0.13, 0.15), (0.03, 0.06, 0.02), "sparrow_dk", rot=(30, 0, 0), segs=8, rings=5)
    c.A.update(leg=0.5, leg_run=0.8, hop=0.06, wing=0.4)
    return c


def make_vet():
    c = Char("nv_vet", 0.66, 3000, segs=10, rings=7)
    biped(c, hip=0.12, leg_x=0.05, ankle=0.03, top=0.66, chest=0.22, neck=0.44, foot_len=0.05,
          sh=(0.14, 0.40), hand=(0.17, 0.22), arm_names=("canh", "", ""), hand_len=0.04)
    c.ellipsoid("than", "nguc", (0, 0, 0.30), (0.15, 0.14, 0.20), "parrot")
    c.ellipsoid("duoi", "hong", (0, -0.12, 0.10), (0.06, 0.05, 0.08), "school", rot=(-25, 0, 0), segs=8, rings=5)
    c.cyl("khan", "nguc", (0, 0, 0.45), 0.10, 0.04, "factory")
    c.ellipsoid("dau", "dau", (0, 0.01, 0.55), (0.11, 0.11, 0.10), "parrot")
    c.ellipsoid("mat_nen", "dau", (0, 0.07, 0.56), (0.09, 0.05, 0.06), "parrot_face", segs=8, rings=5)
    c.ellipsoid("mo", "dau", (0, 0.11, 0.52), (0.035, 0.05, 0.05), "parrot_beak", rot=(20, 0, 0), segs=8, rings=5)
    c.cone("mo_moc", "dau", (0, 0.14, 0.51), (0, 0.15, 0.45), 0.02, "parrot_beak", segs=6)
    c.eyes("dau", 0.05, 0.09, 0.57, 0.03, seg=6)

    def side(S, sx):
        c.ellipsoid(f"canh_{S}", f"canh_{S}", (sx * 0.16, -0.02, 0.30), (0.045, 0.11, 0.13), "buffalo")
        wing_tip(c, S, sx, f"tay_{S}", (sx * 0.17, 0.0, 0.22), 0.03, "buffalo")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.05, 0, 0.13), (sx * 0.05, 0, 0.04), 0.022, "parrot_beak",
                  segs=6, rings=4)
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.05, 0.03, 0.015), (0.03, 0.045, 0.015), "parrot_beak",
                    segs=6, rings=4)
    c.sym(side)
    c.A.update(leg=0.4, leg_run=0.7, rock=0.07)
    return c


def make_hai_ly():
    c = Char("nv_hai_ly", 0.8, 3000, segs=10, rings=7)
    biped(c, hip=0.14, leg_x=0.09, ankle=0.04, top=0.80, chest=0.24, neck=0.50, foot_len=0.1,
          sh=(0.17, 0.44), elbow=(0.22, 0.34), hand=(0.23, 0.25), hand_len=0.04)
    c.bone("duoi", (0, -0.16, 0.10), (0, -0.40, 0.03), "hong")
    c.ellipsoid("than", "nguc", (0, 0, 0.30), (0.20, 0.17, 0.24), "beaver")
    c.ellipsoid("bung", "nguc", (0, 0.09, 0.28), (0.14, 0.10, 0.18), "beaver_belly")
    c.ellipsoid("dau", "dau", (0, 0.02, 0.60), (0.15, 0.14, 0.13), "beaver")
    c.ellipsoid("mom", "dau", (0, 0.13, 0.56), (0.08, 0.05, 0.05), "beaver_belly", segs=8, rings=5)
    c.ellipsoid("mui", "dau", (0, 0.18, 0.585), (0.02, 0.012, 0.014), "ink", segs=6, rings=4)
    c.box("rang", "dau", (0, 0.17, 0.515), (0.04, 0.01, 0.035), "tooth")
    c.eyes("dau", 0.065, 0.11, 0.64, 0.035, seg=6)
    c.ellipsoid("mu", "dau", (0, 0.0, 0.70), (0.14, 0.13, 0.07), "factory", segs=10, rings=6)
    c.box("mu_luoi", "dau", (0, 0.13, 0.69), (0.16, 0.09, 0.015), "factory")
    c.ellipsoid("duoi", "duoi", (0, -0.32, 0.05), (0.09, 0.14, 0.025), "beaver_tail", rot=(10, 0, 0))

    def side(S, sx):
        c.ellipsoid(f"tai_{S}", "dau", (sx * 0.12, -0.02, 0.68), (0.03, 0.02, 0.03), "beaver", segs=6, rings=4)
        c.capsule(f"vai_{S}", f"vai_{S}", (sx * 0.17, 0.02, 0.44), (sx * 0.22, 0.03, 0.34), 0.045, "beaver")
        c.capsule(f"khuyu_{S}", f"khuyu_{S}", (sx * 0.22, 0.03, 0.34), (sx * 0.23, 0.04, 0.26), 0.04, "beaver")
        glove(c, S, sx, f"tay_{S}", (sx * 0.23, 0.04, 0.24), 0.04, "beaver")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.09, 0, 0.15), (sx * 0.09, 0, 0.06), 0.055, "beaver")
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.09, 0.05, 0.025), (0.06, 0.10, 0.028), "beaver_tail",
                    segs=8, rings=5)
    c.sym(side)
    c.A.update(tail=0.2, rock=0.05)
    return c


def make_nhim():
    c = Char("nv_nhim", 0.58, 3000, segs=10, rings=7)
    biped(c, hip=0.12, leg_x=0.08, ankle=0.04, top=0.58, chest=0.20, neck=0.40, foot_len=0.08,
          sh=(0.15, 0.34), elbow=(0.19, 0.26), hand=(0.20, 0.19), hand_len=0.03)
    c.ellipsoid("lung", "nguc", (0, -0.03, 0.30), (0.20, 0.18, 0.25), "hedgehog")
    c.ellipsoid("mat_truoc", "nguc", (0, 0.07, 0.29), (0.15, 0.12, 0.21), "hedgehog_face")
    # gai: chóp nhọn rải quanh lưng
    import random
    rnd = random.Random(7)
    k = 0
    for ring_z, n in ((0.48, 5), (0.38, 7), (0.26, 7), (0.15, 5)):
        for i in range(n):
            a = math.pi * (0.15 + 0.7 * (i + 0.5) / n) + math.pi
            dx, dy = math.cos(a), math.sin(a)
            base = Vector((dx * 0.16, -0.03 + dy * 0.14, ring_z))
            tip = base + Vector((dx * 0.10, dy * 0.10, 0.05 + rnd.uniform(-0.02, 0.02)))
            c.cone(f"gai{k}", "nguc", base, tip, 0.035, "hedgehog", segs=5, smooth=False)
            k += 1
    c.cone("mom", "dau", (0, 0.12, 0.42), (0, 0.24, 0.40), 0.06, "hedgehog_face", segs=8)
    c.ellipsoid("mui", "dau", (0, 0.24, 0.40), (0.018, 0.015, 0.015), "ink", segs=6, rings=4)
    c.eyes("dau", 0.055, 0.14, 0.46, 0.03, seg=6)
    c.cyl("khan", "nguc", (0, 0.03, 0.36), 0.14, 0.035, "factory", scale=(1, 0.85, 1))

    def side(S, sx):
        c.ellipsoid(f"tai_{S}", "dau", (sx * 0.09, 0.05, 0.52), (0.03, 0.015, 0.03), "hedgehog_face", segs=6, rings=4)
        c.capsule(f"vai_{S}", f"vai_{S}", (sx * 0.15, 0.04, 0.34), (sx * 0.19, 0.06, 0.26), 0.035, "hedgehog_face")
        c.capsule(f"khuyu_{S}", f"khuyu_{S}", (sx * 0.19, 0.06, 0.26), (sx * 0.20, 0.07, 0.21), 0.03, "hedgehog_face")
        glove(c, S, sx, f"tay_{S}", (sx * 0.20, 0.07, 0.18), 0.03, "hedgehog_face")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.08, 0, 0.12), (sx * 0.08, 0, 0.06), 0.045, "hedgehog_face")
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.08, 0.04, 0.025), (0.045, 0.07, 0.028), "hedgehog_face",
                    segs=8, rings=5)
    c.sym(side)
    c.A.update(rock=0.05, hop=0.05)
    return c


def make_go_kien():
    c = Char("nv_go_kien", 0.68, 3000, segs=10, rings=7)
    biped(c, hip=0.14, leg_x=0.05, knee=0.08, ankle=0.03, top=0.68, chest=0.22, neck=0.44, foot_len=0.05,
          sh=(0.13, 0.40), hand=(0.16, 0.24), arm_names=("canh", "", ""), hand_len=0.04)
    c.ellipsoid("than", "nguc", (0, 0, 0.32), (0.14, 0.13, 0.20), "woodpecker")
    c.ellipsoid("bung", "nguc", (0, 0.07, 0.29), (0.10, 0.08, 0.15), "wp_belly")
    c.cone("duoi", "hong", (0, -0.10, 0.20), (0, -0.16, 0.04), 0.05, "woodpecker", segs=6)
    c.ellipsoid("dau", "dau", (0, 0.01, 0.55), (0.11, 0.11, 0.10), "woodpecker")
    c.ellipsoid("mao", "dau", (0, -0.05, 0.64), (0.05, 0.07, 0.05), "comb", segs=8, rings=5)
    c.ellipsoid("mu", "dau", (0, 0.01, 0.61), (0.105, 0.10, 0.05), "road", segs=10, rings=6)
    c.box("mu_luoi", "dau", (0, 0.10, 0.60), (0.12, 0.06, 0.012), "road")
    c.cone("mo", "dau", (0, 0.09, 0.53), (0, 0.22, 0.52), 0.025, "metal", segs=6)
    c.eyes("dau", 0.05, 0.08, 0.56, 0.03, seg=6)
    c.box("tui", "nguc", (0.15, 0.03, 0.22), (0.05, 0.10, 0.09), "road", bevel=0.01)
    c.capsule("quai", "nguc", (0.15, 0.04, 0.27), (-0.10, 0.10, 0.44), 0.01, "road", segs=4, rings=4)

    def side(S, sx):
        c.ellipsoid(f"canh_{S}", f"canh_{S}", (sx * 0.145, -0.02, 0.32), (0.04, 0.10, 0.12), "woodpecker")
        wing_tip(c, S, sx, f"tay_{S}", (sx * 0.15, 0.0, 0.24), 0.03, "woodpecker")
        c.capsule(f"dui_{S}", f"dui_{S}", (sx * 0.05, 0, 0.15), (sx * 0.05, 0, 0.08), 0.02, "metal", segs=6, rings=4)
        c.capsule(f"goi_{S}", f"goi_{S}", (sx * 0.05, 0, 0.08), (sx * 0.05, 0, 0.03), 0.018, "metal", segs=6, rings=4)
        c.ellipsoid(f"chan_{S}", f"chan_{S}", (sx * 0.05, 0.03, 0.012), (0.025, 0.04, 0.012), "metal", segs=6, rings=4)
    c.sym(side)
    c.A.update(leg=0.45, leg_run=0.8, knee=0.5)
    return c


CHARACTERS = {
    "nv_cu": make_cu, "nv_trau": make_trau, "nv_tho": make_tho, "nv_ga": make_ga, "nv_co": make_co,
    "nv_vit": make_vit, "nv_kien": make_kien, "nv_kien_ba_khoang": make_kien_ba_khoang, "nv_soc": make_soc,
    "nv_ech": make_ech, "nv_ngua": make_ngua, "nv_chim_se": make_chim_se, "nv_vet": make_vet,
    "nv_hai_ly": make_hai_ly, "nv_nhim": make_nhim, "nv_go_kien": make_go_kien,
}


# ---------------------------------------------------------------- animation (thủ tục)
def anim_idle(c, t):
    a, H = c.A, c.H
    br = (1 - math.cos(TAU * t)) / 2  # 0 → 1 → 0
    s = math.sin(TAU * t)
    P = {"@hong": (0, 0, -0.008 * H * br),
         "nguc": [(X, -0.05 * br)],
         "dau": [(X, 0.06 * br), (Y, 0.05 * s)],
         "duoi": [(Z, a["tail"] * 0.6 * s)]}
    for name in ("co", "co1", "co2"):
        P[name] = [(X, 0.04 * br)]
    for S, sx in SIDES:
        P[f"vai_{S}"] = [(Y, -sx * 0.08 * br)]
        P[f"canh_{S}"] = [(Y, -sx * 0.10 * br)]
        P[f"khuyu_{S}"] = [(X, 0.10 * br)]
        P[f"tai_{S}"] = [(X, a["ear"] * 0.5 * math.sin(2 * TAU * t))]
        P[f"rau_{S}"] = [(X, a["ear"] * math.sin(2 * TAU * t + (0 if S == "R" else 0.0)))]
        P[f"giua_{S}"] = [(X, 0.08 * s)]
        # chân bù lại cho hông hạ xuống: giữ bàn chân trên sàn
        P[f"dui_{S}"] = [(X, 0.0)]
    return P


def anim_walk(c, t, run=False):
    a, H = c.A, c.H
    s = math.sin(TAU * t)
    L = a["leg_run"] if run else a["leg"]
    K = a["knee_run"] if run else a["knee"]
    Ar = a["arm_run"] if run else a["arm"]
    E = a["elbow_run"] if run else a["elbow"]
    P = {}
    if run:
        P["@hong"] = (0, 0, a["hop"] * H * abs(s))
        lean = -a["lean_run"]
    else:
        P["@hong"] = (0, 0, -a["bob"] * H * (1 - math.cos(2 * TAU * t)) / 2)
        lean = 0.0
    sway = a["sway"] * (1.5 if run else 1.0)
    P["hong"] = [(Z, sway * s), (Y, a["rock"] * s), (X, lean * 0.5)]
    P["nguc"] = [(Z, -sway * 1.6 * s), (X, lean * 0.6)]
    P["dau"] = [(X, -lean * 0.8 + a["nod"] * math.sin(2 * TAU * t))]
    P["duoi"] = [(Z, a["tail"] * s)]
    for name in ("co", "co1", "co2"):
        P[name] = [(X, a["neck"] * math.sin(2 * TAU * t))]
    for S, sx in SIDES:
        ph = s if S == "R" else -s
        has_knee = c.has(f"goi_{S}")
        P[f"dui_{S}"] = [(X, L * ph - lean * 0.5)]
        if has_knee:
            bend = K * max(0.0, -ph)  # gập gối khi chân ở phía sau (nhấc bàn chân)
            P[f"goi_{S}"] = [(X, -bend)]
            P[f"chan_{S}"] = [(X, -L * ph * 0.6 + bend * 0.8)]
        else:
            P[f"chan_{S}"] = [(X, -L * ph * 0.5 + 0.3 * max(0.0, -ph))]
        P[f"vai_{S}"] = [(X, -Ar * ph)]
        P[f"khuyu_{S}"] = [(X, (E if run else 0.0) + (0.0 if run else E) * max(0.0, -ph))]
        flap = a["wing"] * (2.0 if run else 1.0)
        P[f"canh_{S}"] = [(X, -Ar * 0.4 * ph), (Y, -sx * flap * abs(s))]
        P[f"tai_{S}"] = [(X, a["ear"] * (1.5 if run else 1.0) * math.sin(2 * TAU * t))]
        P[f"rau_{S}"] = [(X, a["ear"] * math.sin(2 * TAU * t))]
        P[f"giua_{S}"] = [(X, 0.25 * -ph)]
    return P


def anim_quad_idle(c, t):
    a = c.A
    br = (1 - math.cos(TAU * t)) / 2
    s = math.sin(TAU * t)
    return {"@hong": (0, 0, -0.006 * c.H * br), "nguc": [(X, 0.02 * br)],
            "co": [(X, 0.06 * br)], "dau": [(X, -0.04 * br), (Z, 0.05 * s)],
            "duoi": [(Z, a["tail"] * math.sin(2 * TAU * t)), (X, 0.1 * br)]}


def anim_quad_walk(c, t, run=False):
    a = c.A
    s = math.sin(TAU * t)
    L = a["leg_run"] if run else a["leg"]
    K = a["knee_run"] if run else a["knee"]
    P = {}
    if run:
        P["@hong"] = (0, 0, a["hop"] * c.H * abs(s))
        P["hong"] = [(X, 0.05 * math.sin(2 * TAU * t))]
    else:
        P["@hong"] = (0, 0, -a["bob"] * c.H * (1 - math.cos(2 * TAU * t)) / 2)
        P["hong"] = [(Y, 0.03 * s)]
    P["co"] = [(X, (0.12 if run else 0.06) * math.sin(2 * TAU * t))]
    P["dau"] = [(X, -0.04 * math.sin(2 * TAU * t))]
    P["duoi"] = [(Z, a["tail"] * s), (X, 0.25 if run else 0.0)]
    for S, sx in SIDES:
        # nước kiệu: trước-phải đi cùng sau-trái
        ph_front = s if S == "R" else -s
        ph_back = -ph_front
        for pos, ph in (("truoc", ph_front), ("sau", ph_back)):
            P[f"chan_{pos}_{S}"] = [(X, L * ph)]
            P[f"goi_{pos}_{S}"] = [(X, -K * max(0.0, -ph) if pos == "truoc" else K * 0.6 * max(0.0, ph))]
    return P


# ---------------------------------------------------------------- dựng trong Blender
def get_mat(key, cache):
    if key in cache:
        return cache[key]
    m = bpy.data.materials.new(f"m_{key}")
    col = hex_to_linear(PAL[key])
    m.diffuse_color = col
    m.roughness = 1.0
    m.metallic = 0.0
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    bsdf = None
    if nt is not None:
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            nt.nodes.clear()
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(bsdf.outputs[0], out.inputs[0])
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Roughness"].default_value = 1.0
        bsdf.inputs["Metallic"].default_value = 0.0
        for nm in ("Specular IOR Level", "Specular"):
            if nm in bsdf.inputs:
                bsdf.inputs[nm].default_value = 0.0
    cache[key] = m
    return m


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.armatures, bpy.data.actions,
                 bpy.data.cameras, bpy.data.lights, bpy.data.collections):
        for d in list(coll):
            coll.remove(d)


def build(c):
    clear_scene()
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.unit_settings.system = "METRIC"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"

    col = bpy.data.collections.new(c.name)
    scene.collection.children.link(col)
    arm_data = bpy.data.armatures.new(c.name + "_khung")
    arm_data.display_type = "STICK"
    arm = bpy.data.objects.new(c.name, arm_data)
    col.objects.link(arm)
    arm.show_in_front = True
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)

    bpy.ops.object.mode_set(mode="EDIT")
    ebs = {}
    for name, h, t, p in c.bones:
        eb = arm_data.edit_bones.new(name)
        eb.head, eb.tail, eb.roll = h, t, 0.0
        ebs[name] = eb
    for name, h, t, p in c.bones:
        if p:
            ebs[name].parent = ebs[p]
            ebs[name].use_connect = False
        # khớp phụ (điểm gắn đồ) không biến dạng gì, đánh dấu để Godot vẫn có
        ebs[name].use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")

    cache = {}
    tris = 0
    for part in c.parts:
        me = bpy.data.meshes.new(f"{c.name}_{part.name}")
        part.bm.to_mesh(me)
        part.bm.free()
        if part.smooth:
            me.shade_smooth()
        else:
            me.shade_flat()
        me.materials.append(get_mat(part.mat, cache))
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        ob = bpy.data.objects.new(f"{c.name}_{part.name}", me)
        col.objects.link(ob)
        bone = arm_data.bones[part.bone]
        pivot = bone.head_local.copy()
        me.transform(Matrix.Translation(-pivot))  # gốc mảnh đặt ở khớp xoay
        ob.parent = arm
        ob.parent_type = "BONE"
        ob.parent_bone = part.bone
        tail_frame = bone.matrix_local @ Matrix.Translation((0, bone.length, 0))
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.matrix_basis = tail_frame.inverted() @ Matrix.Translation(pivot)

    # --- animation
    ad = arm.animation_data_create()
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    if c.kind == "quad":
        anims = [("idle", lambda t: anim_quad_idle(c, t), c.A["idle_keys"]),
                 ("walk", lambda t: anim_quad_walk(c, t), c.A["walk_keys"]),
                 ("run", lambda t: anim_quad_walk(c, t, run=True), c.A["run_keys"])]
    else:
        anims = [("idle", lambda t: anim_idle(c, t), c.A["idle_keys"]),
                 ("walk", lambda t: anim_walk(c, t), c.A["walk_keys"]),
                 ("run", lambda t: anim_walk(c, t, run=True), c.A["run_keys"])]
    rest3 = {pb.name: pb.bone.matrix_local.to_3x3() for pb in arm.pose.bones}
    actions = []
    for aname, fn, nkeys in anims:
        act = bpy.data.actions.new(f"{aname}-loop")
        ad.action = act
        for i in range(nkeys + 1):
            t = i / nkeys
            frame = i * STEP
            P = fn(t)
            for pb in arm.pose.bones:
                M = rest3[pb.name]
                Mi = M.inverted()
                q = Quaternion()
                for ax, ang in P.get(pb.name, []):
                    if abs(ang) < 1e-9:
                        continue
                    q = Quaternion(Mi @ Vector(ax), ang) @ q
                pb.rotation_quaternion = q
                loc = P.get("@" + pb.name)
                pb.location = (Mi @ Vector(loc)) if loc else Vector((0, 0, 0))
                pb.keyframe_insert("rotation_quaternion", frame=frame, group=pb.name)
                pb.keyframe_insert("location", frame=frame, group=pb.name)
        act.use_fake_user = True
        act.use_frame_range = True
        act.frame_start = 0
        act.frame_end = nkeys * STEP
        actions.append(act)
        ad.action = None
    for act in actions:
        tr = ad.nla_tracks.new()
        tr.name = act.name
        tr.strips.new(act.name, 0, act)
        tr.mute = True
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    scene.frame_start, scene.frame_end = 0, c.A["walk_keys"] * STEP
    return arm, actions, tris


def anglicize(c, arm):
    """Đổi tên khớp, mảnh, mesh, rig sang tiếng Anh. Đổi tên bone qua RNA nên đường dẫn
    trong action (pose.bones["..."]) được Blender tự sửa theo."""
    for b in arm.data.bones:
        b.name = naming.part(b.name, "character")
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and ob.name.startswith(c.name + "_"):
            ob.name = naming.full(ob.name, "character")
            ob.data.name = ob.name
    for col in bpy.data.collections:
        if col.name == c.name:
            col.name = naming.full(c.name, "character")
    arm.data.name = naming.full(arm.data.name, "character")
    arm.name = naming.full(c.name, "character")


def export(c, arm, actions, out_dir):
    path = os.path.join(out_dir, f"{naming.full(c.name, 'character')}.glb")
    ad = arm.animation_data
    for tr in ad.nla_tracks:
        tr.mute = False
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=False, export_yup=True, export_apply=True,
        export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=False,
        export_frame_step=1, export_optimize_animation_size=False, export_cameras=False, export_lights=False,
        export_def_bones=False, export_materials="EXPORT",
    )
    for tr in ad.nla_tracks:
        tr.mute = True
    return path


def preview(c, arm, actions, out_dir):
    """Ảnh xem nhanh: tư thế gốc + 1 khung đi bộ, nhìn 3/4 trước."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.object_outline_color = hex_to_linear(PAL["ink"])[:3]
    sh.show_cavity = False
    world = bpy.data.worlds.new("nen")
    world.color = hex_to_linear("FAF6EC")[:3]
    scene.world = world
    scene.render.resolution_x, scene.render.resolution_y = 640, 720
    scene.render.film_transparent = False
    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    W = c.H * (1.15 if c.kind == "quad" else 1.0)
    cam_data.ortho_scale = max(c.H, W) * 1.25
    cam = bpy.data.objects.new("cam_xem_truoc", cam_data)
    scene.collection.objects.link(cam)
    target = Vector((0, 0, c.H * 0.47))
    d = Vector((0.75, 1.0, 0.35)).normalized()
    cam.location = target + d * (c.H * 4)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    ad = arm.animation_data
    shots = []
    en = naming.full(c.name, "character")
    for label, act, frame in (("rest", None, 0), ("walk", actions[1], 3 * STEP), ("run", actions[2], 2 * STEP)):
        ad.action = act
        scene.frame_set(frame)
        if act is None:
            for pb in arm.pose.bones:
                pb.rotation_quaternion = Quaternion()
                pb.location = (0, 0, 0)
        fp = os.path.join(OUT_ROOT, "_preview", f"{en}_{label}.png")
        scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        shots.append(fp)
    ad.action = None
    scene.frame_set(0)
    return shots


def run_one(name):
    c = CHARACTERS[name]()
    en = naming.full(name, "character")
    out_dir = os.path.join(OUT_ROOT, en)
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(os.path.join(OUT_ROOT, "_preview"), exist_ok=True)
    arm, actions, tris = build(c)
    anglicize(c, arm)
    glb = export(c, arm, actions, out_dir)
    preview(c, arm, actions, out_dir)
    blend_dir = os.path.join(OUT_ROOT, "_blend")  # có .gdignore: Godot không import .blend
    os.makedirs(blend_dir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(blend_dir, f"{en}.blend"), compress=True)
    bak = os.path.join(blend_dir, f"{en}.blend1")
    if os.path.exists(bak):
        os.remove(bak)
    print(f"[OK] {name} -> {en}: {len(c.bones)} khớp, {len(c.parts)} mảnh, {tris} tam giác "
          f"(ngân sách {c.budget}){'  <-- VƯỢT NGÂN SÁCH' if tris > c.budget else ''} -> {glb}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    rev = {v: k for k, v in naming.CHARACTERS.items()}  # nhận cả tên tiếng Anh: chr_owl
    names = list(CHARACTERS) if argv == ["all"] else [rev.get(a, a) for a in argv]
    for n in names:
        run_one(n)
