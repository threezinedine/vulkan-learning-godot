"""English names for every exported asset.

The build scripts keep their original (Vietnamese) identifiers internally, because
animation code refers to bones by those names. Right before export, every asset,
node, bone and mesh is renamed with the tables below, so everything Godot sees
(file names, node names, bone names) is English.
"""
import re

CHARACTERS = {
    "nv_cu": "chr_owl",            # Thầy Cú, the principal
    "nv_trau": "chr_buffalo",      # Quản đốc Trâu, the foreman
    "nv_tho": "chr_rabbit",        # the intern (player)
    "nv_ga": "chr_rooster",        # Thanh tra Gà Trống, the inspector
    "nv_co": "chr_stork",
    "nv_vit": "chr_duck",
    "nv_kien": "chr_ant",
    "nv_kien_ba_khoang": "chr_rove_beetle",
    "nv_soc": "chr_squirrel",
    "nv_ech": "chr_frog",
    "nv_ngua": "chr_horse",
    "nv_chim_se": "chr_sparrow",
    "nv_vet": "chr_parrot",
    "nv_hai_ly": "chr_beaver",
    "nv_nhim": "chr_hedgehog",
    "nv_go_kien": "chr_woodpecker",
}

ENVIRONMENT = {
    # office
    "ph_ban_hieu_truong": "office_principal_desk",
    "ph_ban_soat_giay": "office_review_desk",
    "ph_bang_tuong": "office_wall_board",
    "ph_chau_cay": "office_potted_plant",
    "ph_chong_phieu": "office_form_stack",
    "ph_cua_ra_vao": "office_door",
    "ph_cua_so": "office_window",
    "ph_den_ban": "office_desk_lamp",
    "ph_dong_ho": "office_wall_clock",
    "ph_ghe_banh": "office_armchair",
    "ph_ghe_cho": "office_waiting_bench",
    "ph_gia_treo_mu": "office_hat_stand",
    "ph_khay_con_dau": "office_stamp_tray",
    "ph_may_dien_bao": "office_telegraph",
    "ph_ong_but": "office_pen_cup",
    "ph_san_go_1m": "office_floor_wood_1m",
    "ph_tham": "office_rug",
    "ph_tu_ho_so": "office_filing_cabinet",
    "ph_tu_sach": "office_bookshelf",
    "ph_tuong_1m": "office_wall_1m",
    # factory: stations are named after the pipeline stage they stand for
    "tm_cua_in": "factory_print_gate",             # graphics queue
    "tm_cua_cho_hang": "factory_cargo_gate",       # transfer queue
    "tm_tram_cam_ghim": "factory_pin_station",     # vertex shader
    "tm_may_bo_mat": "factory_culling_machine",    # culling
    "tm_may_cang_day": "factory_string_machine",   # rasterizer
    "tm_tram_ve_bia": "factory_paint_station",     # fragment shader
    "tm_may_so_do_xa": "factory_depth_gauge",      # depth test
    "tm_tram_vecni": "factory_varnish_station",    # blending
    "tm_bang_chuyen": "factory_conveyor",          # pipeline
    "tm_ke_kho": "factory_storage_rack",           # device-local memory
    "ct_xuong_in": "factory_print_shop",
    "ct_xuong_nho": "factory_small_workshop",
    # city
    "tp_cay_tan_tron": "city_tree_round",
    "tp_cay_phuong": "city_tree_flamboyant",
    "tp_cay_thong": "city_tree_pine",
    "tp_bui_cay": "city_bush",
    "tp_den_duong": "city_street_lamp",
    "tp_hang_rao": "city_fence_4m",
    "tp_nha_ong_tap_hoa": "city_shophouse_grocery",
    "tp_nha_ong_hieu_sach": "city_shophouse_bookstore",
    "tp_nha_ong_tiem_may": "city_shophouse_tailor",
    "tp_chung_cu_5": "city_apartment_5f",
    "tp_truong_bo_ao": "city_pondside_school",
    "ct_con_duong": "city_road_20m",
    "ct_nha_kho": "city_warehouse",
    "ct_tram_dien_bao": "city_telegraph_station",
    "ct_khan_dai": "city_grandstand",
}

ASSETS = {**CHARACTERS, **ENVIRONMENT}

