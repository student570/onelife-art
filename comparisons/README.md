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
