"""Dựng bộ asset môi trường (văn phòng, xưởng, thành phố) theo design doc
design-docs/thiet-ke-2d-asset-game-hoc-vulkan.pptx, cùng phong cách với dàn nhân vật
(dùng chung hình khối và bảng màu trong characters/_tools/build_characters.py).

Chạy:
    blender -b --factory-startup -P assets/environment/_tools/build_env.py -- office
    blender -b --factory-startup -P assets/environment/_tools/build_env.py -- factory
    blender -b --factory-startup -P assets/environment/_tools/build_env.py -- city
    blender -b --factory-startup -P assets/environment/_tools/build_env.py -- all

Quy tắc (slide "Quy tắc dựng 3D"):
  * 1 đơn vị = 1 m, Y lên trong glTF; mặt trước nhìn về -Z của Godot (+Y trong Blender).
  * Gốc: đồ sàn ở giữa đáy, đồ tường ở mặt áp tường (y = 0), đồ cầm ở chỗ nắm.
  * Mảnh cần chuyển động (ngăn kéo, cánh cửa, kim đồng hồ, con dấu...) là mesh rời, gốc ở khớp xoay.
  * Vật liệu phẳng, chỉ màu nền. Chữ trên biển sẽ là decal (đợt sau): ở đây chỉ dựng tấm biển.
  * Trong script dùng tên gốc (ph_, tm_, ct_, tp_); file và node xuất ra mang tên tiếng Anh
    theo _shared_tools/naming.py (office_, factory_, city_).
"""
import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "characters", "_tools"))
import build_characters as bc  # noqa: E402
import naming  # noqa: E402  (đã có trong sys.path nhờ build_characters)

OUT = os.path.join(ROOT, "environment")

bc.PAL.update(
    floor="C9B593", lacquer="9C4A35", horn="E9DEC8", hoof="4A4E5A",
    buffer="3D86C6", buffer_lt="A8C9E6", image="47A97A", image_lt="B2DCC4",
    grass="A9BD7A", leaf="93AD67", leaf_dk="6F8A4E", blossom="E39A86",
    wall_sand="E3CFA6", wall_sky="C9D6DE", wall_rose="E6C8BE", roof_dk="5E6470", roof_nt="7D8CA3",
    ink_white="FFFBF2", ink_coal="4A3F3A", ink_rose="E0457E", ink_turmeric="FFE08A",
    ink_lime="B8D65A", ink_sky="8CCBEA", ink_lavender="9C8AD6", duck="F3E1A8",
)


class Prop(bc.Char):
    """Một asset tĩnh: các mảnh (piece) là mesh rời con của 1 node gốc."""

    def __init__(self, name, budget, segs=12, rings=8):
        super().__init__(name, 1.0, budget, segs=segs, rings=rings, kind="prop")
        self.pivots = {}

    def piece(self, name, pivot):
        self.pivots[name] = Vector(pivot)

    def _n(self):
        return f"p{len(self.parts)}"

    def bx(self, piece, a, b, mat, bevel=0.0, rot=(0, 0, 0)):
        a, b = Vector(a), Vector(b)
        size = b - a
        bevel = min(bevel, 0.4 * min(size))
        self.box(self._n(), piece, (a + b) / 2, size, mat, rot=rot, bevel=bevel)

    def sph(self, piece, center, radii, mat, **kw):
        if not isinstance(radii, (tuple, list)):
            radii = (radii, radii, radii)
        self.ellipsoid(self._n(), piece, center, radii, mat, **kw)

    def cap(self, piece, p1, p2, r, mat, **kw):
        self.capsule(self._n(), piece, p1, p2, r, mat, **kw)

    def cn(self, piece, base, tip, r, mat, **kw):
        self.cone(self._n(), piece, base, tip, r, mat, **kw)

    def cy(self, piece, p1, p2, r, mat, segs=None):
        """Trụ tròn từ p1 tới p2."""
        self.cone(self._n(), piece, p1, p2, r, mat, segs=segs or self.segs, r_tip=r, smooth=False)

    def extrude(self, piece, pts, a0, a1, mat, axis="y"):
        """Đa giác lồi pts (u, z) đùn theo trục y (u = x) hoặc trục x (u = y)."""
        bm = bmesh.new()

        def V(u, z, a):
            return (u, a, z) if axis == "y" else (a, u, z)
        f0 = [bm.verts.new(V(u, z, a0)) for u, z in pts]
        f1 = [bm.verts.new(V(u, z, a1)) for u, z in pts]
        bm.faces.new(f0[::-1])
        bm.faces.new(f1)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((f0[i], f0[j], f1[j], f1[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self._add(self._n(), piece, bm, mat, False)


# =====================================================================
# VĂN PHÒNG (phòng hiệu trưởng): ph_*
# =====================================================================
def ph_ban_hieu_truong():
    p = Prop("ph_ban_hieu_truong", 800)
    p.bx("than", (-0.9, -0.45, 0.72), (0.9, 0.45, 0.76), "wood_dk", bevel=0.012)
    for S, sx in bc.SIDES:
        x0, x1 = sorted((sx * 0.45, sx * 0.88))
        p.bx("than", (x0, -0.42, 0.0), (x1, 0.42, 0.72), "wood", bevel=0.01)
        for i, (z0, z1) in enumerate(((0.49, 0.69), (0.27, 0.47), (0.05, 0.25))):
            pc = f"ngan_keo_{S}{i + 1}"
            p.piece(pc, ((x0 + x1) / 2, 0.44, (z0 + z1) / 2))
            p.bx(pc, (x0 + 0.03, 0.42, z0), (x1 - 0.03, 0.45, z1), "wood", bevel=0.008)
            p.bx(pc, (x0 + 0.05, 0.06, z0 + 0.02), (x1 - 0.05, 0.42, z1 - 0.04), "wood_dk")
            xc = (x0 + x1) / 2
            p.bx(pc, (xc - 0.06, 0.45, (z0 + z1) / 2 - 0.012), (xc + 0.06, 0.47, (z0 + z1) / 2 + 0.012), "brass")
    p.bx("than", (-0.45, -0.40, 0.25), (0.45, -0.36, 0.72), "wood")
    p.bx("than", (-0.45, 0.36, 0.60), (0.45, 0.41, 0.72), "wood")
    p.bx("bien_ten", (-0.22, 0.41, 0.62), (0.22, 0.425, 0.70), "office")
    return p


def ph_ghe_banh():
    p = Prop("ph_ghe_banh", 800)
    for x in (-0.25, 0.25):
        for y in (-0.22, 0.22):
            p.cy("than", (x, y, 0.0), (x, y, 0.40), 0.03, "wood_dk", segs=8)
    p.bx("than", (-0.31, -0.28, 0.40), (0.31, 0.28, 0.52), "office", bevel=0.03)
    p.bx("than", (-0.26, -0.18, 0.52), (0.26, 0.26, 0.57), "office_lt", bevel=0.02)
    p.bx("than", (-0.31, -0.30, 0.52), (0.31, -0.18, 1.06), "office", bevel=0.03)
    p.bx("than", (-0.24, -0.18, 0.60), (0.24, -0.16, 0.98), "office_lt", bevel=0.01)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.30, sx * 0.37))
        p.bx("than", (x0, -0.28, 0.52), (x1, 0.24, 0.68), "wood_dk", bevel=0.015)
        p.bx("than", (x0 - 0.01, -0.29, 0.68), (x1 + 0.01, 0.27, 0.71), "wood_dk", bevel=0.01)
    return p


def ph_tu_sach():
    p = Prop("ph_tu_sach", 800)
    W, D, H = 1.1, 0.36, 1.9
    p.bx("than", (-0.55, -0.18, 0), (-0.52, 0.18, H), "wood_dk")
    p.bx("than", (0.52, -0.18, 0), (0.55, 0.18, H), "wood_dk")
    p.bx("than", (-0.55, -0.18, H - 0.04), (0.55, 0.19, H), "wood_dk")
    p.bx("than", (-0.52, -0.18, 0), (0.52, 0.18, 0.07), "wood_dk")
    p.bx("than", (-0.52, -0.18, 0.07), (0.52, -0.16, H - 0.04), "wood")
    shelves = [0.07, 0.43, 0.79, 1.15, 1.51]
    for z in shelves[1:]:
        p.bx("than", (-0.52, -0.16, z - 0.025), (0.52, 0.17, z), "wood_dk")
    cols = ["paper", "factory_lt", "descriptor", "buffer", "paper", "factory_lt", "buffer", "paper"]
    rnd = random.Random(3)
    for t, z in enumerate(shelves):  # sách là 1 mesh liền theo từng tầng
        pc = f"sach_tang{t + 1}"
        x = -0.50
        k = t
        while x < 0.40:
            w = rnd.uniform(0.06, 0.10)
            h = rnd.uniform(0.22, 0.30)
            p.bx(pc, (x, -0.14, z), (x + w, 0.12, z + h), cols[k % len(cols)])
            x += w + 0.004
            k += 1
    return p


def ph_tu_ho_so():
    p = Prop("ph_tu_ho_so", 800)
    p.bx("than", (-0.25, -0.30, 0), (0.25, 0.30, 1.32), "metal", bevel=0.015)
    for i in range(4):
        z0 = 0.05 + i * 0.315
        z1 = z0 + 0.28
        pc = f"ngan_{i + 1}"
        p.piece(pc, (0, 0.31, (z0 + z1) / 2))
        p.bx(pc, (-0.22, 0.29, z0), (0.22, 0.32, z1), "metal", bevel=0.008)
        p.bx(pc, (-0.20, 0.0, z0 + 0.02), (0.20, 0.29, z1 - 0.05), "roof_nt")
        p.bx(pc, (-0.07, 0.32, z1 - 0.08), (0.07, 0.325, z1 - 0.03), "paper")
        p.bx(pc, (-0.08, 0.32, z0 + 0.08), (0.08, 0.35, z0 + 0.11), "slate", bevel=0.005)
    return p


def ph_ban_soat_giay():
    p = Prop("ph_ban_soat_giay", 800)
    p.bx("than", (-0.5, -0.3, 0.06), (0.5, 0.3, 0.9), "wood", bevel=0.015)
    p.bx("than", (-0.47, -0.27, 0.0), (0.47, 0.27, 0.06), "wood_dk")
    p.bx("than", (-0.53, -0.33, 0.9), (0.53, 0.33, 0.94), "wood_dk", bevel=0.01)
    p.bx("bien_ten", (-0.32, 0.30, 0.55), (0.32, 0.315, 0.76), "office", bevel=0.005)
    return p


def ph_khay_con_dau():
    p = Prop("ph_khay_con_dau", 800)
    p.bx("than", (-0.15, -0.10, 0), (0.15, 0.10, 0.02), "wood_dk", bevel=0.004)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.15, sx * 0.135))
        p.bx("than", (x0, -0.10, 0.02), (x1, 0.10, 0.035), "wood_dk")
        y0, y1 = sorted((sx * 0.10, sx * 0.085))
        p.bx("than", (-0.15, y0, 0.02), (0.15, y1, 0.035), "wood_dk")
    p.bx("than", (-0.12, -0.075, 0.02), (0.12, 0.075, 0.03), "lacquer")
    p.piece("con_dau", (0, 0, 0.03))  # nhấc ra được
    p.bx("con_dau", (-0.04, -0.03, 0.03), (0.04, 0.03, 0.06), "wood_dk", bevel=0.005)
    p.cy("con_dau", (0, 0, 0.06), (0, 0, 0.12), 0.012, "wood", segs=8)
    p.sph("con_dau", (0, 0, 0.135), 0.025, "wood", segs=10, rings=7)
    return p


