"""Bộ giao diện menu cho game học Vulkan, theo slide "Giao diện hội thoại" (97-105) của design doc.

Chạy:  python3 assets/ui/_tools/build_ui.py   (từ thư mục vulkan-learning)
Ra:    ui/svg/*.svg      (bản gốc, Godot import thẳng được)
       ui/png/*.png      (1x, cho màn 1920x1080)
       ui/png@2x/*.png   (2x, cho màn 4K)
       ui/ui_theme.tres  (Godot 4 Theme dùng các PNG 1x, cắt 9 mảnh)
       ui/_preview/*.png (bảng xem trước + menu mẫu)

Quy tắc lấy từ slide phản biện giao diện:
  * Nút "đang chọn" nền đồng #C9A043, chữ mực đậm, viền mực, nhô lên 6.
    "Đã chọn trước đó" nền kem + dấu tích. Mực để dành cho Góc Vulkan.
  * Khung thoại là thẻ giấy sạch: viền mực 8, bo 8, bóng lệch 8, ghim đồng. Thẻ tên là biển màu phe cắt góc.
  * Nút góc trên: biểu tượng trên nền mực 85%.
  * Một màu mực viền duy nhất #2B2D42, không đỏ STOP ngoài thẻ STOP.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
UI = os.path.abspath(os.path.join(HERE, ".."))
SS = 4  # siêu lấy mẫu để khử răng cưa

C = dict(
    ink="2B2D42", paper="FFF8EA", cream="E8DCC2", brass="C9A043", brass_lt="DDB95E",
    office="7A4E82", factory="2F7F86", school="C4664C", road="46628A",
    office_lt="9B79A2", factory_lt="6DA5AA", school_lt="D9917B",
    stone="A9A39A", roof_nt="7D8CA3", white="FFFBF2", wood="B49B7A",
    p_cu="9B79A2", p_ga="C8B3CB", p_trau="A9CCCF", p_tho="6DA5AA",
)


def rgba(key, a=1.0):
    h = C.get(key, key)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(round(a * 255)))


def mix(k1, k2, t):
    a, b = rgba(k1), rgba(k2)
    return "%02X%02X%02X" % tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


class Canvas:
    """Vẽ đồng thời ra SVG và ảnh PIL (cùng hình học)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.svg = []
        self.ops = []  # (fn, args) chạy lại cho từng tỉ lệ

    # ---- hình cơ bản: viền nằm TRONG hình chữ nhật / hình tròn
    def rrect(self, x, y, w, h, r, fill, stroke=None, sw=0, a=1.0):
        if stroke and sw:
            hs = sw / 2
            self.svg.append(f'<rect x="{x + hs:g}" y="{y + hs:g}" width="{w - sw:g}" height="{h - sw:g}" '
                            f'rx="{max(r - hs, 0):g}" fill="#{C.get(fill, fill)}" fill-opacity="{a:g}" '
                            f'stroke="#{C.get(stroke, stroke)}" stroke-width="{sw:g}"/>')
        else:
            self.svg.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" '
                            f'fill="#{C.get(fill, fill)}" fill-opacity="{a:g}"/>')
        self.ops.append(("rrect", (x, y, w, h, r, fill, stroke, sw, a)))

    def circle(self, cx, cy, r, fill, stroke=None, sw=0):
        if stroke and sw:
            self.svg.append(f'<circle cx="{cx:g}" cy="{cy:g}" r="{r - sw / 2:g}" fill="#{C.get(fill, fill)}" '
                            f'stroke="#{C.get(stroke, stroke)}" stroke-width="{sw:g}"/>')
        else:
            self.svg.append(f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="#{C.get(fill, fill)}"/>')
        self.ops.append(("circle", (cx, cy, r, fill, stroke, sw)))

    def poly(self, pts, fill, stroke=None, sw=0):
        """Đa giác, viền nằm giữa mép (dùng cho thẻ cắt góc, tam giác)."""
        d = " ".join(f"{x:g},{y:g}" for x, y in pts)
        st = (f' stroke="#{C.get(stroke, stroke)}" stroke-width="{sw:g}" stroke-linejoin="round"'
              if stroke and sw else "")
        self.svg.append(f'<polygon points="{d}" fill="#{C.get(fill, fill)}"{st}/>')
        self.ops.append(("poly", (pts, fill, stroke, sw)))

    def line(self, pts, color, width):
        """Nét bút tròn đầu (cho biểu tượng)."""
        d = " ".join(f"{x:g},{y:g}" for x, y in pts)
        self.svg.append(f'<polyline points="{d}" fill="none" stroke="#{C.get(color, color)}" '
                        f'stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>')
        self.ops.append(("line", (pts, color, width)))

    # ---- xuất
    def to_svg(self, path):
        with open(path, "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                    f'viewBox="0 0 {self.w} {self.h}">\n  ' + "\n  ".join(self.svg) + "\n</svg>\n")

    def to_image(self, scale=1):
        S = scale * SS
        im = Image.new("RGBA", (self.w * S, self.h * S), (0, 0, 0, 0))
        for kind, args in self.ops:
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(layer)
            if kind == "rrect":
                x, y, w, h, r, fill, stroke, sw, a = args
                box = [x * S, y * S, (x + w) * S - 1, (y + h) * S - 1]
                if stroke and sw:
                    dr.rounded_rectangle(box, r * S, fill=rgba(stroke))
                    ib = [box[0] + sw * S, box[1] + sw * S, box[2] - sw * S, box[3] - sw * S]
                    if ib[2] > ib[0] and ib[3] > ib[1]:
                        dr.rounded_rectangle(ib, max(r - sw, 0) * S, fill=rgba(fill, a))
                else:
                    dr.rounded_rectangle(box, r * S, fill=rgba(fill, a))
            elif kind == "circle":
                cx, cy, r, fill, stroke, sw = args
                box = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
                if stroke and sw:
                    dr.ellipse(box, fill=rgba(stroke))
                    ir = r - sw
                    dr.ellipse([(cx - ir) * S, (cy - ir) * S, (cx + ir) * S, (cy + ir) * S], fill=rgba(fill))
                else:
                    dr.ellipse(box, fill=rgba(fill))
            elif kind == "poly":
                pts, fill, stroke, sw = args
                P = [(x * S, y * S) for x, y in pts]
                dr.polygon(P, fill=rgba(fill))
                if stroke and sw:
                    dr.line(P + [P[0], P[1]], fill=rgba(stroke), width=int(sw * S), joint="curve")
                    for p in P:
                        rr = sw * S / 2
                        dr.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=rgba(stroke))
            elif kind == "line":
                pts, color, width = args
                P = [(x * S, y * S) for x, y in pts]
                dr.line(P, fill=rgba(color), width=int(width * S), joint="curve")
                rr = width * S / 2
                for p in (P[0], P[-1]):
                    dr.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=rgba(color))
            im = Image.alpha_composite(im, layer)
        return im.resize((self.w * scale, self.h * scale), Image.LANCZOS)


