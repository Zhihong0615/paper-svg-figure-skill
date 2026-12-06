# 首次结果耗时的阶段分解 / Time-to-first-result breakdown

**论文来源**　*Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ*，FPL 2026，Fig. 4，p. 7。

**原图注**　“Fig. 4. Full Vivado DFX build (with phase breakdown) vs. a single-frame Verilator simulation (40 s compile + one 29 s frame at 320×480).”

**复刻指标**　1083 × 505 px，ink_iou = 0.8935，mae = 2.57（RGB 0–255）。

## 适用原文场景 / When to use

当实验段落同时回答“多久得到第一个结果”和“时间主要花在哪个阶段”时，可使用共用零点的水平堆叠条。本文中，KV260 的完整构建比 Z1 多用 11.3 分钟，仅 implementation 阶段就多用 8.1 分钟。各阶段耗时必须可以相加，且各行采用同一计时单位。

## 原文语义 → 视觉元素映射表 / Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| Z1 和 KV260 的完整 Vivado DFX 构建 | 两行共用分钟横轴。蓝、橙、绿、灰依次表示综合、实现、位流导出和其他开销，段内标注分钟数 | `ROWS`、`PALETTE`、`chart()` |
| 完整构建耗时 19.6 和 30.9 分钟 | 加粗总量紧贴各条右端，读者可直接比较完成时间 | `chart()` 中的 `total` |
| 编译约 40 s，运行首帧约 29 s | Sim 行以红、青两段表示一次性编译和平均单帧开销，末端合计约 1.2 分钟，图例解释短色段 | `ROWS`、`LEGEND` |
| 比较首帧和后续帧时采用不同分母 | 整条 Sim 对应首帧约 69 s（17×、27×）；仅青段对应后续每帧约 29 s（40.6×、63.9×）。顶部残留正文给出后一组比值 | `chart()`、`context()` |

## 可迁移改造点 / Adaptation guide

- 在 `ROWS` 中替换平台名和各阶段的秒数。`chart()` 按秒数决定长度，最后将标签四舍五入至 0.1 分钟。复刻中的秒数依据原条段宽度还原；迁移时宜使用实验记录。
- 在 `PALETTE` 和 `LEGEND` 中同步更新阶段键、颜色和图例名称。遇到放不下文字的短段，可像 Sim 一样用图例解释，并保留条末总量。
- 调整 `LAYOUT` 的每分钟像素数、行距、条高和图例位置，并在 `chart()` 中设置适合新量程的刻度。独立发表新图时可移除 `context(svg)` 并收紧上边距，该段用于复现参考截图的页面裁切。