def ph_chong_phieu():
    p = Prop("ph_chong_phieu", 800)
    rnd = random.Random(5)
    for i in range(5):  # số tờ đổi theo số lệnh đang chờ: mỗi tờ là 1 mảnh
        pc = f"to_{i + 1}"
        z = i * 0.009
        p.piece(pc, (0, 0, z))
        dx, dy = rnd.uniform(-0.01, 0.01), rnd.uniform(-0.008, 0.008)
        p.bx(pc, (-0.15 + dx, -0.105 + dy, z), (0.15 + dx, 0.105 + dy, z + 0.008), "command",
             rot=(0, 0, rnd.uniform(-2, 2)))
    return p


def ph_den_ban():
    p = Prop("ph_den_ban", 800)
    p.cy("than", (0, 0, 0), (0, 0, 0.025), 0.09, "brass", segs=12)
    p.cap("than", (0, 0, 0.02), (0.04, 0, 0.30), 0.013, "brass", segs=8, rings=4)
    p.cap("than", (0.04, 0, 0.30), (0.13, 0, 0.44), 0.013, "brass", segs=8, rings=4)
    p.cn("than", (0.15, 0, 0.36), (0.15, 0, 0.47), 0.11, "office", segs=10, r_tip=0.05, smooth=False)
    p.sph("than", (0.15, 0, 0.36), 0.035, "ink_turmeric", segs=8, rings=5)
    return p


def ph_ong_but():
    p = Prop("ph_ong_but", 800)
    p.cy("than", (0, 0, 0), (0, 0, 0.11), 0.05, "office", segs=8)
    for (x, y, col, tx) in ((-0.02, 0.0, "command", -0.05), (0.0, -0.015, "horn", 0.0), (0.02, 0.01, "buffer", 0.04)):
        p.cap("than", (x, y, 0.03), (x + tx, y, 0.22), 0.011, col, segs=6, rings=4)
    return p


def ph_dong_ho():
    p = Prop("ph_dong_ho", 800)  # đồ tường: gốc ở tâm mặt áp tường
    p.cy("than", (0, 0, 0), (0, 0.05, 0), 0.20, "wood_dk", segs=12)
    p.cy("than", (0, 0.05, 0), (0, 0.056, 0), 0.17, "paper", segs=12)
    for i in range(12):
        a = math.radians(i * 30)
        L = 0.03 if i % 3 == 0 else 0.018
        c = Vector((math.sin(a) * 0.145, 0.058, math.cos(a) * 0.145))
        p.box(p._n(), "than", c, (0.008, 0.004, L), "ink", rot=(0, i * 30, 0))
    p.piece("kim_gio", (0, 0.06, 0))
    p.piece("kim_phut", (0, 0.065, 0))
    a = math.radians(120)
    d = Vector((math.sin(a), 0, math.cos(a)))
    p.box(p._n(), "kim_gio", Vector((0, 0.06, 0)) + d * 0.045, (0.014, 0.004, 0.09), "office", rot=(0, 120, 0))
    p.box(p._n(), "kim_phut", (0, 0.065, 0.065), (0.01, 0.004, 0.13), "office")
    p.cy("kim_phut", (0, 0.06, 0), (0, 0.07, 0), 0.014, "office", segs=8)
    return p


