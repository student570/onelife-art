# Object Comparison Sheets (`ORIG vs NEW`)

This directory stores side-by-side **original vs. HD redesigned** composite comparison sheets for verified objects in `onelife-art`.

| File | Objects Included (Object IDs) | Status |
| :--- | :--- | :--- |
| [`01_animals_final_compare.png`](./01_animals_final_compare.png) | Wolf (`418`), Turkey (`2174`), Domestic Sheep (`575`), Pit Bull Puppy (`1643`), Captured Horse (`771`), Mouflon with Lamb (`532`) | Verified |
| [`02_structures_nature_final_compare.png`](./02_structures_nature_final_compare.png) | Unpowered Pump Head / Stone Well (`2387`), Rubber Tree (`2135`), Wooden Box (`434`), Newcomen Tower (`2247`), Basket of Charcoal (`298`), Mouflon Bones (`566`), Grave (`88`) | Verified |
| [`03_tools_tech_final_compare.png`](./03_tools_tech_final_compare.png) | Vacuum Triode (`2641`), Boards with Froe (`469`), Milkweed Sprout (`218`), Steel Blade Blank (`452`) | Verified |
| [`04_rocket_pipe_final_compare.png`](./04_rocket_pipe_final_compare.png) | Unpowered Rocket / Retro Space Capsule (`4958`), South-facing Sprinkler Pipe (`4349`) | Verified |
| [`05_radio_coals_final_compare.png`](./05_radio_coals_final_compare.png) | Operating High Frequency Transmitter (`2610`), Hot Coals (`85`) | Verified |

## Regenerate a Comparison Sheet