ASSETS = {}   # tên -> Canvas
MARGINS = {}  # tên -> (trái, trên, phải, dưới) cắt 9 mảnh


def asset(name, w, h, margins=None):
    c = Canvas(w, h)
    ASSETS[name] = c
    if margins:
        MARGINS[name] = margins
    return c


# =====================================================================
# NÚT
# =====================================================================
RAISE = 6  # nhô lên 6
BW = 6     # viền nút


def raised_button(name, w, h, r, fill, pressed=False, border=BW, stroke="ink"):
    """Nút có đế mực nhô lên. Khi nhấn: mặt nút hạ xuống chạm đế."""
    c = asset(name, w, h, (r + border + 4, r + border, r + border + 4, r + border + RAISE))
    face_h = h - RAISE
    c.rrect(0, RAISE, w, face_h, r, stroke)  # đế (bóng cứng)
    y = RAISE if pressed else 0
    c.rrect(0, y, w, face_h, r, fill, stroke, border)
    return c


def check_mark(c, cx, cy, s, color, width):
    c.line([(cx - s, cy), (cx - s * 0.35, cy + s * 0.65), (cx + s, cy - s * 0.7)], color, width)


def build_buttons():
    W, H, R = 192, 92, 12
    # nút lựa chọn trong hội thoại: 3 trạng thái + nhấn + khoá
    raised_button("btn_choice_normal", W, H, R, "paper")
    raised_button("btn_choice_selected", W, H, R, "brass", border=8)
    raised_button("btn_choice_pressed", W, H, R, "brass", pressed=True, border=8)
    c = raised_button("btn_choice_visited", W, H, R, "cream")
    raised_button("btn_choice_disabled", W, H, R, mix("stone", "paper", 0.45), stroke="roof_nt")
    # nút chính (màu xưởng) và nút phụ (giấy)
    W2, H2 = 200, 72
    raised_button("btn_primary_normal", W2, H2, R, "factory")
    raised_button("btn_primary_hover", W2, H2, R, mix("factory", "factory_lt", 0.45))
    raised_button("btn_primary_pressed", W2, H2, R, "factory", pressed=True)
    raised_button("btn_secondary_normal", W2, H2, R, "paper")
    raised_button("btn_secondary_hover", W2, H2, R, "brass")
    raised_button("btn_secondary_pressed", W2, H2, R, "brass", pressed=True)
    raised_button("btn_disabled", W2, H2, R, mix("stone", "paper", 0.45), stroke="roof_nt")
    # nút biểu tượng góc trên: nền mực 85%
    S = 76
    c = asset("btn_icon_normal", S, S, (16, 16, 16, 16))
    c.rrect(0, 0, S, S, 14, "ink", a=0.85)
    c = asset("btn_icon_hover", S, S, (16, 16, 16, 16))
    c.rrect(0, 0, S, S, 14, "brass")
    c.rrect(4, 4, S - 8, S - 8, 10, "ink", a=0.92)
    c = asset("btn_icon_pressed", S, S, (16, 16, 16, 16))
    c.rrect(0, 0, S, S, 14, "brass")
    c.rrect(4, 4, S - 8, S - 8, 10, "ink")
    # huy hiệu số thứ tự cho nút lựa chọn
    c = asset("badge_number", 44, 44)
    c.circle(22, 22, 22, "brass", "ink", 4)
    c = asset("badge_number_paper", 44, 44)
    c.circle(22, 22, 22, "paper", "ink", 4)