def ph_chau_cay():
    p = Prop("ph_chau_cay", 800)
    p.cn("than", (0, 0, 0), (0, 0, 0.25), 0.12, "school", segs=10, r_tip=0.16, smooth=False)
    p.cy("than", (0, 0, 0.24), (0, 0, 0.28), 0.17, "school", segs=10)
    p.cy("than", (0, 0, 0.28), (0, 0, 0.285), 0.15, "wood_dk", segs=10)
    p.sph("than", (0, 0, 0.45), 0.15, "leaf", segs=10, rings=7)
    p.sph("than", (-0.10, 0.06, 0.55), 0.11, "leaf_dk", segs=10, rings=7)
    p.sph("than", (0.07, -0.04, 0.63), 0.12, "leaf", segs=10, rings=7)
    return p


def ph_gia_treo_mu():
    p = Prop("ph_gia_treo_mu", 800)
    p.sph("than", (0, 0, 0.0), (0.2, 0.2, 0.05), "wood_dk", segs=12, rings=6)
    p.cy("than", (0, 0, 0), (0, 0, 1.78), 0.025, "wood_dk", segs=8)
    p.sph("than", (0, 0, 1.80), 0.04, "brass", segs=8, rings=6)
    for i in range(4):
        a = math.radians(45 + i * 90)
        p.cap("than", (0, 0, 1.62), (math.cos(a) * 0.14, math.sin(a) * 0.14, 1.72), 0.012, "brass", segs=6, rings=4)
    return p


def ph_ghe_cho():
    p = Prop("ph_ghe_cho", 800)
    for x in (-0.55, 0.55):
        p.bx("than", (x - 0.03, 0.10, 0), (x + 0.03, 0.16, 0.42), "wood_dk")
        p.bx("than", (x - 0.03, -0.19, 0), (x + 0.03, -0.13, 0.85), "wood_dk")
    for y in (-0.16, -0.03, 0.10):
        p.bx("than", (-0.6, y - 0.055, 0.42), (0.6, y + 0.055, 0.45), "wood", bevel=0.008)
    for z in (0.55, 0.72):
        p.bx("than", (-0.6, -0.20, z), (0.6, -0.16, z + 0.08), "wood", bevel=0.008)
    return p


def ph_tham():
    p = Prop("ph_tham", 800)
    p.bx("than", (-1.2, -0.8, 0), (1.2, 0.8, 0.01), "office")
    i, w, z0, z1 = 0.14, 0.025, 0.01, 0.012
    p.bx("than", (-1.2 + i, -0.8 + i, z0), (1.2 - i, -0.8 + i + w, z1), "brass")
    p.bx("than", (-1.2 + i, 0.8 - i - w, z0), (1.2 - i, 0.8 - i, z1), "brass")
    p.bx("than", (-1.2 + i, -0.8 + i, z0), (-1.2 + i + w, 0.8 - i, z1), "brass")
    p.bx("than", (1.2 - i - w, -0.8 + i, z0), (1.2 - i, 0.8 - i, z1), "brass")
    return p


def ph_cua_ra_vao():
    p = Prop("ph_cua_ra_vao", 800)  # đồ tường: gốc ở giữa đáy, mặt tường y = 0
    p.bx("khung", (-0.52, -0.12, 0), (-0.45, 0.03, 2.17), "wood_dk")
    p.bx("khung", (0.45, -0.12, 0), (0.52, 0.03, 2.17), "wood_dk")
    p.bx("khung", (-0.52, -0.12, 2.10), (0.52, 0.03, 2.17), "wood_dk")
    p.piece("canh", (-0.44, -0.04, 0))  # xoay quanh bản lề
    p.bx("canh", (-0.44, -0.06, 0.0), (0.44, -0.02, 2.09), "wood")
    p.bx("canh", (-0.32, -0.02, 0.22), (0.32, -0.01, 0.98), "wood_dk")
    p.bx("canh", (-0.32, -0.02, 1.10), (0.32, -0.01, 1.66), "wood_dk")
    p.bx("canh", (-0.30, -0.02, 1.80), (0.30, -0.005, 1.98), "office")
    p.sph("canh", (0.36, 0.0, 1.0), 0.03, "brass", segs=8, rings=6)
    return p


def ph_cua_so():
    p = Prop("ph_cua_so", 800)  # gốc giữa mép dưới, mặt tường y = 0
    W, H, t = 1.2, 1.1, 0.06
    p.bx("than", (-W / 2, -0.12, 0), (-W / 2 + t, 0.02, H), "wood_dk")
    p.bx("than", (W / 2 - t, -0.12, 0), (W / 2, 0.02, H), "wood_dk")
    p.bx("than", (-W / 2, -0.12, H - t), (W / 2, 0.02, H), "wood_dk")
    p.bx("than", (-W / 2, -0.12, 0), (W / 2, 0.02, t), "wood_dk")
    p.bx("than", (-0.025, -0.10, t), (0.025, 0.0, H - t), "wood_dk")
    p.bx("kinh", (-W / 2 + t, -0.055, t), (W / 2 - t, -0.045, H - t), "glass")
    p.bx("than", (-W / 2 - 0.05, -0.04, -0.04), (W / 2 + 0.05, 0.09, 0.0), "wood", bevel=0.01)
    return p


def ph_san_go_1m():
    p = Prop("ph_san_go_1m", 800)  # mặt sàn ở z = 0, lát lặp lại
    p.bx("than", (-0.5, -0.5, -0.04), (0.5, 0.5, 0.0), "floor")
    for y in (-0.25, 0.0, 0.25):
        p.bx("than", (-0.5, y - 0.004, -0.002), (0.5, y + 0.004, 0.001), "wood")
    return p


def ph_tuong_1m():
    p = Prop("ph_tuong_1m", 800)  # mặt tường ở y = 0, tường dày 10 cm, cao 2,6 m
    p.bx("than", (-0.5, -0.10, 0), (0.5, 0.0, 2.6), "cream")
    p.bx("than", (-0.5, -0.10, 0.08), (0.5, 0.012, 0.90), "office")
    p.bx("than", (-0.5, -0.10, 0.90), (0.5, 0.022, 0.94), "wood_dk")
    p.bx("than", (-0.5, -0.10, 0.0), (0.5, 0.018, 0.08), "wood_dk")
    return p


