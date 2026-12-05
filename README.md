# onelife-art

`OneLifeData7-2` 的独立美术重绘与 2× 高清贴图覆盖层仓库（风格：**现代高饱和矢量手绘游戏风**，彩色深棕描边 `#422010` + 哑光手绘质感 + 两段式赛璐璐明暗）。保持原版 `OneLifeData7-2` 严格只读，所有新贴图输出至 `sprites_hd/`。

## 仓库结构

- `sprite_pipeline/`：全量贴图解析、6 波次规划、离线拼装渲染、上下文导出、程序化矢量重建、整物反切、抠底对齐、硬指标质检与回归对比工具链。
- `sprites_hd/`：已通过全量质检的 2× 高清替换贴图（**2,379 / 2,379**，活跃素材覆盖率 **100.0%**；其余 58 张原版 `.tga` 经全库核查均为 0 引用的历史废弃/测试残留文件）。
- `comparisons/`：**97** 张 `ORIG vs NEW` 拼装对比验收图（涵盖 6 个波次全量素材及 23 位角色全年龄发型/五官 5 轮精修）。
- `style_anchor/`：风格锁定基准图。
- `data/`：全库贴图路由清单（`manifest.json`）、6 波次生产计划（`batch_plan.json`）与当前覆盖率报告（`coverage_report.json`）。

## 快速使用

```bash
pip install -r requirements.txt

# 将 OneLifeData7-2 克隆到同级目录后，可随时运行任意流水线命令：
python3 sprite_pipeline/pipeline.py --data-dir ../OneLifeData7-2 status --plan data/batch_plan.json --override-dir sprites_hd
python3 sprite_pipeline/pipeline.py --data-dir ../OneLifeData7-2 compare --override-dir sprites_hd --object-ids 1008 235 1137
```

更多子命令与波次调度说明见 [`sprite_pipeline/README.md`](sprite_pipeline/README.md)。

## Object Comparison Sheets

See [`comparisons/`](./comparisons/README.md) for all 97 side-by-side `ORIG vs NEW` object assembly comparison sheets.
