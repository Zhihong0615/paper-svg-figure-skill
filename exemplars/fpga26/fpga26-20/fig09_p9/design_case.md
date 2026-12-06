# 板卡与芯片布局放大图 / Board-to-floorplan detail

**论文来源 · Source**　*TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs*，FPGA ’26。

**原图题注 · Caption**　“Figure 9: TeLLMe Hardware Accelerator Floorplan on KV260”

**复现指标 · Fidelity**　1046 × 616 px，ink IoU **0.9723**，RGB MAE **26.70**（通道范围 0–255）。板卡外观和器件布局纹理由参数化图元重建。右下象限的 MAE 最高（43.09），主要差异来自密集资源条带的具体位置和颜色。

## 适用原文场景 / When to use

当论文从“加速器部署在哪块板卡上”转向“预填充、解码等计算单元在 FPGA 上如何分布”时使用。读者可以从实物定位到放大的芯片布局，再按颜色找到各单元。所给原文材料仅含题注。裁图上方的 9 ms 是相邻正文中的延迟说明。

## 原文语义 → 视觉元素 / Text-to-visual mapping

| 题注或图中文字 | 视觉编码 | Python / SVG |
|---|---|---|
| KV260 | 左侧板卡、风扇、电路板接口和型号标签确立硬件载体 | `board()`、`kria-kv260` |
| Hardware Accelerator Floorplan | 两条灰色虚线把板卡指向右侧黑底布局，四组旋转标识提供位置参照 | `magnification-guides`、`clock-regions` |
| TLMM-FUSE & WBMU | 黄色条带跨越多个区域，与第一枚图例色块对应 | `PALETTE["tlmm"]` |
| RPA Unit (Prefill) | 青色条带主要集中在布局左半部 | `PALETTE["rpa"]` |
| DA Unit (Decoding) | 品红色标出左上大片区域及右下局部区域 | `PALETTE["da"]` |
| RMSNorm-MAX | 纯蓝色条带集中于布局右下部 | `PALETTE["norm"]` |

## 可迁移改造点 / Adaptation guide

- **更换硬件平台**时修改 `board()` 中的接口位置、散热器和安装孔，同时更新 `apparatus()` 的板卡标签与虚线端点。
- **更换计算模块**时同步修改 `MODULES`、`PALETTE` 和 `BANDS`。三者依次控制图例、颜色和条带的空间分区。
- **迁移到另一芯片**时，用实现工具导出的站点坐标替换 `placement()` 的示意分布，并更新 `ROUTES` 与 `floorplan()` 中的时钟区域划分。重建纹理不提供站点级利用率数据。
- **重新裁图**时修改 `LAYOUT` 的画布和面板边界；独立刊用图件时可省略 `paragraph()`。