def ph_may_dien_bao():
    p = Prop("ph_may_dien_bao", 800)
    p.bx("than", (-0.20, -0.12, 0), (0.20, 0.12, 0.04), "wood", bevel=0.008)
    for x in (-0.13, -0.05):
        p.cy("than", (x, -0.04, 0.04), (x, -0.04, 0.14), 0.033, "brass", segs=10)
    p.bx("than", (-0.17, -0.07, 0.14), (-0.01, -0.01, 0.16), "metal", bevel=0.004)
    p.piece("phim", (0.02, 0.04, 0.065))  # phím gõ bập bênh được
    p.bx("phim", (0.0, 0.025, 0.06), (0.16, 0.055, 0.072), "brass")
    p.cy("phim", (0.15, 0.04, 0.072), (0.15, 0.04, 0.09), 0.018, "ink", segs=10)
    p.bx("than", (0.01, 0.03, 0.04), (0.03, 0.05, 0.06), "metal")
    p.bx("bang_giay", (0.20, -0.02, 0.04), (0.38, 0.02, 0.043), "paper")
    return p


def ph_bang_tuong():
    p = Prop("ph_bang_tuong", 800)  # đồ tường: gốc ở giữa mép dưới mặt áp tường
    p.bx("than", (-0.5, 0.0, 0.04), (0.5, 0.035, 0.76), "wood_dk", bevel=0.008)
    p.bx("than", (-0.45, 0.035, 0.09), (0.45, 0.045, 0.71), "slate")
    p.bx("than", (-0.32, 0.0, 0.0), (0.32, 0.09, 0.03), "wood", bevel=0.005)
    p.cap("than", (0.05, 0.06, 0.04), (0.14, 0.06, 0.04), 0.008, "paper", segs=6, rings=4)
    return p


OFFICE = [ph_ban_hieu_truong, ph_ghe_banh, ph_tu_sach, ph_tu_ho_so, ph_ban_soat_giay, ph_khay_con_dau,
          ph_chong_phieu, ph_den_ban, ph_ong_but, ph_dong_ho, ph_chau_cay, ph_gia_treo_mu, ph_ghe_cho,
          ph_tham, ph_cua_ra_vao, ph_cua_so, ph_san_go_1m, ph_tuong_1m, ph_may_dien_bao, ph_bang_tuong]


# =====================================================================
# XƯỞNG: trạm máy tm_* và công trình ct_xuong_*
# =====================================================================
def _cabinet(p, w=0.9, d=0.7, h=0.95, body="factory", front="metal", sign=True, legs=True):
    """Thân máy chung: tủ thép trên 4 chân thấp, mặt trước bọc kim loại, có biển giấy."""
    z0 = 0.08 if legs else 0.0
    if legs:
        for x in (-w / 2 + 0.06, w / 2 - 0.06):
            for y in (-d / 2 + 0.06, d / 2 - 0.06):
                p.cy("than", (x, y, 0), (x, y, z0), 0.04, "hoof", segs=8)
    p.bx("than", (-w / 2, -d / 2, z0), (w / 2, d / 2, h), body, bevel=0.02)
    p.bx("than", (-w / 2 + 0.04, d / 2 - 0.01, z0 + 0.04), (w / 2 - 0.04, d / 2 + 0.015, h - 0.04), front,
         bevel=0.01)
    if sign:
        p.bx("bien", (-0.18, d / 2 + 0.015, h - 0.42), (0.18, d / 2 + 0.025, h - 0.14), "paper", bevel=0.005)
    return z0


def _gate(name, kiosk_window="glass"):
    p = Prop(name, 3000)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.68, sx * 0.82))
        p.bx("khung", (x0, -0.15, 0), (x1, 0.15, 2.6), "factory", bevel=0.015)
    p.bx("khung", (-0.82, -0.15, 2.3), (0.82, 0.15, 2.6), "factory", bevel=0.015)
    p.bx("bien", (-0.50, 0.15, 2.36), (0.50, 0.17, 2.54), "factory_lt")
    for S, sx in bc.SIDES:
        pc = f"canh_{S}"
        p.piece(pc, (sx * 0.67, 0, 0))  # xoay quanh bản lề ở cột
        x0, x1 = sorted((sx * 0.005, sx * 0.67))
        p.bx(pc, (x0, -0.03, 0.0), (x1, 0.03, 2.28), "wood")
        p.bx(pc, (x0 + 0.08, 0.03, 0.15), (x1 - 0.08, 0.04, 1.15), "wood_dk")
        p.bx(pc, (x0 + 0.08, 0.03, 1.30), (x1 - 0.08, 0.04, 2.15), "wood_dk")
    p.bx("canh_R", (0.20, 0.04, 1.62), (0.46, 0.05, 1.95), "paper")
    # quầy ếch đóng dấu bên phải
    p.bx("quay", (0.95, -0.30, 0), (1.55, 0.30, 0.90), "wood", bevel=0.012)
    p.bx("quay", (0.92, -0.30, 0.88), (1.58, 0.42, 0.92), "wood_dk")
    for x in (0.96, 1.54):
        p.bx("quay", (x - 0.02, -0.28, 0.92), (x + 0.02, 0.28, 1.30), "factory")
    p.bx("quay", (0.98, 0.20, 0.95), (1.52, 0.22, 1.28), kiosk_window)
    p.bx("quay", (0.90, -0.36, 1.28), (1.60, 0.36, 1.36), "factory", bevel=0.01)
    return p


def tm_cua_in():
    return _gate("tm_cua_in")


def tm_cua_cho_hang():
    p = _gate("tm_cua_cho_hang")
    p.bx("than", (-0.55, 0.30, 0.0), (-0.15, 0.70, 0.30), "wood", bevel=0.01)  # thùng hàng chờ
    p.bx("than", (-0.50, 0.35, 0.30), (-0.20, 0.65, 0.55), "wood_dk", bevel=0.01)
    return p


def tm_tram_cam_ghim():
    p = Prop("tm_tram_cam_ghim", 3000)
    _cabinet(p)
    p.cn("than", (-0.22, 0.0, 1.30), (-0.22, 0.0, 0.97), 0.16, "buffer", segs=12, r_tip=0.03, smooth=False)
    p.bx("than", (0.0, -0.22, 0.95), (0.38, 0.22, 1.00), "buffer_lt", bevel=0.01)
    for i, (x, y) in enumerate(((0.10, -0.08), (0.22, 0.06), (0.30, -0.10))):
        p.cy("than", (x, y, 1.0), (x, y, 1.10), 0.008, "metal", segs=6)
        p.sph("than", (x, y, 1.11), 0.022, "brass", segs=8, rings=6)
    return p


def tm_may_bo_mat():
    p = Prop("tm_may_bo_mat", 3000)
    _cabinet(p)
    for x, ang in ((-0.18, 0), (0.12, 12)):
        p.cyl(p._n(), "than", (x, 0.0, 1.08), 0.14, 0.02, "paper", rot=(90, ang, 0), segs=3)
    p.bx("than", (-0.30, 0.25, 0.92), (0.30, 0.36, 0.95), "metal")
    p.sph("than", (0.34, 0.36, 0.25), 0.03, "brass", segs=8, rings=6)
    return p


def tm_may_cang_day():
    p = Prop("tm_may_cang_day", 3000)
    _cabinet(p, h=0.78)
    for x in (-0.42, 0.42):
        for y in (-0.32, 0.32):
            p.bx("than", (x - 0.025, y - 0.025, 0.78), (x + 0.025, y + 0.025, 1.22), "factory")
    p.bx("than", (-0.47, -0.37, 1.20), (0.47, 0.37, 1.30), "factory", bevel=0.015)
    pegs = [(-0.25, 0.86), (0.25, 0.86), (0.0, 1.14)]
    for x, z in pegs:
        p.cy("than", (x, -0.1, z), (x, 0.1, z), 0.025, "brass", segs=8)
    for i in range(3):
        (x0, z0), (x1, z1) = pegs[i], pegs[(i + 1) % 3]
        p.cap("than", (x0, 0, z0), (x1, 0, z1), 0.006, "image_lt", segs=4, rings=4)
    p.bx("than", (-0.38, -0.28, 0.79), (0.38, 0.28, 0.80), "image_lt")
    return p


