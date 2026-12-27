# Asset môi trường: văn phòng, xưởng, thành phố

Dựng theo các slide Công trình, Trạm máy, Đồ trong phòng hiệu trưởng và Cây cối/Thành phố trong
`../../../design-docs/thiet-ke-2d-asset-game-hoc-vulkan.pptx`. Dùng chung bảng màu và kiểu khối với dàn nhân vật
trong `../characters/`: khối bo tròn, màu phẳng, viền và bóng do shader toon làm.

```
environment/
  office/   20 món phòng hiệu trưởng   office_*.glb
  factory/  10 trạm máy + 2 xưởng      factory_*.glb
  city/     cây, đèn, nhà, đường...    city_*.glb
  _blend/   office.blend, factory.blend, city.blend (cả bộ xếp hàng ngang để sửa tay)
  _preview/ ảnh từng món, set_*.png (cả bộ), scene_office.png, scene_street.png (ghép với nhân vật)
  _tools/build_env.py
```

Các thư mục `_blend`, `_preview`, `_tools` có file `.gdignore` nên Godot sẽ bỏ qua.

## Quy tắc chung

- 1 đơn vị = 1 m. Mặt trước nhìn về -Z của Godot.
- Gốc toạ độ:
  - đồ sàn: giữa đáy;
  - đồ tường (cửa, cửa sổ, đồng hồ, bảng tường, mảnh tường): ở mặt áp tường;
  - mảnh sàn: mặt trên ở y = 0.
- Mỗi món là 1 node gốc. Các mảnh con tên `<asset>_<part>`. Mảnh cần chuyển động thì đứng rời, gốc ở khớp xoay:

| Món | Mảnh rời |
|---|---|
| office_principal_desk | `drawer_R1..3`, `drawer_L1..3` (kéo theo +Z của Godot) |
| office_filing_cabinet | `drawer_1..4` |
| office_door | `door_leaf`, xoay quanh bản lề |
| office_wall_clock | `hour_hand`, `minute_hand`, xoay quanh tâm |
| office_stamp_tray | `stamp`, nhấc ra được |
| office_form_stack | `sheet_1..5`, ẩn bớt theo số lệnh đang chờ |
| office_telegraph | `keys`, phím gõ |
| factory_print_gate, factory_cargo_gate | `door_leaf_R`, `door_leaf_L` |
| factory_conveyor | `panel_1..4`, tấm trên băng |
| city_road_20m | `barrier`, thanh chắn nâng lên |
| city_warehouse | `door` |

- Ghép lặp lại: `office_floor_wood_1m`, `office_wall_1m` (cao 2,6 m, dày 10 cm), `city_fence_4m` (4 m), `city_road_20m` (20 m).
- Số tam giác đều dưới ngân sách của slide: đồ trong phòng ≤ 800, trạm máy ≤ 3000, công trình ≤ 1500, cây/đèn ≤ 600.

## Chưa làm

- Chữ trên biển ("HIỆU TRƯỞNG", "CỬA IN · 0", "TẠP HOÁ"…): mới có tấm biển. Chữ sẽ là decal dán lên.
- Khán đài chỉ có bậc và ghế. 64 vịt con đặt riêng bằng `chr_duck` (MultiMesh).
- Bản đồ khu (slide 65) chưa ghép thành scene.

## Dựng lại

```bash
cd vulkan-learning
blender -b --factory-startup -P assets/environment/_tools/build_env.py -- all
```

Hoặc từng bộ: `-- office`, `-- factory`, `-- city`. Mỗi món là một hàm trong script, đặt theo tên gốc tiếng Việt (ví dụ `ph_ban_hieu_truong` cho `office_principal_desk`); bảng đổi tên nằm ở `../_shared_tools/naming.py`.