# piece / bone names (without the asset prefix, side suffix or index)
PARTS_CHARACTER = {
    "ach": "yoke", "bom": "mane", "bung": "belly", "canh": "wing", "canh_mut": "wing_tip",
    "canh_ngon": "wing_feather", "chan": "foot", "chan_ngon": "toe", "chan_sau": "hind_foot",
    "chan_truoc": "front_foot", "co": "neck", "co_ao": "collar", "cuc": "button", "cuc_ao": "button",
    "dai": "sash", "dai_kinh": "goggle_strap", "dai_nguc": "chest_strap", "dau": "head",
    "dinh_dau": "head_top", "dui": "thigh", "duoi": "tail", "duoi_goc": "tail_base",
    "duoi_ngon": "tail_tip", "gai": "spine", "giua": "thorax", "goc": "root", "goi": "knee",
    "goi_sau": "hind_knee", "goi_truoc": "front_knee", "hong": "hips", "khan": "scarf",
    "khan_duoi": "scarf_tail", "khuyu": "elbow", "kinh": "glasses", "lung": "back", "ma": "cheek",
    "mao": "crest", "mat": "eye", "mat_nen": "face_disc", "mat_sang": "eye_shine",
    "mat_trang": "eye_white", "mat_truoc": "face", "mo": "beak", "mo_moc": "hooked_beak",
    "mom": "snout", "mong_sau": "hind_hoof", "mong_truoc": "front_hoof", "mu": "hat",
    "mu_dai": "hat_ribbon", "mu_de": "cap_base", "mu_luoi": "cap_brim", "mu_so": "cap_badge",
    "mu_tam": "mortarboard", "mu_tua": "tassel", "mui": "nose", "nguc": "chest", "no": "bow",
    "no_giua": "bow_knot", "quai": "strap", "que_bien": "sign_stick", "rang": "teeth",
    "rau": "antenna", "rau_dau": "antenna_tip", "soc": "stripe", "sung": "horn",
    "sung_ngon": "horn_tip", "tai": "ear", "tai_trong": "inner_ear", "tay": "hand",
    "tay_ngon_cai": "thumb", "than": "body", "that_lung": "belt", "tran": "forehead",
    "tui": "pocket", "u_mat": "eye_bump", "vach": "band", "vai": "shoulder", "yem": "apron",
    "yem_mao": "wattle", "yen": "saddle", "khung": "rig",
}
PARTS_ENVIRONMENT = {
    "bang": "belt", "bang_giay": "paper_tape", "bien": "sign", "bien_ten": "nameplate",
    "canh": "door_leaf", "chan": "curb", "co": "flag", "con_dau": "stamp", "cot": "pole",
    "cua": "door", "cua_cuon": "rolling_shutter", "cua_so": "window", "den": "lamp",
    "ghe": "seats", "hoa": "blossoms", "khung": "frame", "kim_gio": "hour_hand",
    "kim_phut": "minute_hand", "kinh": "glass", "mai": "roof", "ngan": "drawer",
    "ngan_keo": "drawer", "nha_phu": "annex", "phim": "keys", "phong_hieu_truong": "principal_office",
    "quay": "counter", "sach_tang": "books_shelf", "tam": "panel", "tam_khoang_cach": "distance_plate",
    "tan": "canopy", "than": "body", "thanh_chan": "barrier", "to": "sheet",
    "tranh_mau": "color_chart",
}


def part(name, domain):
    """'canh_ngon2_L' -> 'wing_feather2_L'. Unknown names are returned unchanged."""
    table = PARTS_CHARACTER if domain == "character" else PARTS_ENVIRONMENT
    base = re.sub(r"[_\d]+$", "", name)
    base = re.sub(r"_(L|R)$", "", base)
    base = re.sub(r"[_\d]+$", "", base)
    if base not in table:
        return name
    return table[base] + name[len(base):]


def full(name, domain):
    """Rename '<asset>_<piece>' or '<asset>' to English."""
    for vi in sorted(ASSETS, key=len, reverse=True):
        if name == vi:
            return ASSETS[vi]
        if name.startswith(vi + "_"):
            return ASSETS[vi] + "_" + part(name[len(vi) + 1:], domain)
    return part(name, domain)