def tm_tram_ve_bia():
    p = Prop("tm_tram_ve_bia", 3000)
    p.bx("than", (-0.65, -0.38, 0.78), (0.65, 0.38, 0.83), "wood", bevel=0.01)
    for x in (-0.58, 0.58):
        for y in (-0.31, 0.31):
            p.bx("than", (x - 0.03, y - 0.03, 0), (x + 0.03, y + 0.03, 0.78), "wood_dk")
    inks = ["ink_white", "ink_coal", "ink_rose", "ink_turmeric", "ink_lime", "ink_sky", "ink_lavender"]
    for i, col in enumerate(inks):
        x = -0.55 + i * 0.09
        p.cy("than", (x, 0.22, 0.83), (x, 0.22, 0.91), 0.035, col, segs=8)
        p.cy("than", (x, 0.22, 0.91), (x, 0.22, 0.925), 0.03, "wood_dk", segs=8)
    # giá vẽ với tranh mẫu (texture)
    p.bx("than", (-0.08, -0.25, 0.83), (-0.05, -0.22, 1.35), "wood_dk", rot=(-12, 0, 0))
    p.bx("tranh_mau", (-0.30, -0.24, 0.98), (0.18, -0.21, 1.40), "image_lt", rot=(-12, 0, 0))
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                x0 = -0.27 + i * 0.105
                z0 = 1.01 + j * 0.095
                p.bx("tranh_mau", (x0, -0.21, z0), (x0 + 0.09, -0.205, z0 + 0.08), "image", rot=(-12, 0, 0))
    for k in range(5):  # chồng bìa trắng
        z = 0.83 + k * 0.012
        p.bx("than", (0.30, -0.10, z), (0.55, 0.12, z + 0.01), "paper")
    p.bx("than", (0.30, 0.18, 0.83), (0.58, 0.34, 0.86), "descriptor", bevel=0.005)
    return p


def tm_may_so_do_xa():
    p = Prop("tm_may_so_do_xa", 3000)
    _cabinet(p)
    cols = ["ink_coal", "slate", "roof_nt", "stone", "cream", "paper"]
    for i, col in enumerate(cols):
        z = 0.97 + i * 0.07
        p.bx("tam_khoang_cach", (-0.32, -0.12, z), (0.18, -0.06, z + 0.07), col)
    p.cap("than", (0.32, 0.0, 0.95), (0.32, 0.0, 1.30), 0.015, "brass", segs=6, rings=4)
    p.sph("than", (0.32, 0.0, 1.32), 0.04, "paper", segs=8, rings=6)
    return p


def tm_tram_vecni():
    p = Prop("tm_tram_vecni", 3000)
    W, D, H = 1.0, 0.8, 1.85
    p.bx("than", (-W / 2, -D / 2, 0), (W / 2, -D / 2 + 0.05, H), "factory")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * W / 2, sx * (W / 2 - 0.05)))
        p.bx("than", (x0, -D / 2, 0), (x1, D / 2, H), "factory", bevel=0.01)
    p.bx("than", (-W / 2, -D / 2, H - 0.08), (W / 2, D / 2, H), "factory", bevel=0.01)
    p.bx("than", (-W / 2, -D / 2, 0), (W / 2, D / 2, 0.10), "hoof")
    p.bx("bien", (-0.35, D / 2, H - 0.07), (0.35, D / 2 + 0.01, H - 0.01), "paper")
    p.cn("than", (0, 0, H - 0.08), (0, 0, H - 0.30), 0.06, "brass", segs=8)
    p.bx("tam", (-0.28, -0.20, 0.25), (0.28, -0.16, 0.95), "ink_rose")
    p.bx("tam", (-0.20, -0.16, 0.38), (0.20, -0.15, 0.80), "ink_sky")
    p.sph("than", (W / 2 + 0.03, 0.2, 1.0), 0.04, "brass", segs=8, rings=6)
    return p


def tm_bang_chuyen():
    p = Prop("tm_bang_chuyen", 3000)
    L = 2.6
    for x in (-L / 2 + 0.15, 0, L / 2 - 0.15):
        for y in (-0.26, 0.26):
            p.bx("than", (x - 0.03, y - 0.03, 0), (x + 0.03, y + 0.03, 0.72), "hoof")
    for y in (-0.31, 0.31):
        p.bx("than", (-L / 2, y - 0.03, 0.70), (L / 2, y + 0.03, 0.82), "metal", bevel=0.01)
    p.bx("bang", (-L / 2 + 0.04, -0.27, 0.74), (L / 2 - 0.04, 0.27, 0.80), "slate")
    for x in (-L / 2 + 0.04, L / 2 - 0.04):
        p.cy("than", (x, -0.28, 0.77), (x, 0.28, 0.77), 0.04, "metal", segs=10)
    for i, col in enumerate(("paper", "ink_coal", "ink_rose", "ink_turmeric")):
        pc = f"tam_{i + 1}"
        x = -0.9 + i * 0.55
        p.piece(pc, (x, 0, 0.80))
        p.bx(pc, (x - 0.15, -0.15, 0.80), (x + 0.15, 0.15, 0.81), col)
    return p


def tm_ke_kho():
    p = Prop("tm_ke_kho", 3000)
    W, D, H = 1.6, 0.6, 2.0
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2):
            p.bx("than", (x - 0.035, y - 0.035, 0), (x + 0.035, y + 0.035, H), "factory")
    levels = (0.10, 0.65, 1.20, 1.75)
    for z in levels:
        p.bx("than", (-W / 2, -D / 2, z - 0.035), (W / 2, D / 2, z), "wood")
    p.bx("bien", (-0.55, D / 2 + 0.035, H - 0.18), (0.55, D / 2 + 0.05, H - 0.03), "factory_lt")
    for k in range(3):  # thùng thẳng (buffer) ở tầng dưới
        x = -0.65 + k * 0.45
        p.bx("than", (x, -0.22, 0.10), (x + 0.38, 0.22, 0.42), "wood_dk", bevel=0.01)
    for z in (0.65, 1.20):  # tấm lưới (image) xếp chồng
        for k in range(2):
            x = -0.70 + k * 0.72
            for s in range(3):
                zz = z + s * 0.025
                p.bx("than", (x, -0.24, zz), (x + 0.65, 0.24, zz + 0.02), "image" if s % 2 == 0 else "image_lt")
    return p


