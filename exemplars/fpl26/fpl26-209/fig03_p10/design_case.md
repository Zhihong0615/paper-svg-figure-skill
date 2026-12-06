# 同一 FPGA 模板的两种映射模式 · Streaming vs. temporal reuse

**论文来源 (Source)** — *ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design*, fpl26，Figure 3，p. 10。

**原图注 (Caption)** — “Fig. 3. Overview of the hardware architecture. (Left: Streaming dataflow design, Right: Temporal resource- reuse design)”

**复刻指标 (Final metrics)** — 1663 × 556 px，ink IoU **0.9869**，MAE **3.33**。

## 适用原文场景 (When to Use)

当论文比较同一模型在两种硬件资源预算下的部署方式，且差异主要在层间数据传递和计算引擎复用时，可使用这种并排架构图。两侧对齐 DDR 控制器、输入缓存和结果缓存，读者可以沿箭头追踪某一层的输出，判断它直接进入下一级，还是需要写回片外存储。

## 原文语义 → 视觉元素映射表 (Text-to-Visual Mapping)

| 论文语义 | 图中的编码 | Python 入口 |
|---|---|---|
| 两种模式沿用同一套映射流程 | 两侧重复相同的存储接口和缓存布局，用蓝色圆角框标出可替换的计算核心 | `infrastructure()`、`LAYOUT` |
| 大型 FPGA 可将多层展开为流水线 | 左侧横向排列蓝色虚线引擎，省略号表示还有级段；图例列出可选引擎类型 | `streaming()`、`engine()` |
| 层间中间结果由 FIFO 直接转发 | 引擎之间的条纹箭头全都位于核心内部 | `fifo()` |
| 资源受限时按时间复用引擎 | 右侧固定的 CCE、MCE、GCE 通过分支箭头接收操作数；同一组引擎可先后执行不同层 | `temporal()` |
| 两种模式写回的数据不同 | 相同的底部回路从 Result Buffer 返回 DDR。左侧在推理结束时写回结果，右侧还写回层间中间结果 | `return_bus()` |

## 可迁移改造点 (Adaptation Guide)

在 `LAYOUT` 中调整面板、核心及缓存尺寸。在 `streaming()` 中增减级段时同步移动 FIFO 和省略号。在 `temporal()` 中根据新论文的引擎类型和操作数依赖修改标签、分支与输出位置。全图配色与字体分别由 `PALETTE` 和 `FONTS` 控制，`TEXT_FIT` 用于微调原图标签的字宽和基线。