# =====================================================================
# KHUNG, THẺ TÊN, GÓC VULKAN, CHÂN DUNG
# =====================================================================
def build_panels():
    # khung thoại / khung menu: thẻ giấy, viền mực 8, bo 8, bóng lệch 8
    c = asset("panel_dialog", 128, 128, (20, 20, 28, 28))
    c.rrect(8, 8, 120, 120, 10, "ink")
    c.rrect(0, 0, 120, 120, 10, "paper", "ink", 8)
    c = asset("panel_cream", 128, 128, (20, 20, 28, 28))  # biến thể nền kem cho bảng phụ
    c.rrect(8, 8, 120, 120, 10, "ink")
    c.rrect(0, 0, 120, 120, 10, "cream", "ink", 8)
    # ghim đồng (2 cái ở 2 góc trên của khung)
    c = asset("pin_brass", 28, 28)
    c.circle(14, 14, 13, "brass", "ink", 3)
    c.circle(10, 10, 3.5, "white")
    # thẻ tên: biển màu phe cắt góc
    for fac in ("office", "factory", "school", "road"):
        c = asset(f"nametag_{fac}", 160, 48, (22, 12, 22, 12))
        k = 12
        pts = [(k + 2, 2), (158, 2), (158, 46 - k), (158 - k, 46), (2, 46), (2, k + 2)]
        c.poly(pts, fac, "ink", 4)
    # Góc Vulkan: thanh đầu mực, thân giấy (không dùng bảng đen)
    c = asset("panel_vulkan_corner", 160, 168, (24, 72, 32, 32))
    c.rrect(8, 8, 152, 160, 10, "ink")
    c.rrect(0, 0, 152, 160, 10, "ink")
    c.rrect(8, 64, 136, 88, 4, "paper")
    c = asset("tag_vulkan_corner", 140, 40, (12, 10, 12, 10))
    c.rrect(0, 0, 140, 40, 6, "brass", "ink", 3)
    # khung chân dung: nền theo màu phe của người nói
    for who, en in (("cu", "owl"), ("ga", "rooster"), ("trau", "buffalo"), ("tho", "rabbit")):
        c = asset(f"portrait_frame_{en}", 300, 300)
        c.rrect(0, 0, 300, 300, 14, f"p_{who}", "ink", 8)
        c.circle(150, 165, 105, mix(f"p_{who}", "white", 0.3))
    # tam giác "trang tiếp"
    c = asset("arrow_next", 36, 28)
    c.poly([(4, 4), (32, 4), (18, 24)], "ink", "ink", 3)


# =====================================================================
# ĐIỀU KHIỂN CÀI ĐẶT: công tắc, ô tích, thanh trượt
# =====================================================================
def build_controls():
    c = asset("toggle_on", 76, 42)
    c.rrect(0, 0, 76, 42, 21, "factory", "ink", 4)
    c.circle(55, 21, 15, "paper", "ink", 4)
    c = asset("toggle_off", 76, 42)
    c.rrect(0, 0, 76, 42, 21, mix("stone", "paper", 0.3), "ink", 4)
    c.circle(21, 21, 15, "paper", "ink", 4)
    c = asset("checkbox_off", 40, 40)
    c.rrect(0, 0, 40, 40, 9, "paper", "ink", 4)
    c = asset("checkbox_on", 40, 40)
    c.rrect(0, 0, 40, 40, 9, "factory", "ink", 4)
    check_mark(c, 20, 20, 10, "white", 5)
    c = asset("slider_track", 64, 22, (12, 10, 12, 10))
    c.rrect(0, 0, 64, 22, 11, "cream", "ink", 4)
    c = asset("slider_fill", 64, 22, (12, 10, 12, 10))
    c.rrect(0, 0, 64, 22, 11, "factory", "ink", 4)
    c = asset("slider_grabber", 38, 38)
    c.circle(19, 19, 19, "brass", "ink", 4)
    c = asset("slider_grabber_hover", 38, 38)
    c.circle(19, 19, 19, "brass_lt", "ink", 4)
    c.circle(19, 19, 6, "ink")