def ct_xuong_in():
    p = Prop("ct_xuong_in", 1500)
    W, D, H = 12.0, 8.0, 3.6
    p.bx("than", (-W / 2, -D / 2, 0), (W / 2, D / 2, H), "cream")
    p.bx("than", (-W / 2 - 0.1, -D / 2 - 0.1, 0), (W / 2 + 0.1, D / 2 + 0.1, 0.3), "stone")
    for i in range(3):  # mái răng cưa
        x0 = -W / 2 + i * 4
        p.extrude("mai", [(x0, H), (x0 + 4, H), (x0 + 4, H + 1.7)], -D / 2 - 0.3, D / 2 + 0.3, "factory")
        p.bx("mai", (x0 + 3.92, -D / 2, H + 0.15), (x0 + 3.97, D / 2, H + 1.5), "glass")
    p.cy("than", (3.5, -2.5, H), (3.5, -2.5, H + 4.0), 0.3, "stone", segs=10)
    for x in (-3.8, 0.0, 3.8):  # 2 cửa in + 1 cửa chở hàng
        p.bx("cua", (x - 1.0, D / 2, 0), (x + 1.0, D / 2 + 0.06, 2.6), "wood")
        p.bx("cua", (x - 0.02, D / 2 + 0.06, 0), (x + 0.02, D / 2 + 0.07, 2.6), "wood_dk")
        p.bx("bien", (x - 0.8, D / 2, 2.8), (x + 0.8, D / 2 + 0.06, 3.3), "factory")
    p.bx("than", (-1.2, -D / 2 - 0.06, 0), (1.2, -D / 2, 2.4), "slate")  # cửa sau ra khán đài
    # nhà phụ (kho trong xưởng, khoá riêng)
    p.bx("nha_phu", (W / 2, 0.5, 0), (W / 2 + 2.6, D / 2, 2.6), "cream")
    p.extrude("nha_phu", [(0.3, 2.6), (D / 2 + 0.2, 2.6), (2.25, 3.6)], W / 2, W / 2 + 2.8,
              "factory", axis="x")
    p.bx("nha_phu", (W / 2 + 0.9, D / 2, 0), (W / 2 + 1.9, D / 2 + 0.05, 2.0), "slate")
    return p


def ct_xuong_nho():
    p = Prop("ct_xuong_nho", 1500)
    p.bx("than", (-2.5, -0.6, 0), (2.5, 0.0, 3.6), "school_lt")
    p.bx("than", (-1.6, 0.0, 0), (1.6, 2.6, 2.4), "cream")
    p.extrude("than", [(-1.8, 2.4), (1.8, 2.4), (0.0, 3.4)], -0.05, 2.8, "school")
    p.bx("than", (-0.7, 2.6, 0), (0.7, 2.65, 2.0), "wood")
    p.bx("bien", (-1.2, 2.6, 2.05), (1.2, 2.68, 2.35), "school")
    p.bx("bien", (-2.3, 0.0, 2.6), (-1.7, 0.05, 3.1), "paper")
    return p


FACTORY = [tm_cua_in, tm_cua_cho_hang, tm_tram_cam_ghim, tm_may_bo_mat, tm_may_cang_day, tm_tram_ve_bia,
           tm_may_so_do_xa, tm_tram_vecni, tm_bang_chuyen, tm_ke_kho, ct_xuong_in, ct_xuong_nho]


# =====================================================================
# THÀNH PHỐ: tp_* và các công trình ven đường ct_*
# =====================================================================
def tp_cay_tan_tron():
    p = Prop("tp_cay_tan_tron", 600, segs=10, rings=7)
    p.cap("than", (0, 0, 0), (0, 0, 2.0), 0.13, "wood_dk", r2=0.09, segs=8, rings=4)
    p.sph("tan", (0, 0, 2.55), 0.95, "leaf")
    p.sph("tan", (-0.6, 0.25, 2.2), 0.6, "leaf")
    p.sph("tan", (0.55, -0.15, 2.3), 0.65, "leaf_dk")
    return p


def tp_cay_phuong():
    p = Prop("tp_cay_phuong", 600, segs=10, rings=6)
    p.cap("than", (0, 0, 0), (0, 0, 1.4), 0.16, "wood_dk", r2=0.12, segs=8, rings=4)
    p.cap("than", (0, 0, 1.4), (-0.7, 0.1, 2.05), 0.09, "wood_dk", segs=6, rings=4)
    p.cap("than", (0, 0, 1.4), (0.7, -0.1, 2.1), 0.09, "wood_dk", segs=6, rings=4)
    p.sph("tan", (0, 0, 2.25), (1.6, 1.35, 0.42), "leaf_dk")
    p.sph("tan", (0.2, 0.1, 2.5), (1.15, 0.95, 0.32), "leaf")
    rnd = random.Random(11)
    for i in range(10):  # hoa nằm trên mặt tán trên
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.15, 0.8)
        x, y = 0.2 + math.cos(a) * r * 1.15, 0.1 + math.sin(a) * r * 0.95
        z = 2.5 + 0.32 * math.sqrt(max(0.0, 1 - r * r)) + 0.03
        p.sph("hoa", (x, y, z), (0.12, 0.12, 0.07), "blossom", segs=5, rings=3)
    return p


def tp_cay_thong():
    p = Prop("tp_cay_thong", 600)
    p.cy("than", (0, 0, 0), (0, 0, 0.9), 0.14, "wood_dk", segs=8)
    for z, r, h in ((0.6, 1.05, 1.7), (1.5, 0.85, 1.5), (2.4, 0.6, 1.4)):
        p.cn("tan", (0, 0, z), (0, 0, z + h), r, "leaf_dk", segs=9, smooth=False)
    return p


def tp_bui_cay():
    p = Prop("tp_bui_cay", 600, segs=10, rings=7)
    p.sph("than", (-0.35, 0, 0.35), (0.5, 0.45, 0.42), "leaf_dk")
    p.sph("than", (0.3, 0.05, 0.38), (0.5, 0.45, 0.45), "leaf")
    p.sph("than", (0.0, -0.1, 0.55), (0.45, 0.4, 0.38), "leaf")
    return p


def tp_den_duong():
    p = Prop("tp_den_duong", 600)
    p.cy("than", (0, 0, 0), (0, 0, 0.25), 0.13, "roof_dk", segs=10)
    p.cy("than", (0, 0, 0.25), (0, 0, 4.0), 0.06, "roof_dk", segs=8)
    p.cap("than", (0, 0, 3.95), (0, 0.25, 4.25), 0.05, "roof_dk", segs=8, rings=4)
    p.cap("than", (0, 0.25, 4.25), (0, 0.75, 4.22), 0.05, "roof_dk", segs=8, rings=4)
    p.cn("than", (0, 0.80, 4.05), (0, 0.80, 4.28), 0.17, "roof_dk", segs=10, r_tip=0.05, smooth=False)
    p.sph("den", (0, 0.80, 4.04), (0.09, 0.09, 0.06), "command", segs=8, rings=5)
    return p


def tp_hang_rao():
    p = Prop("tp_hang_rao", 600)  # module 4 m theo trục X
    for z in (0.30, 0.68):
        p.bx("than", (-2.0, -0.04, z), (2.0, 0.0, z + 0.08), "wood")
    for i in range(10):
        x = -1.8 + i * 0.4
        p.bx("than", (x - 0.05, 0.0, 0.0), (x + 0.05, 0.035, 0.88), "wood")
        p.cn("than", (x, 0.0175, 0.88), (x, 0.0175, 0.98), 0.07, "wood", segs=4, smooth=False)
    return p


