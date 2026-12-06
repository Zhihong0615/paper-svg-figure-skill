# 异构流式流水线与归约树 · Streaming pipeline with a reduction tree

**来源 / Source**　*Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration*，FCCM 2026，图 3，第 4 页。

**原图注 / Caption**

> Fig. 3. PeterPan system design. A PL kernel streams metadata to the AIE graph; the PL computes transformed pixels, while the AIE computes interpolation weights. These are combined for bilinear interpolation across 128 AIE cores. The resulting stream is processed by a PL MI kernel to compute the similarity metric.

**复刻验证 / Verification**　1913 × 531 px，ink_iou **0.9722**，mae **2.99**。保留参考图的顶部裁切。文字采用 Linux 衬线字体，按原图字宽和基线排版。

## 适用原文场景 / When to Use

当段落需要同时回答“每步在哪种硬件上运行”和“并行结果如何汇合”时，可采用这种图式。PeterPan 的例子中，PL 与 AIE 分别生成变换后的像素和插值权重。读者可沿两条支路找到双线性插值的汇合点，再沿归约树追踪插值结果如何进入互信息（MI）计算。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文中的机制 | 视觉编码 | 对应绘图组件 |
|---|---|---|
| PL 准备元数据，AIE 图接收元数据 | 从绿色 Metadata Prepare 到黄色 Coordinate Compute 的单向箭头；填色标出执行硬件 | `TASKS`、`wiring()`、`legend()` |
| AIE 计算权重，PL 变换像素，两路分别调度 | 上下两个虚线框各包住计算与调度任务，粗箭头汇入 Bilinear Interpolation | `frames()`、`TASKS`、`arrow()` |
| 128 个插值核心产生输出，两个归约层可将流数减至 32 | 用首尾编号的 IPE 椭圆代表核心阵列，每四个叶节点经两级 RT 汇成一路 | `reduction()`、`core()` |
| PL 收集浮动图像结果，并接入参考图像流 | Data Gatherer 左接插值输出，下接标有 Reference 的箭头 | `wiring()`、`gatherer` 组 |
| MI 内核依次计算直方图和熵 | 两组并行 PE 用分支线和汇合线连接，省略点压缩重复单元，最右侧给出 MI Eval | `BANKS`、`bank()`、`mi` 组 |

## 可迁移改造点 / Adaptation Guide

- **更换硬件分工**　编辑 `TASKS` 的硬件类别、边界与文字。标签位置相对各自任务框定义。用 `PALETTE` 同步更新任务和图例颜色。
- **改变并行度**　调整 `reduction()` 的叶节点编号、父节点坐标和层间连线。调整 `BANKS` 中的代表行与编号，使省略点两侧仍能读出阵列规模。
- **改变数据流**　在 `wiring()` 中移动分叉点、汇合点和箭头端点，使连线对应新段落描述的依赖关系。
- **适配版面**　通过 `LAYOUT` 设置画布与顶部裁切，再调整 `frames()` 的分区边界。字体族与字距分别由 `FONTS`、`TYPE_METRICS` 和 `KERN` 控制。