# =====================================================================
# BIỂU TƯỢNG (48x48, nét 5): bản trắng cho nền mực, bản mực cho nền giấy
# =====================================================================
def arc(cx, cy, r, a0, a1, n=12):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def icons(col):
    W = 5
    out = {}

    def ic(name):
        c = Canvas(48, 48)
        out[name] = c
        return c
    c = ic("hide_ui")  # con mắt
    r, d = 20.25, 9.25  # hai cung tròn giao nhau thành mắt rộng 36, cao 22
    a0 = math.degrees(math.asin(d / r))
    top = arc(24, 24 + d, r, 180 + a0, 360 - a0, 14)
    bot = arc(24, 24 - d, r, a0, 180 - a0, 14)
    c.line(top + bot[1:], col, 4)
    c.circle(24, 24, 6, col)
    c = ic("log")
    for y in (13, 24, 35):
        c.circle(9, y, 3.2, col)
        c.line([(17, y), (40, y)], col, W)
    c = ic("auto_play")
    c.poly([(15, 9), (38, 24), (15, 39)], col, col, 4)
    c = ic("skip")
    c.poly([(7, 11), (23, 24), (7, 37)], col, col, 4)
    c.poly([(25, 11), (41, 24), (25, 37)], col, col, 4)
    c = ic("settings")
    for k in range(8):
        a = math.radians(k * 45)
        c.line([(24 + 12 * math.cos(a), 24 + 12 * math.sin(a)), (24 + 18 * math.cos(a), 24 + 18 * math.sin(a))],
               col, 7)
    c.line(arc(24, 24, 11, 0, 360, 24), col, W)
    c = ic("home")
    c.line([(6, 23), (24, 8), (42, 23)], col, W)
    c.line([(12, 20), (12, 40), (36, 40), (36, 20)], col, W)
    c.rrect(20, 28, 8, 12, 2, col)
    c = ic("back")
    c.line([(40, 24), (9, 24)], col, W)
    c.line([(20, 12), (8, 24), (20, 36)], col, W)
    c = ic("close")
    c.line([(12, 12), (36, 36)], col, W + 1)
    c.line([(36, 12), (12, 36)], col, W + 1)
    c = ic("pause")
    c.rrect(12, 9, 9, 30, 3, col)
    c.rrect(27, 9, 9, 30, 3, col)
    c = ic("sound")
    c.poly([(6, 18), (14, 18), (24, 9), (24, 39), (14, 30), (6, 30)], col, col, 3)
    c.line(arc(26, 24, 8, -50, 50, 8), col, 4)
    c.line(arc(26, 24, 15, -50, 50, 10), col, 4)
    c = ic("mute")
    c.poly([(6, 18), (14, 18), (24, 9), (24, 39), (14, 30), (6, 30)], col, col, 3)
    c.line([(31, 18), (42, 30)], col, 4)
    c.line([(42, 18), (31, 30)], col, 4)
    c = ic("save")
    c.line([(9, 8), (33, 8), (40, 15), (40, 40), (8, 40), (8, 8), (9, 8)], col, 4)
    c.rrect(15, 8, 16, 10, 2, col)
    c.rrect(14, 26, 20, 12, 2, col)
    c = ic("notebook")
    c.line([(10, 7), (38, 7), (38, 41), (10, 41), (10, 7)], col, 4)
    c.line([(16, 7), (16, 41)], col, 4)
    c.line([(22, 17), (32, 17)], col, 4)
    c.line([(22, 25), (32, 25)], col, 4)
    c = ic("check")
    check_mark(c, 24, 25, 15, col, 6)
    c = ic("lock")
    c.line(arc(24, 21, 9, 180, 360, 12) + [(33, 22)], col, 5)
    c.line([(15, 21), (15, 22)], col, 5)
    c.rrect(9, 21, 30, 21, 5, col)
    c = ic("play")  # bắt đầu / chơi tiếp
    c.poly([(14, 8), (40, 24), (14, 40)], col, col, 5)
    c = ic("info")
    c.circle(24, 12, 3.8, col)
    c.line([(24, 21), (24, 39)], col, 6)
    return out


def build_icons():
    for name, cv in icons("white").items():
        ASSETS[f"icon_{name}_light"] = cv
    for name, cv in icons("ink").items():
        ASSETS[f"icon_{name}_ink"] = cv


