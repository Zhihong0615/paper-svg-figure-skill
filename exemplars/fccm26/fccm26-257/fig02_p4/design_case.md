# 双路径流式硬件架构图 · Streaming residual block

**论文来源**　*ImageHD: Energy-Efficient On-Device Continual Learning of Visual Representations via Hyperdimensional Computing*，FCCM 2026，第 4 页。

**原图注**　“Fig. 2. Streaming Architecture of Inverted Residual Block”

**复现指标**　1089 × 566 px，ink_iou = 0.9883，mae = 3.03（RGB 通道范围 0–255，含图上方正文）。

## 适用原文场景 · When to use

当段落同时说明计算顺序和数据复用方式时，可用这种图把两种尺度放在一起。读者沿横向箭头追踪输入到输出，再进入模块查看权重和窗口如何供给计算单元。若输入还需与主路径结果相加，沿上边缘单独画出残差支路，让两路数据在加法器处汇合。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

图注提供整体架构主题。下表中的实例数量、端口名称和连接关系取自目标图及其上方可见正文。

| 原文概念 | 视觉编码与读法 | 对应实现 |
|---|---|---|
| Streaming Architecture | 四个棕色粗箭头依次连接输入缓冲、PCU、DCU、PCU 与输出加法器 | `main-stream` 组 |
| PCU is instantiated twice | DCU 两侧重复浅蓝模块，每个实例包含权重缓冲和四个 PPE | 两次调用 `pcu()` |
| Row Buffer / Window Buffer | 三个行缓冲 bank 下方用双向箭头标出 N 列，上方折线将行缓冲连接到窗口缓冲 | `row-buffer` 与 `window-and-elements` 组 |
| Weight Buffer / DPE | 四个灰色权重 bank 与四个深色 DPE 逐行对应，短横箭头表示供给关系 | `dcu()` 中的 bank 和 DPE 循环 |
| Inverted Residual Block | 深蓝细线从输入缓冲绕过三个计算模块，在 Residual Adder 与主数据流汇合 | `build()` 中的折线 `arrow()` |

## 可迁移改造点 · Adaptation guide

- **更换流水级**　在 `build()` 中排列模块，更新 `LAYOUT["pcu_origins"]`、`LAYOUT["dcu"]` 和主路径箭头端点。保留顶部通道可让残差支路避开模块标签。
- **改变并行度**　修改 `ppe_tops`、`dpe_tops`、`row_banks` 和 `weight_banks`。每个坐标条目生成一个实例。调整数量时同步更新容器高度，并检查权重端口与对应 DPE 是否对齐。
- **替换论文样式**　用 `PALETTE` 设置存储、计算与连线颜色，用 `FONTS` 选择字体。独立使用架构图时，可省去 `excerpt()` 调用，并将 SVG 的 viewBox 收至外框。
