# OneLifeData7-2 全量贴图替换流水线（现代高饱和矢量手绘风）

保持 `OneLifeData7-2/` 严格只读，所有中间产物、进度断点与最终 2× 覆盖层输出至 `sprite_pipeline/output/`。

## 模块清单

- `ol_data.py`：解析 `sprites/*.txt/.tga` 与 `objects/*.txt`
- `manifest.py`：全库 2,437 张贴图扫描与分类路由
- `batch_plan.py`：将 2,379 张有效贴图自动划分为 6 个生产波次（按复用度倒序）
- `procedural.py`：程序化 2× 矢量重建（阴影、头部/躯干染色底图、四肢线条）
- `slicer.py`：整物/整头重绘后的精确坐标反切（消除双层碗口与角色五官错位）
- `backends.py`：可插拔图生图后端（`gemini` / `openai` / `dryrun`）与统一画风提示词
- `postprocess.py`：边缘泛洪抠底、轮廓/质心对齐、染色提亮、`mult=1` 白底归一化与硬指标质检
- `orchestrator.py`：断点续跑、并发执行、QA 自动重试与人工复核分流
- `compare.py`：自动定位受影响物品并生成“原版 vs 新版”回归对比图
- `export_overlay.py`：打包最终 `release_overlay/sprites_hd/` 覆盖层与覆盖率报告
- `pipeline.py`：统一命令行入口

## 全量替换执行顺序

```bash
# 1. 全库建档 & 生成 6 波次生产计划
python3 sprite_pipeline/pipeline.py manifest
python3 sprite_pipeline/pipeline.py plan

# 2. Wave 0：零成本程序化生成全部阴影、底图与四肢（几秒跑完）
python3 sprite_pipeline/pipeline.py run-wave --wave wave0_procedural

# 3. Wave 1~5：接入 Gemini 或 OpenAI 图生图 API 批量并发重绘（自动断点续跑 + IoU 质检拦截）
export GEMINI_API_KEY="你的密钥"
python3 sprite_pipeline/pipeline.py run-wave --wave wave1_high_impact_shared --backend gemini --workers 4
python3 sprite_pipeline/pipeline.py run-wave --wave wave2_character_features --backend gemini --workers 4
python3 sprite_pipeline/pipeline.py run-wave --wave wave3_tinted_bases --backend gemini --workers 4
python3 sprite_pipeline/pipeline.py run-wave --wave wave4_mult_overlays --backend gemini --workers 4
python3 sprite_pipeline/pipeline.py run-wave --wave wave5_remaining_props --backend gemini --workers 4

# 4. 随时查看各波次进度与待复核数
python3 sprite_pipeline/pipeline.py status

# 5. 抽样合图回归对比 & 导出最终 2x 覆盖层
python3 sprite_pipeline/pipeline.py compare --override-dir sprite_pipeline/output/overrides --object-ids 1008 235 1137
python3 sprite_pipeline/pipeline.py export-overlay
```