# =====================================================================
# GODOT THEME
# =====================================================================
def theme_tres():
    ids = {}
    ext = []
    subs = []

    def tex(name):
        if name not in ids:
            ids[name] = f"t{len(ids) + 1}"
            ext.append(f'[ext_resource type="Texture2D" path="png/{name}.png" id="{ids[name]}"]')
        return ids[name]

    def sb(name, content=None, draw_center=True):
        sid = f"sb_{name}"
        m = MARGINS[name]
        cm = content or m
        subs.append(
            f'[sub_resource type="StyleBoxTexture" id="{sid}"]\n'
            f'texture = ExtResource("{tex(name)}")\n'
            f'texture_margin_left = {m[0]}.0\ntexture_margin_top = {m[1]}.0\n'
            f'texture_margin_right = {m[2]}.0\ntexture_margin_bottom = {m[3]}.0\n'
            f'content_margin_left = {cm[0]}.0\ncontent_margin_top = {cm[1]}.0\n'
            f'content_margin_right = {cm[2]}.0\ncontent_margin_bottom = {cm[3]}.0\n'
            + ("" if draw_center else "draw_center = false\n"))
        return f'SubResource("{sid}")'

    ink = "Color(0.169, 0.176, 0.259, 1)"
    paper = "Color(1, 0.973, 0.918, 1)"
    muted = "Color(0.49, 0.549, 0.639, 1)"
    subs.append('[sub_resource type="StyleBoxEmpty" id="sb_empty"]\n')
    E = 'SubResource("sb_empty")'
    btn_cm = (28, 12, 28, 18)
    L = []
    # Button mặc định = nút phụ (giấy)
    L += [f'Button/colors/font_color = {ink}', f'Button/colors/font_hover_color = {ink}',
          f'Button/colors/font_pressed_color = {ink}', f'Button/colors/font_focus_color = {ink}',
          f'Button/colors/font_hover_pressed_color = {ink}', f'Button/colors/font_disabled_color = {muted}',
          f'Button/colors/icon_normal_color = {ink}', f'Button/colors/icon_hover_color = {ink}',
          f'Button/colors/icon_pressed_color = {ink}',
          'Button/constants/h_separation = 14', 'Button/font_sizes/font_size = 30',
          f'Button/styles/normal = {sb("btn_secondary_normal", btn_cm)}',
          f'Button/styles/hover = {sb("btn_secondary_hover", btn_cm)}',
          f'Button/styles/pressed = {sb("btn_secondary_pressed", (28, 18, 28, 12))}',
          f'Button/styles/hover_pressed = SubResource("sb_btn_secondary_pressed")',
          f'Button/styles/disabled = {sb("btn_disabled", btn_cm)}',
          f'Button/styles/focus = {E}']
    # ButtonPrimary: nút chính màu xưởng
    L += ['ButtonPrimary/base_type = &"Button"',
          f'ButtonPrimary/colors/font_color = {paper}', f'ButtonPrimary/colors/font_hover_color = {paper}',
          f'ButtonPrimary/colors/font_pressed_color = {paper}', f'ButtonPrimary/colors/font_focus_color = {paper}',
          f'ButtonPrimary/colors/font_hover_pressed_color = {paper}',
          f'ButtonPrimary/colors/icon_normal_color = {paper}', f'ButtonPrimary/colors/icon_hover_color = {paper}',
          f'ButtonPrimary/styles/normal = {sb("btn_primary_normal", btn_cm)}',
          f'ButtonPrimary/styles/hover = {sb("btn_primary_hover", btn_cm)}',
          f'ButtonPrimary/styles/pressed = {sb("btn_primary_pressed", (28, 18, 28, 12))}',
          f'ButtonPrimary/styles/hover_pressed = SubResource("sb_btn_primary_pressed")']
    # ButtonChoice: nút lựa chọn trong hội thoại; focus (bàn phím) = đang chọn
    ch_cm = (24, 16, 24, 22)
    L += ['ButtonChoice/base_type = &"Button"', 'ButtonChoice/font_sizes/font_size = 32',
          f'ButtonChoice/styles/normal = {sb("btn_choice_normal", ch_cm)}',
          f'ButtonChoice/styles/hover = {sb("btn_choice_selected", ch_cm)}',
          f'ButtonChoice/styles/focus = SubResource("sb_btn_choice_selected")',
          f'ButtonChoice/styles/pressed = {sb("btn_choice_pressed", (24, 22, 24, 16))}',
          f'ButtonChoice/styles/hover_pressed = SubResource("sb_btn_choice_pressed")',
          f'ButtonChoice/styles/disabled = {sb("btn_choice_disabled", ch_cm)}']
    # ButtonChoiceVisited: lựa chọn đã chọn trước đó (kem + dấu tích: đặt icon = icon_check_light)
    L += ['ButtonChoiceVisited/base_type = &"Button"', 'ButtonChoiceVisited/font_sizes/font_size = 32',
          f'ButtonChoiceVisited/styles/normal = {sb("btn_choice_visited", ch_cm)}',
          f'ButtonChoiceVisited/styles/hover = SubResource("sb_btn_choice_selected")',
          f'ButtonChoiceVisited/styles/focus = SubResource("sb_btn_choice_selected")',
          f'ButtonChoiceVisited/styles/pressed = SubResource("sb_btn_choice_pressed")',
          'ButtonChoiceVisited/constants/icon_max_width = 36']
    # ButtonIcon: nút vuông góc trên
    ic_cm = (14, 14, 14, 14)
    L += ['ButtonIcon/base_type = &"Button"', 'ButtonIcon/constants/icon_max_width = 48',
          f'ButtonIcon/colors/icon_normal_color = {paper}', f'ButtonIcon/colors/icon_hover_color = {paper}',
          f'ButtonIcon/colors/icon_pressed_color = {paper}', f'ButtonIcon/colors/icon_focus_color = {paper}',
          f'ButtonIcon/colors/font_color = {paper}', 'ButtonIcon/font_sizes/font_size = 16',
          f'ButtonIcon/styles/normal = {sb("btn_icon_normal", ic_cm)}',
          f'ButtonIcon/styles/hover = {sb("btn_icon_hover", ic_cm)}',
          f'ButtonIcon/styles/pressed = {sb("btn_icon_pressed", ic_cm)}',
          f'ButtonIcon/styles/focus = SubResource("sb_btn_icon_hover")']
    # Khung
    L += [f'PanelContainer/styles/panel = {sb("panel_dialog", (36, 32, 44, 40))}',
          'Panel/styles/panel = SubResource("sb_panel_dialog")',
          'PanelCream/base_type = &"PanelContainer"',
          f'PanelCream/styles/panel = {sb("panel_cream", (36, 32, 44, 40))}',
          'PanelVulkanCorner/base_type = &"PanelContainer"',
          f'PanelVulkanCorner/styles/panel = {sb("panel_vulkan_corner", (32, 14, 40, 40))}']
    # Thẻ tên theo phe (Label)
    for fac, nm in (("office", "Office"), ("factory", "Factory"), ("school", "School"), ("road", "Road")):
        L += [f'NameTag{nm}/base_type = &"Label"', f'NameTag{nm}/colors/font_color = {paper}',
              f'NameTag{nm}/font_sizes/font_size = 26',
              f'NameTag{nm}/styles/normal = {sb(f"nametag_{fac}", (24, 6, 24, 8))}']
    L += ['TagVulkanCorner/base_type = &"Label"', f'TagVulkanCorner/colors/font_color = {ink}',
          'TagVulkanCorner/font_sizes/font_size = 20',
          f'TagVulkanCorner/styles/normal = {sb("tag_vulkan_corner", (16, 6, 16, 6))}']
    # Công tắc, ô tích, thanh trượt
    for typ in ("CheckButton",):
        L += [f'{typ}/icons/checked = ExtResource("{tex("toggle_on")}")',
              f'{typ}/icons/unchecked = ExtResource("{tex("toggle_off")}")',
              f'{typ}/icons/checked_disabled = ExtResource("{tex("toggle_on")}")',
              f'{typ}/icons/unchecked_disabled = ExtResource("{tex("toggle_off")}")',
              f'{typ}/colors/font_color = {ink}', f'{typ}/colors/font_hover_color = {ink}',
              f'{typ}/colors/font_pressed_color = {ink}', f'{typ}/colors/font_hover_pressed_color = {ink}',
              f'{typ}/colors/font_focus_color = {ink}',
              f'{typ}/styles/normal = {E}', f'{typ}/styles/hover = {E}', f'{typ}/styles/pressed = {E}',
              f'{typ}/styles/hover_pressed = {E}', f'{typ}/styles/focus = {E}', f'{typ}/font_sizes/font_size = 26']
    L += [f'CheckBox/icons/checked = ExtResource("{tex("checkbox_on")}")',
          f'CheckBox/icons/unchecked = ExtResource("{tex("checkbox_off")}")',
          f'CheckBox/colors/font_color = {ink}', f'CheckBox/colors/font_hover_color = {ink}',
          f'CheckBox/colors/font_pressed_color = {ink}', f'CheckBox/colors/font_hover_pressed_color = {ink}',
          f'CheckBox/colors/font_focus_color = {ink}', 'CheckBox/constants/h_separation = 12',
          f'CheckBox/styles/normal = {E}', f'CheckBox/styles/hover = {E}', f'CheckBox/styles/pressed = {E}',
          f'CheckBox/styles/hover_pressed = {E}', f'CheckBox/styles/focus = {E}', 'CheckBox/font_sizes/font_size = 26']
    L += [f'HSlider/styles/slider = {sb("slider_track", (0, 11, 0, 11))}',
          f'HSlider/styles/grabber_area = {sb("slider_fill", (0, 11, 0, 11))}',
          'HSlider/styles/grabber_area_highlight = SubResource("sb_slider_fill")',
          f'HSlider/icons/grabber = ExtResource("{tex("slider_grabber")}")',
          f'HSlider/icons/grabber_highlight = ExtResource("{tex("slider_grabber_hover")}")',
          f'HSlider/icons/grabber_disabled = ExtResource("{tex("slider_grabber")}")',
          'HSlider/constants/center_grabber = 1',
          'ProgressBar/styles/background = SubResource("sb_slider_track")',
          'ProgressBar/styles/fill = SubResource("sb_slider_fill")',
          f'ProgressBar/colors/font_color = {ink}']
    L += [f'Label/colors/font_color = {ink}']
    head = f'[gd_resource type="Theme" load_steps={len(ext) + len(subs) + 1} format=3]\n'
    body = ("\n".join(ext) + "\n\n" + "\n".join(subs) + "\n[resource]\ndefault_font_size = 28\n"
            + "\n".join(L) + "\n")
    with open(os.path.join(UI, "ui_theme.tres"), "w") as f:
        f.write(head + "\n" + body)