```bash
python3 sprite_pipeline/pipeline.py compare \
  --override-dir sprites_hd \
  --object-ids 418 771 2387 \
  --out comparisons/custom_compare.png
```
| `08_camp_oven_compare.png` | Wave 1 第 9 批 A 组：土坯烤炉内膛(`538`)、篝火底堆(`263`)、灰烬(`271`)、堆肥土垄(`988`)、休耕麦茬(`1155`)、敞开木门(`1175`)、领地栅栏(`2739`)、玫瑰种子(`1301`)、粉玫瑰(`1305`) |
| `09_goose_props_compare.png` | Wave 1 第 9 批 B 组：家鹅(`Obj 1256`, 整图反切 3 部件)、醋栗浆果(`156`)、铁矿坑(`1194`)、玻璃吹制长管(`2425`)、木炭条(`1688`) |
| `10_oven_props_compare.png` | Wave 1 第 10 批 A 组：补全土坯烤炉(`534`)、堆肥前景土堆(`738`)、木门柔化底影(`371`)，及导线(`2472`)、灌溉管弯头(`3291`)、羊羔麻绳(`915`)、未涂装航天舱尾段(`3408`)、飞虫(`307`)、南瓜籽(`1452`) |
| `11_boar_collie_compare.png` | Wave 1 第 10 批 B 组：野猪(`Obj 1323`, 7 部件整图反切) 与 柯利牧羊犬(`Obj 1657`, 7 部件整图反切) |
| `12_shepherd_beagle_compare.png` | Wave 1 第 11 批 A 组：德国牧羊犬(`Obj 1658`, 7 部件整图反切) 与 比格犬(`Obj 1660`, 7 部件整图反切) |
| `13_airedale_poodle_compare.png` | Wave 1 第 11 批 B 组：万能梗(`Obj 1661`, 7 部件整图反切) 与 贵宾犬(`Obj 1662`, 7 部件整图反切) |
| `14_dogs3_compare.png` | Wave 1 第 12 批 A 组：腊肠犬(`Obj 1663`)、雪纳瑞(`Obj 1664`)、吉娃娃(`Obj 1665`) 整图反切（共 21 部件，成年犬种全部收齐） |
| `15_props_b12b_compare.png` | Wave 1 第 12 批 B 组：红豆杉枝条(`1860`)、烤火鸡肉(`2127`)、终末石(`2368`)、铜天线(`2407`)、检波器(`2431/2432`)、灯泡触点(`2439`)、石块(`144`)、石墙柔化底影(`364`) |
| `16_bison_piglet_compare.png` | Wave 1 第 13 批 A 组：美洲野牛(`Obj 1435`)、小野牛(`Obj 1437`)、小野猪(`Obj 1324`) 整图反切（共 23 部件） |
| `17_wall_props_compare.png` | Wave 1 第 13 批 B 组：石墙块(`1181`)、野兔双耳(`451/452`)、南瓜块(`1516`)、红豆杉盆景(`1866`)、终末石座(`2370`)、铸铁棒(`2428`)、完整钢管(`3073`)、徽章红叉(`3068`) |
| `18_cow_piglet_compare.png` | Wave 1 第 14 批 A 组：家牛(`1458`)、牛犊(`1459`)、家猪幼崽(`1327`) 整图反切（24 张精灵） |
| `19_puppies3_compare.png` | Wave 1 第 14 批 B 组：德牧幼犬(`1633`)、万能梗幼犬(`1647`)、雪纳瑞幼犬(`1651`) 整图反切（18 张精灵） |
| `20_puppies5_compare.png` | Wave 1 第 15 批 A 组：柯利/比格/贵宾/腊肠/吉娃娃 5 只幼犬整图反切（31 张精灵，全部幼犬收官） |
| `21_props_b15b_compare.png` | Wave 1 第 15 批 B 组：钢棒/焦油坑/麦克风/胶布翼/木栅栏/木桩/水井架/雪堆/螺旋桨/奶油 + 石墙黑线叠层 `813` 清理（11 张精灵） |
| `22_w1_finale_animals_compare.png` | Wave 1 收官第 16 批 A 组：野兔头须(`450/471/472`)、剪毛羊(`965`)、小羊(`983`)、灰狼/棕熊羽箭与水滴贴片(`770-773/1001-1002`)（11 张精灵） |
| `23_w1_finale_tech_compare.png` | Wave 1 收官第 16 批 B 组：复古太空舱 4 阶段(`3409-3412`)、蒸汽云(`2154/2156`)、活塞(`2165`)、电磁线圈(`2441`)、字母 P(`1222`)、南瓜籽(`1453`)（Wave 1 100% 收官！） |
| `24_w2_eyes43_compare.png` | Wave 2 第 1 批 A 组：全套 43 张人物眼睛与眉毛（4× 超采样矢量手绘 + 10 组跨年龄宿主头预览） |
| `25_w2_hair1_compare.png` | Wave 2 第 1 批 B 组：前 12 张发型与胡须（Female001 & Male002 全年龄段 + 实景佩戴预览） |
| `26_w2_mouths90_compare.png` | Wave 2 第 2 批 A 组：全套 90 张人物嘴型/雀斑/皱纹（4× 超采样矢量手绘 + 12 组角色拼装预览） |
| `27_w2_hair2_compare.png` | Wave 2 第 2 批 B 组：14 张发型与胡须（Male002 胡须、Female003 金卷发、Female004 黑直发全年龄段） |
| `28_w2_misc15_compare.png` | Wave 2 第 3 批 A 组：全部 15 张非发型角色杂项（婴儿哭笑特效、动态肤色轮廓填色、Jason 彩蛋特征） |
| `29_w2_hair3_compare.png` | Wave 2 第 3 批 B 组：16 张发型精灵（Female004 高丸子头、Male005 金卷发、Female006 黑长直全年龄段） |
| `30_w2_hair007_008_compare.png` | Wave 2 第 4 批 A 组：Male007 与 Male008 两个角色家族全套 19 张发型与胡须（含 7 张矢量乘法线） |
| `31_w2_hair009_010_compare.png` | Wave 2 第 4 批 B 组：Female009 与 Male010 两个角色家族全套 14 张卷发与胡须 |
| `32_w2_hair011_012_compare.png` | Wave 2 第 5 批 A 组：Female011 垂辫与 Male012 偏分全套 16 张发型 |
| `33_w2_hair013_014_compare.png` | Wave 2 第 5 批 B 组：Female013 姜橙马尾与 Male014 炭黑卷发全套 14 张发型 |
| `34_w2_hair015_017_compare.png` | Wave 2 第 6 批 A：`015`、`016`、`017` 家族共 21 张头发/胡须精灵（含角色实景预览） |
| `35_w2_hair018_compare.png` | Wave 2 第 6 批 B：`018` 家族共 18 张编发/老年发髻精灵（含角色实景预览） |
| `36_w2_hair019_020_compare.png` | Wave 2 收官批 7A：`019`、`020` 家族共 17 张头发/胡须/胸毛精灵（含角色实景预览） |
| `37_w2_hair021_022_compare.png` | Wave 2 收官批 7B：`021`、`022` 家族共 15 张卷发/波浪发/胡须精灵（Wave 2 100% 达成！） |
| `38_w3_b1a_bottles_compare.png` | Wave 3 第 1 批 A：炼金玻璃瓶/液体 A–D/粉末 A–D/漏斗及高光 12 张动态染色套装（覆盖 205 宿主） |
| `39_w3_b1b_props_compare.png` | Wave 3 第 1 批 B：高频染色道具（礼帽/圆顶帽/白玫瑰/分类牌/木盘/陶盘/纸条/弯杆 + 木桩 4 件套，12 张） |
| `40_w3_b2b_vessels_fx_compare.png` | Wave 3 第 2 批 B：木桶/碗/陶罐液面、3 帧火焰/余烬/烛光、复古灯泡与玻璃滴 16 张动态染色底图 |
| `41_w3_b3b_terrain_horse_compare.png` | Wave 3 第 3 批 B：领地栅栏/木桌/窑炉裂缝、沙坑/鹅塘/冰洞/橡胶树、马匹鞍缰与多色斗篷 12 张动态染色底图 |
| `42_w3_b2a_vehicles_rail_compare.png` | Wave 3 第 2 批 A：跑车染色车身、矿车与无缝铁轨、纽科门蒸汽与阀门、抹灰墙与沥青路（13 张） |
| `43_w3_b3a_tools_materials_compare.png` | Wave 3 第 3 批 A：工具杆件、谷物/矿石/土壤/颜料粉堆、骰子面与掉落衣物 15 张动态染色底图 |
| `44_w3_b5b_food_outdoor_compare.png` | Wave 3 第 5 批 B：鲜虾 4 件套/熟鱼/玉米饼/鲜奶油/南瓜灯、兔皮水袋/紫杉弓与沙土堆（18 张） |
- `45_w3_b4a_crops_food_compare.png` — Wave 3 Batch 4A: Crops & Food (16 dynamically tinted sprites)
- `46_w3_b4b_clothing_wool_compare.png` — Wave 3 Batch 4B: Clothing & Wool (15 dynamically tinted sprites)
- `47_w3_b5a_metal_building_compare.png` — Wave 3 Batch 5A: Metal, Building, PlasterWall & Glass (16 dynamically tinted sprites)
- `48_w3_b6a_steel_engine_compare.png` — Wave 3 Batch 6A: Forged Steel Tools & Engine White Parts (24 dynamically tinted sprites)
- `49_w3_b7b_food_bowls_compare.png` — Wave 3 Batch 7B: Food, GarlicShrimp, Bowls & Cooking (19 dynamically tinted sprites — Wave 3 Finale)
- `50_w3_b6b_rifts_floors_compare.png` — Wave 3 Batch 6B: Rifts, Capsule FX, Glass, Letters & Floors (20 dynamically tinted/additive sprites)
- `51_w3_b7a_animals_plants_compare.png` — Wave 3 Batch 7A: Animals, Boots, Rubble & Plants (21 dynamically tinted sprites — Wave 3 100% Complete!)
- `52_w4_b1a_smoke_ties_compare.png` — Wave 4 Batch 1A: Smoke, Ties, Feathers, Pond & EdgeOfWorld (22 multiplicative overlays)
- `53_w4_b2a_small_letters_compare.png` — Wave 4 Batch 2A: SmallLetters A–X Typography Set (22 multiplicative ink overlays)
- `54_w4_b1b_belltower_grooves_compare.png` — Wave 4 Batch 1B: BellTower Moss, Phonograph, Grooves, IceHole & Overlays (22 multiplicative overlays)
- `55_w4_b2b_cracks_status_compare.png` — Wave 4 Batch 2B: AgeCracks, StoneWallOutline, BowlWaterTrans & Status Overlays (26 multiplicative overlays)
- `56_w4_b3a_cards_dice_compare.png` — Wave 4 Batch 3A: Playing Cards Suits, Red/Black Ranks & DiePips (36 multiplicative overlays)
- `57_w4_b3b_tech_fishing_compare.png` — Wave 4 Batch 3B: Tech, Fishing, Dough, Engine, Airplane & Status Overlays (26 multiplicative overlays)
- `58_w4_b4a_skin_tattoos_snow_compare.png` — Wave 4 Batch 4A: Dehydration, HeatStroke, Tattoos A–F, SnowWalls, Spring & SlotBox (26 multiplicative overlays)
- `59_w4_b4b_glass_spray_finale_compare.png` — Wave 4 Batch 4B: GlassClear, Crops, Spray, DeliveryWord & StatueGrain (23 multiplicative overlays — Wave 4 100% Complete!)
- `60_w5_b1a_early_flora_rocks_compare.png` — Wave 5 Batch 1A: Early Flora, SharpRock, BigRock, Gooseberry, WildCarrot, Milkweed & MonarchButterfly (24 sprites)
| 61 | `61_w5_b1b_fire_pine_clay_compare.png` | Wave 5 Batch 1B: Fire, Branches, Pine Walls, Reeds & Clay (26 sprites: 256–398) |
| 62 | `62_w5_b2a_goose_adobe_rabbit_compare.png` | Wave 5 Batch 2A: Sapling, Goose, Adobe Walls, Snare & Rabbit Family (30 sprites: 401–478) |
| 63 | `63_w5_b2b_fur_soil_bakery_compare.png` | Wave 5 Batch 2B: Rabbit Fur Gear, Soil, Wheat & Clay Bakery (27 sprites: 479–539) |
| 64 | `64_w5_b3b_carrot_claypit_compare.png` | Wave 5 Batch 3B: Dry/Dead BerryBush, Carrots, ClayPit, SoilPit, PondRings & WolfSkin (21 sprites: 715–768) |
| 65 | `65_w5_b3a_forge_trees_compare.png` | Wave 5 Batch 3A: Forge, Iron, Wood & Classic Trees (32 sprites: 540–708) |
| 66 | `66_w5_b4a_tools_phonograph_compare.png` | Wave 5 Batch 4A: WolfSkin, Steel Tools, Phonograph, PieSlices & Shovel (29 sprites: 769–834) |
| 67 | `67_w5_b4b_trees_sheep_fence_compare.png` | Wave 5 Batch 4B: Rocks, DeadGoose, Willow, BaldCypress, SheepMeat & Fence (30 sprites: 836–945) |
| 68 | `68_w5_b5a_wool_bear_well_compare.png` | Wave 5 Batch 5A: Fence, Wool/Yarn, Lamb, BearCave, Well & Gold Mining (31 sprites: 955–1035) |
| 69 | `69_w5_b5b_arctic_dyes_cactus_compare.png` | Wave 5 Batch 5B: Crowns, Penguin, Seal, Dyes, MurderGrave & BarrelCactus (28 sprites: 1036–1072) |
| 70 | `70_w5_b6a_snake_monolith_flora_compare.png` | Wave 5 Batch 6A: RattleSnake, Lasso, DeadTree, SeedingCarrots, Worm, Monolith, Burdock & WildOnion (30 sprites: 1074–1120) |
| 71 | `71_w5_b7a_mining_signs_letters_compare.png` | Wave 5 Batch 7A: Lock, IronOreVein, MiningRig, Signs & All Carved Letters (34 sprites: 1190–1233) |
| 72 | `72_w5_b6b_belltower_rag_stonewall_compare.png` | Wave 5 Batch 6B: BellTower, BrokenTools, RagClothing, Door, Lock, Key & StoneWall (31 sprites: 1126–1185) |
| 73 | `73_w5_b7b_roses_compare.png` | Wave 5 Batch 7B: WildRose, RoseHip & DomesticRose Red/Pink/White (28 sprites: 1294–1325) |
| 74 | `74_w5_b8a_corn_popcorn_potato_compare.png` | Wave 5 Batch 8A: BallThread, Teosinte, Corn, StrawHat, Popcorn & WildPotato (29 sprites: 1353–1381) |
| 75 | `75_w5_b8b_potato_bean_compare.png` | Wave 5 Batch 8B: PotatoPlant, WildBean, PotatoMound, PotatoEye, BeanSprout & BeanPods (29 sprites, 1384–1421) | 4× PyCairo |
| 76 | `76_w5_b9a_squash_cabbage_compare.png` | Wave 5 Batch 9A: BeanChaff, Squash & Cabbage Crops (28 sprites, 1422–1505) | 4× PyCairo |
| 77 | `77_w5_b9b_kitchen_goose_chef_compare.png` | Wave 5 Batch 9B: Kraut/Stew, DomesticGoose, Tortilla/Taco/Burrito & Chef Gear (27 sprites, 1507–1600) | 4× PyCairo |
| 78 | `78_w5_b10a_pig_bread_tracks_compare.png` | Wave 5 Batch 10A: DomesticPig, Carnitas, Bread, Butter, Tracks, Steam & Paper (33 sprites, 1565–1686) | 4× PyCairo |
| 79 | `79_w5_b10b_wolf_bonsai_expr_compare.png` | Wave 5 Batch 10B: WolfPuppy, Saplings, YewBonsai, Facial Expressions & FlatFloppyBasket (28 sprites, 1720–1908) | 4× PyCairo |
| 80 | `80_w5_b11a_mango_fishing_oilpalm_compare.png` | Wave 5 Batch 11A: Mango, Minerals, Cards, Fishing & OilPalm (31 sprites, 1911–2082) | 4× PyCairo |
| 81 | `81_w5_b11b_banana_turkey_engine_compare.png` | Wave 5 Batch 11B: BananaTree, Tire/Ball, TurkeyMeat & Newcomen/Rubber Engine Parts (33 sprites, 2083–2225) | 4× PyCairo |
| 82 | `82_w5_b12a_winter_candle_snowman_compare.png` | Wave 5 Batch 12A: Winter Holiday — Candles, Snowman, Snowballs, SantaHat & Garland (33 sprites, 2256–2352) | 4× PyCairo |
| 83 | `83_w5_b12b_cardinal_metal_glass_compare.png` | Wave 5 Batch 12B: Cardinal, Metallurgy, Copper/Zinc, Ores & Glassmaking (32 sprites, 2305–2426) | 4× PyCairo |
| 84 | `84_w5_b13a_radio_loom_emotes_compare.png` | Wave 5 Batch 13A: Radio/Electronics, Loom/Cloth/Wings & Emote Expressions (30 sprites, 2435–2523) | 4× PyCairo |
| 85 | `85_w5_b13b_sugarcane_icecream_pepper_compare.png` | Wave 5 Batch 13B: Sugarcane, Spoon, IceCream, SnowBucket, WildPepper & WildTomato (34 sprites, 2544–2603) | 4× PyCairo |
| 86 | `86_w5_b14a_net_shrimp_tomato_pepper_compare.png` | Wave 5 Batch 14A: Fishing Net, Shrimp, Domestic Tomato & Pepper Crops (29 sprites, 2572–2633) | 4× PyCairo |
| 87 | `87_w5_b14b_onion_salsa_chips_compare.png` | Wave 5 Batch 14B: Onion Crops, ChoppedTomato, Salsa & TortillaChips (29 sprites, 2634–2665) | 4× PyCairo |
| 88 | `88_w5_b15a_fries_fence_camera_compare.png` | Wave 5 Batch 15A: FrenchFries, Ketchup, Footwear, PropertyFence & Camera (29 sprites, 2666–2757) | 4× PyCairo |
| 89 | `89_w5_b15b_halloween_snow_arch_compare.png` | Wave 5 Batch 15B: Architecture, Halloween Masks/Pumpkin & Snow Structures (32 sprites, 2798–2964) | 4× PyCairo |
| 90 | `90_w5_b16a_grapes_wine_pumpkinpie_compare.png` | Wave 5 Batch 16A: Grapes, Cabernet Winery & Pumpkin Pie (35 sprites, 2974–3055) | 4× PyCairo |
| 91 | `91_w5_b16b_badges_tracks_misc_compare.png` | Wave 5 Batch 16B: Badges, TestTrack, Scrap/Ore, Crock & Misc Overlays (29 sprites, 3057–3136) | 4× PyCairo |
| 92 | `92_w5_b17a_cucumber_dill_bay_compare.png` | Wave 5 Batch 17A: Cucumber, Dill & BayTree Herbs (24 sprites, 3146–3263) | 4× PyCairo |
| 93 | `93_w5_b17b_garlic_peppervine_compare.png` | Wave 5 Batch 17B: Garlic Crops, PepperVine, GarlicShrimp & StarvingMouth_out (34 sprites, 3185–3266) | 4× PyCairo |
| 94 | `94_w5_b18b_truck_rocket_finale_compare.png` | Wave 5 Batch 18B (Grand Finale): Truck, Industrial/Farm Props & THE SPACE ROCKET (30 sprites, 3330–3419) | 4× PyCairo |
| 95 | 95_w5_b18a_pipes_roads_paver_compare.png | Wave 5 Batch 18A: SprinklerPipes, Blacktop/RoadLines, Gravel, Paver & Fence Overlays (24 sprites, 3285–3329) | 4× PyCairo |
| 96 | `96_all_chars_hair_head_fixed_part1.png` | 角色发型与头部适配专项修复全览（上）：Female001–Male012 三年龄段实景装配验证 | 4× PyCairo |
| 97 | `97_all_chars_hair_head_fixed_part2.png` | 角色发型与头部适配专项修复全览（下）：Female013–Jason 三年龄段实景装配验证 | 4× PyCairo |
