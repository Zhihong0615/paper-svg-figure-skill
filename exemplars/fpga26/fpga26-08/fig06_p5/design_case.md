# 有限历史窗口的行为与实现 / Delay generator behavior and implementation

**出处 / Source**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*, FPGA ’26, Figure 6.

**图注 / Caption**　“Delay Generator. This circuit stores the last N tokens received and, upon each new input token, outputs the updated set of N most recent tokens.”

**复现指标 / Fidelity**　1015 × 433 px · ink_iou = 0.9799 · mae = 2.26（RGB 通道取值 0–255）。

## 适用原文场景 / When to Use

当段落同时描述“新输入到达时，哪些旧值仍然可见”和“电路如何把这些值送到各输出端”时，可将更新过程与实现并排呈现。左图让读者用三个数值核对窗口内容，右图让读者沿连线找到提供这些值的抽头。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 语义 | 视觉编码与读法 | 绘图位置 |
|---|---|---|
| 每次接收一个新 token | 输入流用带编号的青色圆片表示，折箭头将其送入发生器。 | `INPUT`、`behavior()` |
| 保存最近 N 个 token | 左图以 N = 3 为例。输出端从左到右表示当前值、前一次值、前两次值。 | `HISTORIES` 的三列、`token_column()` |
| 每次接收后更新整个窗口 | 横读一行得到同一次更新的所有输出。自下而上读，窗口从 (0, X, X) 更新到 (3, 2, 1)。灰色 X 表示尚无对应的历史输入。 | `HISTORIES`、`PALETTE["empty"]` |
| 实现多个延迟输出 | 红色 FORK 和青色 INIT 组成重复级。横箭头连接相邻单元，向下的抽头标出输出端，省略号压缩中间级。 | `LAYOUT["stage_pairs"]`、`implementation()`、`arrow()` |

## 可迁移改造点 / Adaptation Guide

- **改示例序列或窗口深度**　编辑 `INPUT` 和 `HISTORIES`。每个输出端占一列，各列同一行须对应同一次输入事件。
- **改版面或级数**　用 `row_pitch`、`column_pitch` 调整令牌间距，用 `stage_pairs` 设置可见的 FORK/INIT 位置。若移动省略区或最后一级，同步调整 `implementation()` 中的省略号及两侧连线端点，并扩展外框。
- **改视觉规范**　用 `PALETTE` 替换令牌、空槽及电路块的颜色，用 `FONTS` 和 `caption()` 调整标签与分图标题。