# =====================================================================
# XEM TRƯỚC
# =====================================================================
def nine(im, m, size):
    """Kéo giãn ảnh cắt 9 mảnh (để vẽ thử menu)."""
    W, H = size
    w, h = im.size
    l, t, r, b = m
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    xs = [(0, l, 0, l), (l, w - r, l, W - r), (w - r, w, W - r, W)]
    ys = [(0, t, 0, t), (t, h - b, t, H - b), (h - b, h, H - b, H)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 > sx0 and sy1 > sy0 and dx1 > dx0 and dy1 > dy0:
                out.paste(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST),
                          (dx0, dy0))
    return out


def font(sz, bold=True):
    for p in ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else
              "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def preview(imgs):
    os.makedirs(os.path.join(UI, "_preview"), exist_ok=True)
    bg = rgba("E9DFC9")
    # --- bảng tất cả asset
    names = sorted(imgs)
    cell, cols = 220, 8
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGBA", (cell * cols, (cell + 24) * rows), bg)
    d = ImageDraw.Draw(sheet)
    f = font(13, bold=False)
    for i, n in enumerate(names):
        im = imgs[n]
        if n.startswith("icon_") and n.endswith("_light"):
            plate = Image.new("RGBA", (im.width + 24, im.height + 24), rgba("ink", 0.85))
            plate.alpha_composite(im, (12, 12))
            im = plate
        k = min(1.0, (cell - 30) / max(im.size))
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
        x, y = (i % cols) * cell, (i // cols) * (cell + 24)
        sheet.alpha_composite(im, (x + (cell - im.width) // 2, y + (cell - im.height) // 2))
        d.text((x + 6, y + cell + 4), n, fill=rgba("ink"), font=f)
    sheet.save(os.path.join(UI, "_preview", "asset_sheet.png"))

    # --- menu mẫu: màn chính + cài đặt
    W, H = 1920, 1080
    scr = Image.new("RGBA", (W, H), rgba("C9B593"))
    dr = ImageDraw.Draw(scr)
    for k in range(0, W + H, 120):  # nền sàn gỗ chéo cho có không khí
        dr.line([(k, 0), (k - H, H)], fill=rgba("BDA987"), width=6)
    # nút góc trên
    for i, ic in enumerate(("hide_ui", "log", "auto_play", "skip")):
        x = W - 4 * 88 - 24 + i * 88
        scr.alpha_composite(imgs["btn_icon_hover" if i == 2 else "btn_icon_normal"], (x, 24))
        scr.alpha_composite(imgs[f"icon_{ic}_light"], (x + 14, 30))
        dr.text((x + 38, 82), ("Ẩn khung", "Nhật ký", "Tự chạy", "Bỏ qua")[i], fill=rgba("white"),
                font=font(13), anchor="mm")
    # bảng menu chính
    px, py, pw, ph = 150, 150, 640, 780
    scr.alpha_composite(nine(imgs["panel_dialog"], MARGINS["panel_dialog"], (pw, ph)), (px, py))
    for gx in (px + 26, px + pw - 62):
        scr.alpha_composite(imgs["pin_brass"], (gx, py + 18))
    dr.text((px + pw // 2, py + 95), "GAME HỌC VULKAN", fill=rgba("ink"), font=font(52), anchor="mm")
    dr.text((px + pw // 2, py + 150), "Xưởng in biển · Trường Bờ Ao", fill=rgba("office"), font=font(26, False),
            anchor="mm")
    items = [("btn_primary_normal", "play", "Chơi tiếp", "paper"), ("btn_secondary_hover", "save", "Chơi mới", "ink"),
             ("btn_secondary_normal", "notebook", "Sổ tay quản đốc", "ink"), ("btn_secondary_normal", "settings", "Cài đặt", "ink"),
             ("btn_disabled", "lock", "Thử thách (khoá)", "roof_nt"), ("btn_secondary_normal", "close", "Thoát", "ink")]
    for i, (bgname, ic, label, col) in enumerate(items):
        bx, by = px + 70, py + 200 + i * 92
        scr.alpha_composite(nine(imgs[bgname], MARGINS[bgname], (pw - 140, 78)), (bx, by))
        icn = imgs[f"icon_{ic}_{'light' if col == 'paper' else 'ink'}"].resize((34, 34), Image.LANCZOS)
        if col == "roof_nt":
            icn.putalpha(icn.getchannel("A").point(lambda a: int(a * 0.55)))
        scr.alpha_composite(icn, (bx + 30, by + 16))
        dr.text((bx + 82, by + 35), label, fill=rgba(col), font=font(32), anchor="lm")
    # bảng cài đặt
    sx, sy, sw, sh = 900, 220, 860, 560
    scr.alpha_composite(nine(imgs["panel_vulkan_corner"], MARGINS["panel_vulkan_corner"], (sw, sh)), (sx, sy))
    scr.alpha_composite(nine(imgs["tag_vulkan_corner"], MARGINS["tag_vulkan_corner"], (170, 40)), (sx + 24, sy + 12))
    dr.text((sx + 109, sy + 32), "CÀI ĐẶT", fill=rgba("ink"), font=font(20), anchor="mm")
    dr.text((sx + 215, sy + 32), "Âm thanh, chữ chạy, Góc Vulkan", fill=rgba("paper"), font=font(28), anchor="lm")
    rows_ = [("Nhạc nền", 0.7), ("Tiếng động", 0.45), ("Tốc độ chữ chạy", 0.55)]
    for i, (lbl, v) in enumerate(rows_):
        y = sy + 110 + i * 80
        dr.text((sx + 50, y + 11), lbl, fill=rgba("ink"), font=font(28), anchor="lm")
        tx, tw = sx + 380, 400
        scr.alpha_composite(nine(imgs["slider_track"], MARGINS["slider_track"], (tw, 22)), (tx, y))
        scr.alpha_composite(nine(imgs["slider_fill"], MARGINS["slider_fill"], (int(tw * v), 22)), (tx, y))
        scr.alpha_composite(imgs["slider_grabber_hover" if i == 0 else "slider_grabber"], (tx + int(tw * v) - 19, y - 8))
    y = sy + 350
    scr.alpha_composite(imgs["toggle_on"], (sx + 50, y))
    dr.text((sx + 145, y + 21), "Hiện Góc Vulkan", fill=rgba("ink"), font=font(26), anchor="lm")
    scr.alpha_composite(imgs["checkbox_on"], (sx + 470, y + 1))
    dr.text((sx + 525, y + 21), "Phụ đề lớn", fill=rgba("ink"), font=font(26), anchor="lm")
    for i, (bgname, label, col) in enumerate((("btn_secondary_normal", "Mặc định", "ink"),
                                              ("btn_primary_normal", "Lưu và đóng", "paper"))):
        bx = sx + sw - 40 - 2 * 280 + i * 290
        scr.alpha_composite(nine(imgs[bgname], MARGINS[bgname], (270, 72)), (bx, sy + sh - 130))
        dr.text((bx + 135, sy + sh - 97), label, fill=rgba(col), font=font(28), anchor="mm")
    # khung thoại + lựa chọn ở dưới
    cx, cy = 900, 830
    for i, (bgname, lbl, badge) in enumerate((("btn_choice_selected", "Thêm thẻ STOP trước dòng chép", "badge_number"),
                                               ("btn_choice_visited", "Hỏi quản đốc Trâu trước", "badge_number"))):
        by = cy + i * 100
        scr.alpha_composite(nine(imgs[bgname], MARGINS[bgname], (860, 88)), (cx, by))
        scr.alpha_composite(imgs[badge], (cx + 24, by + 18))
        dr.text((cx + 46, by + 40), str(i + 1), fill=rgba("ink"), font=font(24), anchor="mm")
        dr.text((cx + 90, by + 40), lbl, fill=rgba("ink"), font=font(30), anchor="lm")
        if i == 1:
            scr.alpha_composite(imgs["icon_check_ink"].resize((36, 36), Image.LANCZOS), (cx + 500, by + 22))
    scr.alpha_composite(nine(imgs["nametag_factory"], MARGINS["nametag_factory"], (230, 50)), (150, 960))
    dr.text((265, 985), "Quản đốc Trâu", fill=rgba("paper"), font=font(26), anchor="mm")
    scr.convert("RGB").save(os.path.join(UI, "_preview", "menu_mockup.png"))


def main():
    build_buttons()
    build_panels()
    build_controls()
    build_icons()
    for sub in ("svg", "png", "png@2x", "_preview"):
        os.makedirs(os.path.join(UI, sub), exist_ok=True)
    imgs = {}
    for name, cv in ASSETS.items():
        cv.to_svg(os.path.join(UI, "svg", f"{name}.svg"))
        im1 = cv.to_image(1)
        im1.save(os.path.join(UI, "png", f"{name}.png"))
        cv.to_image(2).save(os.path.join(UI, "png@2x", f"{name}.png"))
        imgs[name] = im1
    theme_tres()
    preview(imgs)
    print(f"{len(ASSETS)} asset -> {UI}")


if __name__ == "__main__":
    main()
