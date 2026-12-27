# Bộ giao diện menu

Theo slide "Giao diện hội thoại" (97–105) trong design doc. Cùng bảng màu và nét mực `#2B2D42` với nhân vật và môi trường.

```
ui/
  ui_theme.tres   ← Godot 4 Theme, gán vào Control gốc (hoặc Project Settings → GUI → Theme → Custom)
  png/            ← 1x, thiết kế cho màn 1920x1080 (theme dùng bộ này)
  png@2x/         ← 2x cho màn 4K
  svg/            ← bản gốc vector
  _preview/       ← menu_mockup.png (menu chính + cài đặt + lựa chọn), asset_sheet.png (tất cả asset)
  _tools/build_ui.py
```

## Có gì

| Nhóm | File | Ghi chú |
|---|---|---|
| Nút lựa chọn | `btn_choice_normal / _selected / _pressed / _visited / _disabled` | "Đang chọn" nền đồng, viền 8, nhô 6. "Đã chọn trước đó" (visited) nền kem, thêm icon `icon_check` |
| Nút chính | `btn_primary_normal / _hover / _pressed` | màu xưởng, chữ giấy |
| Nút phụ | `btn_secondary_normal / _hover / _pressed`, `btn_disabled` | giấy, hover chuyển đồng |
| Nút góc trên | `btn_icon_normal / _hover / _pressed` | nền mực 85% |
| Khung | `panel_dialog`, `panel_cream`, `panel_vulkan_corner`, `pin_brass` | viền 8, bo 8, bóng lệch 8 |
| Thẻ tên | `nametag_office / _factory / _school / _road`, `tag_vulkan_corner` | biển màu phe cắt góc |
| Chân dung | `portrait_frame_owl / _rooster / _buffalo / _rabbit` | 300x300, nền theo màu phe người nói |
| Cài đặt | `toggle_on / _off`, `checkbox_on / _off`, `slider_track / _fill / _grabber / _grabber_hover` | |
| Khác | `badge_number`, `badge_number_paper`, `arrow_next` | số thứ tự lựa chọn, dấu "trang tiếp" |
| Biểu tượng | `icon_<name>_light`, `icon_<name>_ink` (48x48) | hide_ui, log, auto_play, skip, play, pause, settings, home, back, close, sound, mute, save, notebook, check, lock, info |

Nút và khung đều cắt 9 mảnh nên co giãn theo chiều dài chữ mà không méo góc.

## Dùng trong Godot

Gán `ui_theme.tres` vào Control gốc. Sau đó đặt **Theme Type Variation** cho từng control:

| Variation | Gắn vào | Dùng cho |
|---|---|---|
| (mặc định) | Button | nút phụ: giấy, hover đồng |
| `ButtonPrimary` | Button | nút hành động chính: "Chơi tiếp", "Hiểu rồi, chơi tiếp" |
| `ButtonChoice` | Button | lựa chọn trong hội thoại. Khi có focus bàn phím thì hiện "đang chọn" |
| `ButtonChoiceVisited` | Button | lựa chọn đã chọn trước đó. Đặt icon là `icon_check_light` |
| `ButtonIcon` | Button | nút vuông góc trên. Đặt icon là `icon_*_light` |
| (mặc định) / `PanelCream` / `PanelVulkanCorner` | PanelContainer | khung menu, khung thoại, bảng Góc Vulkan |
| `NameTagOffice` / `NameTagFactory` / `NameTagSchool` / `NameTagRoad` / `TagVulkanCorner` | Label | thẻ tên người nói |

CheckButton, CheckBox, HSlider và ProgressBar tự nhận kiểu, không cần đặt variation.

Với biểu tượng trên nút, hãy dùng bản `_light`: theme tự tô lại màu cho hợp từng loại nút (mực trên nút giấy, giấy trên nút màu). Bản `_ink` để đặt trực tiếp lên nền giấy, như TextureRect.

**Font:** design dùng **Nunito** (đậm 600/800, giấy phép OFL). Máy này chưa có nên theme chưa gán font. Thêm file Nunito vào project rồi đặt ở Theme → Default Font. Ảnh xem trước tạm dùng Noto Sans.

## Dựng lại

```bash
python3 assets/ui/_tools/build_ui.py
```

Chạy từ thư mục `vulkan-learning`. Chỉ cần Python 3 và Pillow. Kích thước, màu và độ dày viền nằm ở đầu từng hàm `build_*`.
