# Nhân vật 3D (game học Vulkan)

Dựng từ `../../../design-docs/thiet-ke-2d-asset-game-hoc-vulkan.pptx` (bản 2): 16 nhân vật, mỗi con nằm trong 1 thư mục riêng.

```
characters/
  chr_<animal>/chr_<animal>.glb ← kéo file này vào Godot
  _blend/chr_<animal>.blend  ← file Blender để sửa tay (có .gdignore, Godot bỏ qua)
  _preview/                 ← ảnh xem nhanh (rest / walk / run), lineup.png = cả dàn
  _tools/build_characters.py← script dựng lại toàn bộ
```

| Thư mục | Nhân vật | Cao | Tam giác / ngân sách |
|---|---|---|---|
| chr_owl | Thầy hiệu trưởng Cú | 1,55 m | 1978 / 5000 |
| chr_buffalo | Quản đốc Trâu | 1,83 m | 3408 / 5000 |
| chr_rabbit | Thực tập sinh (người chơi) | 1,16 m | 2516 / 5000 |
| chr_rooster | Gà trống thanh tra | 1,00 m | 1802 / 3000 |
| chr_stork | Cô Tổng phụ trách (cò) | 1,45 m | 1720 / 3000 |
| chr_duck | Vịt con | 0,51 m | 368 / 500 |
| chr_ant | Kiến thợ | 0,41 m | 860 / 900 |
| chr_rove_beetle | Kiến ba khoang | 0,41 m | 888 / 900 |
| chr_squirrel | Sóc ghi phiếu | 0,69 m | 1896 / 3000 |
| chr_frog | Ếch gác cửa | 0,55 m | 1788 / 3000 |
| chr_horse | Ngựa thồ (4 chân) | 1,30 m | 1684 / 3000 |
| chr_sparrow | Chim sẻ đưa chuông | 0,44 m | 1494 / 3000 |
| chr_parrot | Vẹt phiên dịch | 0,65 m | 1366 / 3000 |
| chr_beaver | Hải ly thợ lắp | 0,77 m | 1808 / 3000 |
| chr_hedgehog | Nhím giữ kho khay | 0,55 m | 1622 / 3000 |
| chr_woodpecker | Gõ kiến điện báo viên | 0,69 m | 1584 / 3000 |

## Theo đúng quy tắc trong slide "Dựng 3D"

- 1 đơn vị = 1 m, trục Y lên. **Mặt trước nhìn về -Z** (hướng forward của Godot). Gốc toạ độ ở sàn, giữa hai chân.
- **Rig mảnh cứng, không skin:** mỗi mảnh là 1 mesh riêng tên `chr_<animal>_<part>` (vd. `chr_buffalo_hand_R`), gắn vào đúng 1 khớp. Gốc của mảnh nằm ở khớp xoay. `_R` là bên phải nhân vật.
- Tên khớp: `root → hips → thigh/knee/foot`, `chest → head`, `shoulder → elbow → hand`. Chim dùng `wing` thay cho tay, cò có `neck1/neck2`, ngựa có `front_foot/hind_foot` và `front_knee/hind_knee`.
- Có khớp làm điểm gắn đồ: `hand_R`, `hand_L` (gắn vào lòng bàn tay), cùng `head_top` (Cú), `belt` và `ear` (Trâu), `forehead` (thỏ), `collar` (gà), `hips_L` (cò), `sign_stick` (vịt), `yoke_R`, `yoke_L`, `saddle` (ngựa). Trong Godot, thêm `BoneAttachment3D` vào khớp đó rồi đặt đồ cầm làm con của nó.
- Vật liệu phẳng, chỉ có màu nền lấy từ bảng màu chung, không ánh kim, không bóng loáng. Bóng 2 bậc và viền mực `#2B2D42` để shader toon trong Godot làm.

## Animation

Con nào cũng có 3 vòng lặp, khoá ở 12 hình/giây (đúng cảm giác búp bê gỗ trong design):

| Tên trong file | Trong Godot | Dài |
|---|---|---|
| `idle-loop` | `idle` | 2 giây |
| `walk-loop` | `walk` | 1 giây |
| `run-loop` | `run` | 0,67 giây |

- Hậu tố `-loop` là để Godot tự bật lặp khi import. Nếu bản Godot của bạn không tự bật, chọn file `.glb` → tab Import → Animation → đặt Loop Mode = Linear.
- Đi và chạy là **tại chỗ**: code game tự di chuyển nhân vật.
- Idle và walk bắt đầu và kết thúc ở tư thế gốc. Run thì giữ người hơi đổ về trước suốt vòng lặp, nên đầu và cuối vòng vẫn trùng nhau, chỉ là không đúng tư thế gốc.
- Vịt con và kiến dùng chung 1 animation cho cả đám (MultiMesh/lệch pha), như design yêu cầu.

## Dựng lại

```bash
cd vulkan-learning
blender -b --factory-startup -P assets/characters/_tools/build_characters.py -- all
```

Hoặc chỉ một con: `... -- chr_buffalo`. Mỗi con là một hàm `make_<ten>()` trong script (tên gốc tiếng Việt, ví dụ `make_trau`; bảng đổi tên nằm ở `../_shared_tools/naming.py`), sửa kích thước hay màu ở đó rồi chạy lại. Script sẽ ghi đè `.glb`, `.blend` và ảnh xem trước.

## Chưa làm (để đợt sau)

- Mắt và miệng đang là khối 3D. Theo design thì đây là texture đổi được để làm biểu cảm.
- Chưa có đồ cầm tay (sổ, bút, thẻ STOP…). Chúng là asset đạo cụ riêng, chỉ cần gắn vào khớp điểm gắn đồ.
- Mới có idle, walk, run. Các vòng lặp riêng trong tấm rig của từng con (gật đầu, đánh trống, thổi còi…) chưa làm.
