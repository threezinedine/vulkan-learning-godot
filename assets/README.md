# Assets

Toàn bộ asset của game, tên file và tên node đều tiếng Anh. Thư mục bắt đầu bằng `_` (tools, blend, preview) có `.gdignore` nên Godot bỏ qua.

| Thư mục | Nội dung | Tiền tố |
|---|---|---|
| `characters/` | 16 nhân vật có rig và animation idle / walk / run | `chr_` |
| `environment/office/` | 20 món phòng hiệu trưởng | `office_` |
| `environment/factory/` | 10 trạm máy + 2 xưởng | `factory_` |
| `environment/city/` | cây, đèn, nhà, đường, công trình | `city_` |
| `ui/` | nút, khung, biểu tượng, Godot Theme | `btn_`, `panel_`, `icon_`… |
| `_shared_tools/naming.py` | bảng tên tiếng Anh dùng khi xuất (tên gốc trong script vẫn là tiếng Việt) | |

```
vulkan-learning/
├── assets/
│   ├── _shared_tools/
│   │   └── naming.py
│   ├── characters/
│   │   ├── _blend/  (16 files)
│   │   ├── _preview/  (49 files)
│   │   ├── _tools/
│   │   │   └── build_characters.py
│   │   ├── chr_ant/chr_ant.glb
│   │   ├── chr_beaver/chr_beaver.glb
│   │   ├── chr_buffalo/chr_buffalo.glb
│   │   ├── chr_duck/chr_duck.glb
│   │   ├── chr_frog/chr_frog.glb
│   │   ├── chr_hedgehog/chr_hedgehog.glb
│   │   ├── chr_horse/chr_horse.glb
│   │   ├── chr_owl/chr_owl.glb
│   │   ├── chr_parrot/chr_parrot.glb
│   │   ├── chr_rabbit/chr_rabbit.glb
│   │   ├── chr_rooster/chr_rooster.glb
│   │   ├── chr_rove_beetle/chr_rove_beetle.glb
│   │   ├── chr_sparrow/chr_sparrow.glb
│   │   ├── chr_squirrel/chr_squirrel.glb
│   │   ├── chr_stork/chr_stork.glb
│   │   ├── chr_woodpecker/chr_woodpecker.glb
│   │   └── README.md
│   ├── environment/
│   │   ├── _blend/  (3 files)
│   │   ├── _preview/  (52 files)
│   │   ├── _tools/
│   │   │   └── build_env.py
│   │   ├── city/
│   │   │   ├── city_apartment_5f.glb
│   │   │   ├── city_bush.glb
│   │   │   ├── city_fence_4m.glb
│   │   │   ├── city_grandstand.glb
│   │   │   ├── city_pondside_school.glb
│   │   │   ├── city_road_20m.glb
│   │   │   ├── city_shophouse_bookstore.glb
│   │   │   ├── city_shophouse_grocery.glb
│   │   │   ├── city_shophouse_tailor.glb
│   │   │   ├── city_street_lamp.glb
│   │   │   ├── city_telegraph_station.glb
│   │   │   ├── city_tree_flamboyant.glb
│   │   │   ├── city_tree_pine.glb
│   │   │   ├── city_tree_round.glb
│   │   │   └── city_warehouse.glb
│   │   ├── factory/
│   │   │   ├── factory_cargo_gate.glb
│   │   │   ├── factory_conveyor.glb
│   │   │   ├── factory_culling_machine.glb
│   │   │   ├── factory_depth_gauge.glb
│   │   │   ├── factory_paint_station.glb
│   │   │   ├── factory_pin_station.glb
│   │   │   ├── factory_print_gate.glb
│   │   │   ├── factory_print_shop.glb
│   │   │   ├── factory_small_workshop.glb
│   │   │   ├── factory_storage_rack.glb
│   │   │   ├── factory_string_machine.glb
│   │   │   └── factory_varnish_station.glb
│   │   ├── office/
│   │   │   ├── office_armchair.glb
│   │   │   ├── office_bookshelf.glb
│   │   │   ├── office_desk_lamp.glb
│   │   │   ├── office_door.glb
│   │   │   ├── office_filing_cabinet.glb
│   │   │   ├── office_floor_wood_1m.glb
│   │   │   ├── office_form_stack.glb
│   │   │   ├── office_hat_stand.glb
│   │   │   ├── office_pen_cup.glb
│   │   │   ├── office_potted_plant.glb
│   │   │   ├── office_principal_desk.glb
│   │   │   ├── office_review_desk.glb
│   │   │   ├── office_rug.glb
│   │   │   ├── office_stamp_tray.glb
│   │   │   ├── office_telegraph.glb
│   │   │   ├── office_waiting_bench.glb
│   │   │   ├── office_wall_1m.glb
│   │   │   ├── office_wall_board.glb
│   │   │   ├── office_wall_clock.glb
│   │   │   └── office_window.glb
│   │   └── README.md
│   └── ui/
│       ├── _preview/  (2 files)
│       ├── _tools/
│       │   └── build_ui.py
│       ├── png/  (73 files)
│       ├── png@2x/  (73 files)
│       ├── svg/  (73 files)
│       ├── README.md
│       └── ui_theme.tres
├── icon.svg
└── project.godot
```

Chi tiết từng bộ xem README trong thư mục tương ứng.
