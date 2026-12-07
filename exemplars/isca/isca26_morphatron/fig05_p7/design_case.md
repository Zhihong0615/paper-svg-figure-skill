# 分组指令格式表 · Grouped instruction-format table

**论文 / Source**　*Accelerator Polymorphism: Transcending Domain-Specific Architectures with Robotics*, ISCA 2026, p. 7.  
**图注 / Caption**　“Fig. 5: ISA for Polymorphic Acceleration.”  
**复现 / Fidelity**　1024 × 451 px · ink_iou **0.9532** · mae **4.26**.

## 适用原文场景 · When to Use

当原文介绍多种执行模式共用一种指令字，并需要说明同一位段在不同指令中的含义时，可使用这种表。读者横向读一行即可查看一种指令的格式，纵向比较同一位置即可辨认公共字段与专用操作数。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文概念 | 图中编码 | 读者可作的比较 |
| --- | --- | --- |
| 32 位指令共用 Opcode | 浅绿表头列出从 31–27 到 15–0 的位段，每行 Opcode 在同一列 | 定位所有格式共有的高位字段 |
| 静态与动态 morpha 配置 | 深绿组名单元格跨两行，两行共用 Type 与核心坐标 | 静态配置给出五个输入端口的配置，动态配置给出输出端口和地址范围 |
| 队列是一等操作数，图与树可访问远端队列 | Queue Opts 显示 Function 和 Queue ID；Remote Store / Read 显示 POP / PUSH 及远端队列地址 | 识别本地队列操作与跨核传输的操作数 |
| 跨 morpha 统一计算 | Namespace Config 与 Compute Opts 两行对齐 DST、SRC_1、SRC_2 | 沿每列把数据结构的命名空间与实例 ID 配对 |
| DMA、集合通信和同步 | DMA Config 展开循环与步长字段，Collective Config 和同步行以宽格 X 结束 | 分辨不同控制操作使用的字段 |

## 可迁移改造点 · Adaptation Guide

- **换指令集**　在 `ROWS` 中替换位段表头与指令行。每个单元格包含矩形位置、尺寸，以及标签的左侧偏移、基线和字号。
- **改分组或位域**　在 `GROUP_CELLS` 中设置跨行高度和换行文字。改动边界时同步调整 `HORIZONTAL_RULES` 与 `VERTICAL_RULES`，使横线在跨行组名之前结束。
- **换版式**　用 `LAYOUT` 改画布，`PALETTE` 改层次配色，`FONTS` 与 `TYPE_SCALE` 改字体和比例。运行 `python3 draw.py` 重新生成 SVG。
