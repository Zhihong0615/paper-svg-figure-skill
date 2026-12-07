# 调度控制与二维环面 PE 阵列 · Accelerator architecture overview

**论文来源**　*I-DGNN: A Graph Dissimilarity-based Framework for Designing Scalable and Efficient DGNN Accelerators*, HPCA 2025, p. 6.

**图注**　“Fig. 6. Overview of the proposed I-DGNN accelerator architecture.”

**复刻结果**　1039 × 509 px，ink_iou = 0.9711，mae = 3.67。画面保留了输入截图对顶排模块的裁切。

## 适用原文场景 · When to use

当架构段落需要同时解释“谁决定资源分配、数据流与映射”和“执行这些决定的 PE 如何互联”时，可将调度链放在左侧，将执行阵列展开在右侧。I-DGNN 的段落明确指出阵列采用环面互联，因此图中画出每行、每列的回绕路径，读者可沿线验证拓扑。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | 对应代码或 SVG 组 |
|---|---|---|
| Request dispatcher | 主机接口箭头接入灰色椭圆，上方分支通向控制模块 | `host-interface`、`request-dispatcher` |
| Instruction buffer、fine-grained pipeline scheduler | 横向指令缓冲区通过珊瑚色折线连接上方调度器 | `instruction-buffer`、`scheduler`、`control-routes` |
| Resource allocation、dataflow、mapping | 三个竖框分别标出 Resource Partition、Dataflow Generator 和 PE Configuration | `control()` 中的 `blocks` |
| Buffer controller、global buffer、DIU | 绿色控制器邻接深蓝 GLB。右侧竖置 DIU 通过粗箭头接入 Crossbar | `buffer-controller`、`memory_system()` |
| PE array interconnected by a torus topology | 4 × 4 个 PE 各配一个 S 开关。黑色折线将每行、每列首尾相连 | `pe_array()`、`ROW_RINGS`、`COLUMN_RINGS` |

## 可迁移改造点 · Adaptation guide

- 更换调度策略时，在 `control()` 的 `blocks` 中更新模块名、尺寸和标签方向，并按新架构调整 `control-routes` 的起点、拐点和箭头端点。
- 改变阵列规模时，同步修改 `LAYOUT` 中的 `rows`、`columns`、`tile_widths`、`switch_x` 和 `switch_y`，再更新阵列外框及行、列回绕路径。若新架构采用 mesh，可将回绕路径替换为边缘终止的相邻连接。
- 使用 `PALETTE` 和 `FONTS` 统一配色与字体。绘制完整顶排时，将顶部模块移入画布并调整 `crop_top`。