def _nha_ong(name, floors, wall, sign):
    p = Prop(name, 1500)
    W, D, FH = 4.0, 9.0, 3.2
    H = floors * FH
    yf = D / 2
    p.bx("than", (-W / 2, -D / 2, 0), (W / 2, D / 2, H), wall)
    p.bx("than", (-W / 2 - 0.05, -D / 2 - 0.05, 0), (W / 2 + 0.05, D / 2 + 0.05, 0.25), "stone")
    p.extrude("mai", [(-W / 2 - 0.2, H), (W / 2 + 0.2, H), (0, H + 1.7)], -D / 2 - 0.3, D / 2 + 0.3, "roof_dk")
    # tầng trệt: cửa cuốn + biển hiệu
    p.bx("cua_cuon", (-1.6, yf, 0.25), (1.6, yf + 0.05, 2.5), "roof_dk")
    for z in (0.7, 1.2, 1.7, 2.2):
        p.bx("cua_cuon", (-1.6, yf + 0.05, z), (1.6, yf + 0.06, z + 0.04), "stone")
    p.bx("bien", (-1.8, yf, 2.6), (1.8, yf + 0.12, 3.05), sign)
    for f in range(1, floors):  # các tầng trên: cửa sổ + ban công
        z = f * FH
        p.bx("than", (-0.9, yf, z + 0.5), (0.9, yf + 0.06, z + 2.4), "wood_dk")
        p.bx("than", (-0.8, yf + 0.06, z + 0.6), (-0.04, yf + 0.07, z + 2.3), "glass")
        p.bx("than", (0.04, yf + 0.06, z + 0.6), (0.8, yf + 0.07, z + 2.3), "glass")
        p.bx("than", (-1.7, yf, z), (1.7, yf + 0.9, z + 0.12), "roof_dk")
        p.bx("than", (-1.7, yf + 0.84, z + 0.12), (1.7, yf + 0.9, z + 1.0), "roof_dk")
    return p


def tp_nha_ong_tap_hoa():
    return _nha_ong("tp_nha_ong_tap_hoa", 3, "wall_sand", "school")


def tp_nha_ong_hieu_sach():
    return _nha_ong("tp_nha_ong_hieu_sach", 4, "wall_rose", "road")


def tp_nha_ong_tiem_may():
    return _nha_ong("tp_nha_ong_tiem_may", 2, "wall_sky", "office")


def tp_chung_cu_5():
    p = Prop("tp_chung_cu_5", 1500)
    W, FH, F = 8.0, 3.2, 5
    H = F * FH
    p.bx("than", (-W / 2, -W / 2, 0), (W / 2, W / 2, H), "wall_sky")
    p.bx("than", (-W / 2 - 0.2, -W / 2 - 0.2, H), (W / 2 + 0.2, W / 2 + 0.2, H + 0.3), "roof_dk")
    p.bx("than", (1.0, -2.5, H + 0.3), (2.6, -1.0, H + 1.6), "metal")
    for f in range(F):
        z = f * FH + 0.9
        for k in range(4):
            u = -3.0 + k * 2.0
            if f == 0 and k in (1, 2):
                continue
            p.bx("cua_so", (u - 0.6, W / 2, z), (u + 0.6, W / 2 + 0.05, z + 1.5), "glass")
            p.bx("cua_so", (u - 0.6, -W / 2 - 0.05, z), (u + 0.6, -W / 2, z + 1.5), "glass")
            p.bx("cua_so", (W / 2, u - 0.6, z), (W / 2 + 0.05, u + 0.6, z + 1.5), "glass")
            p.bx("cua_so", (-W / 2 - 0.05, u - 0.6, z), (-W / 2, u + 0.6, z + 1.5), "glass")
    p.bx("than", (-1.0, W / 2, 0), (1.0, W / 2 + 0.06, 2.4), "wood")
    p.bx("than", (-1.4, W / 2, 2.4), (1.4, W / 2 + 0.8, 2.55), "roof_dk")
    return p


def tp_truong_bo_ao():
    p = Prop("tp_truong_bo_ao", 1500)
    L, D, FH = 16.0, 6.0, 3.2
    H = 2 * FH
    p.bx("than", (-L / 2, -D / 2, 0), (L / 2, D / 2, H), "cream")
    p.bx("than", (-L / 2 - 0.1, -D / 2 - 0.1, 0), (L / 2 + 0.1, D / 2 + 1.6, 0.3), "stone")
    p.extrude("mai", [(-D / 2 - 0.4, H), (D / 2 + 1.9, H), (0.75, H + 2.2)], -L / 2 - 0.4, L / 2 + 0.4,
              "school", axis="x")
    # hành lang tầng 2 + cột
    p.bx("than", (-L / 2, D / 2, FH - 0.15), (L / 2, D / 2 + 1.5, FH), "school_lt")
    p.bx("than", (-L / 2, D / 2 + 1.4, FH), (L / 2, D / 2 + 1.5, FH + 0.9), "paper")
    for i in range(9):
        x = -L / 2 + 0.2 + i * (L - 0.4) / 8
        p.bx("than", (x - 0.12, D / 2 + 1.25, 0.3), (x + 0.12, D / 2 + 1.5, H), "paper")
    for f in range(2):
        z = f * FH + 0.9
        for k in range(7):
            x = -6.9 + k * 2.3
            if f == 0 and k == 3:
                continue
            p.bx("than", (x - 0.65, D / 2, z), (x + 0.65, D / 2 + 0.05, z + 1.4), "glass")
    # ô tím ở tầng trệt: cửa phòng hiệu trưởng
    p.bx("phong_hieu_truong", (-0.9, D / 2, 0.3), (0.9, D / 2 + 0.06, 2.6), "office")
    p.bx("phong_hieu_truong", (-0.45, D / 2 + 0.06, 0.3), (0.45, D / 2 + 0.08, 2.3), "wood")
    p.bx("bien", (-2.5, D / 2 + 1.5, H - 0.85), (2.5, D / 2 + 1.58, H - 0.2), "school")
    p.cy("co", (L / 2 + 1.2, D / 2 + 1.0, 0), (L / 2 + 1.2, D / 2 + 1.0, 7.5), 0.06, "metal", segs=8)
    p.bx("co", (L / 2 + 1.25, D / 2 + 0.98, 6.6), (L / 2 + 2.4, D / 2 + 1.02, 7.4), "school")
    return p


def ct_con_duong():
    p = Prop("ct_con_duong", 1500)  # đoạn 20 m theo trục Y, mặt đường ở z = 0
    p.bx("than", (-3.0, -10, -0.05), (3.0, 10, 0.0), "stone")
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 3.0, sx * 3.25))
        p.bx("than", (x0, -10, -0.05), (x1, 10, 0.12), "metal")
    for i in range(10):
        y = -9.5 + i * 2.0
        p.bx("than", (-0.08, y, 0.0), (0.08, y + 1.0, 0.005), "paper")
    # trạm chắn ở đầu đường
    for x in (-3.4, 3.4):
        p.bx("chan", (x - 0.12, 9.6, 0), (x + 0.12, 9.84, 1.2), "road", bevel=0.02)
    p.piece("thanh_chan", (-3.4, 9.72, 1.0))
    p.bx("thanh_chan", (-3.4, 9.67, 0.95), (3.4, 9.77, 1.05), "road")
    for k in range(6):
        x = -3.0 + k * 1.15
        p.bx("thanh_chan", (x, 9.66, 0.95), (x + 0.5, 9.78, 1.05), "paper")
    return p


