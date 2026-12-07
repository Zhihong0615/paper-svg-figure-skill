# 同索引逐元素并行模式 · Map and Zip

**论文出处**　*I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention*，ASPLOS 2026，第 4 页。  
**原图图注**　“Figure 3. Two example parallel patterns: Map and Zip.”  
**复现指标**　889 × 411 px，ink_iou = 0.9507，mae = 3.06（RGB 通道范围 0–255）。

## 适用原文场景 · When to Use

当段落从“行归一化带来数据依赖”转入“哪些逐元素步骤仍可并行”时，可用此图说明分解的依据。沿一条箭头链可以读出单个结果依赖哪些输入，横向比较三条链则可以看出同一函数如何在不同索引上独立执行。原文用这两种模式引出 softmax 内部可流水化的计算单元。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中可读出的关系 | Python 绘制位置 |
|---|---|---|
| Map 对一个集合逐元素求值 | 每条竖直链表达 yᵢ = f(xᵢ)，下标从输入保留到输出 | `collection()`、`operation()`、`map_lanes` |
| Zip 对多个集合按位置配对 | 两个输入框中，同下标的 xᵢ、yᵢ 各有一条箭头汇入同一椭圆，生成 zᵢ | `zip_input_ports`、`arrow()`、`zip_output_ports` |
| 不同索引可独立计算 | 同一高度重复三个函数节点，每个节点只接收本索引的数据 | `map_nodes`、`zip_nodes` |
| 比较两种并行模式 | 虚线分隔两栏，两边共享“输入、函数、输出”的纵向次序，便于比较函数的输入个数 | `diagram()`、`divider_x`、`CAPTIONS` |

## 可迁移改造点 · Adaptation Guide

- **更换运算**。在 `diagram()` 中指定输入和输出变量，在 `operation()` 中替换函数表达式，并同步修改 `CAPTIONS`。较长的表达式可通过 `map_rx` 或 `zip_rx` 加宽椭圆。
- **调整实例数与位置**。在 `LAYOUT` 中一起调整单元偏移、函数节点中心和箭头端点，并相应更新 `diagram()` 中的逐索引端点微调。Zip 的两组输入端点按相同索引连接到同一个节点。
- **适配版面**。通过 `frame_width`、`cell_width` 和 `divider_x` 分配两栏空间。`PALETTE` 控制边框及填色，`FONTS` 控制标签和下标。