def ct_nha_kho():
    p = Prop("ct_nha_kho", 1500)
    W, D, H = 6.0, 5.0, 3.2
    p.bx("than", (-W / 2, -D / 2, 0), (W / 2, D / 2, H), "cream")
    p.extrude("mai", [(-W / 2 - 0.3, H), (W / 2 + 0.3, H), (0, H + 1.6)], -D / 2 - 0.3, D / 2 + 0.3, "roof_nt")
    p.piece("cua", (0, D / 2, 2.4))
    p.bx("cua", (-1.3, D / 2, 0), (1.3, D / 2 + 0.06, 2.4), "slate")
    p.bx("bien", (-1.8, D / 2, 2.6), (1.8, D / 2 + 0.08, 3.05), "road")
    p.bx("than", (-2.7, D / 2, 1.2), (-2.0, D / 2 + 0.03, 1.7), "paper")
    p.bx("than", (-1.6, D / 2 + 0.2, 0), (-1.0, D / 2 + 0.8, 0.6), "wood", bevel=0.02)
    p.bx("than", (-1.0, D / 2 + 0.3, 0), (-0.5, D / 2 + 0.8, 0.9), "wood_dk", bevel=0.02)
    return p


def ct_tram_dien_bao():
    p = Prop("ct_tram_dien_bao", 1500)
    p.bx("than", (-0.8, -0.7, 0), (0.8, 0.7, 2.2), "cream")
    p.extrude("mai", [(-0.95, 2.2), (0.95, 2.2), (0, 2.9)], -0.85, 0.85, "road")
    p.bx("than", (-0.6, 0.7, 1.0), (0.6, 0.72, 1.75), "glass")
    p.bx("than", (-0.68, 0.7, 0.95), (0.68, 0.95, 1.0), "wood_dk")
    p.bx("bien", (-0.6, 0.7, 1.82), (0.6, 0.78, 2.1), "road")
    p.cy("cot", (1.3, 0, 0), (1.3, 0, 4.6), 0.07, "wood_dk", segs=8)
    p.bx("cot", (1.3 - 0.06, -0.5, 4.2), (1.3 + 0.06, 0.5, 4.3), "wood_dk")
    for y in (-0.42, 0.42):
        p.cy("cot", (1.3, y, 4.3), (1.3, y, 4.42), 0.03, "paper", segs=6)
    return p


def ct_khan_dai():
    p = Prop("ct_khan_dai", 1500)  # khán đài 8x8: mỗi bậc 1 hàng 8 ghế cho vịt con
    for r in range(8):
        y0 = 2.4 - r * 0.6
        h = 0.3 + r * 0.35
        col = "school" if r % 2 == 0 else "school_lt"
        p.bx("than", (-4.0, y0 - 0.6, 0), (4.0, y0, h), col)
        for c in range(8):
            x = -3.5 + c * 1.0
            p.bx("ghe", (x - 0.22, y0 - 0.45, h), (x + 0.22, y0 - 0.15, h + 0.06), "paper")
    return p


CITY = [tp_cay_tan_tron, tp_cay_phuong, tp_cay_thong, tp_bui_cay, tp_den_duong, tp_hang_rao,
        tp_nha_ong_tap_hoa, tp_nha_ong_hieu_sach, tp_nha_ong_tiem_may, tp_chung_cu_5, tp_truong_bo_ao,
        ct_con_duong, ct_nha_kho, ct_tram_dien_bao, ct_khan_dai]

SETS = {"office": OFFICE, "factory": FACTORY, "city": CITY}


# =====================================================================
# dựng, xuất, ảnh xem trước
# =====================================================================
def build_prop(p, cache):
    scene = bpy.context.scene
    en = naming.full(p.name, "environment")
    col = bpy.data.collections.new(en)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(en, None)
    root.empty_display_size = 0.25
    col.objects.link(root)
    pieces = {}
    for part in p.parts:
        pieces.setdefault(part.bone, []).append(part)
    tris = 0
    objs = [root]
    for piece, parts in pieces.items():
        bm = bmesh.new()
        mats = []
        for part in parts:
            m = bc.get_mat(part.mat, cache)
            if m not in mats:
                mats.append(m)
            idx = mats.index(m)
            tmp = bpy.data.meshes.new("_tmp")
            part.bm.to_mesh(tmp)
            part.bm.free()
            nf = len(bm.faces)
            bm.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
            bm.faces.ensure_lookup_table()
            for i in range(nf, len(bm.faces)):
                bm.faces[i].material_index = idx
                bm.faces[i].smooth = part.smooth
        piv = p.pivots.get(piece, Vector((0, 0, 0)))
        bmesh.ops.translate(bm, vec=-piv, verts=bm.verts)
        tris += sum(len(f.verts) - 2 for f in bm.faces)
        me = bpy.data.meshes.new(naming.full(f"{p.name}_{piece}", "environment"))
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(me.name, me)
        col.objects.link(ob)
        ob.parent = root
        ob.location = piv
        objs.append(ob)
    return root, col, objs, tris


def export_prop(root, objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
        export_animations=False, export_cameras=False, export_lights=False, export_materials="EXPORT",
    )


def setup_render():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = False
    scene.render.resolution_x, scene.render.resolution_y = 420, 420
    cam = bpy.data.objects.new("cam_xem_truoc", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.clip_end = 500
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def render_prop(cam, objs, col, path):
    scene = bpy.context.scene
    for c in bpy.data.collections:
        c.hide_render = c is not col
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2
    size = max((hi - lo).length, 0.1)
    d = Vector((0.8, 1.0, 0.6)).normalized()
    cam.location = ctr + d * (size * 3 + 2)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = size * 1.05
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return lo, hi


def run_set(name):
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.scene.render.fps = bc.FPS
    out_dir = os.path.join(OUT, name)
    prev_dir = os.path.join(OUT, "_preview", name)
    blend_dir = os.path.join(OUT, "_blend")
    for d in (out_dir, prev_dir, blend_dir):
        os.makedirs(d, exist_ok=True)
    cam = setup_render()
    cache = {}
    x = 0.0
    report = []
    for fn in SETS[name]:
        p = fn()
        root, col, objs, tris = build_prop(p, cache)
        export_prop(root, objs, os.path.join(out_dir, f"{root.name}.glb"))
        lo, hi = render_prop(cam, objs, col, os.path.join(prev_dir, f"{root.name}.png"))
        dims = hi - lo
        warn = "  <-- VƯỢT NGÂN SÁCH" if tris > p.budget else ""
        report.append(f"[OK] {root.name}: {len(objs) - 1} mảnh, {tris} tam giác (ngân sách {p.budget}), "
                      f"{dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} m{warn}")
        # xếp hàng ngang trong file .blend tổng của bộ
        root.location.x = x - lo.x
        x += dims.x + 1.0
    for c in bpy.data.collections:
        c.hide_render = False
    bpy.data.objects.remove(cam, do_unlink=True)
    path = os.path.join(blend_dir, f"{name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    if os.path.exists(path + "1"):
        os.remove(path + "1")
    print("\n".join(report))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    for n in (list(SETS) if argv == ["all"] else argv):
        run_set(n)
