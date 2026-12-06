# 双模式 GEMV 引擎实现图 · Dual-mode GEMV microarchitecture

Jindong Li 等，*Hummingbird+: Advancing FPGA-based LLM Deployment from Research Prototype to Edge Product*，FPGA 2026，图 5。DOI 10.1145/3748173.3779189。

> Figure 5: Implementation and optimization details of the GEMV Engine.

复刻尺寸为 2130 × 764 px。最终 ink_iou 为 **0.9633**，mae 为 **4.04**（RGB 通道平均绝对误差，通道取值范围 0–255）。

## 适用原文场景 · When to use

当实现段落需要解释同一组 FPGA 资源如何支持两种计算模式时，可用 A、B 建立接口和计算层级，用 C 展开位域，再用 D、E 并列呈现激活值在寄存器中的停留或流动。F 接续说明局部结果如何组成输出突发。所附上下文只收录了图注，下表中的实现细节取自原图标注。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 语义 | 视觉编码 | 绘图入口 |
|---|---|---|
| GEMV 引擎的能力与边界 | A 将精度、并行度、模式放在规格框内，数据自上而下，时钟和模式控制从右侧进入 | `overview()` |
| MAC 链与归约树混合 | B 的三级方框逐级减少；输入箭头数表示扇入，×16、×4、×2 标示重复链组 | `chain_tree()`, `mac_chain()`, `alu_chain()` |
| W4A12 与 KV8A12 的操作数打包 | C 上下对齐 A、D、B、P 端口；矩形分区给出字段位置，文字注明符号扩展与累加位宽 | `packing()` |
| DOT 模式下激活值保持 | D 用 CE1、CE2 和 B1/B2 寄存器画出使能控制，DSP1、DSP2、DSP7 表示级联的首段及末段 | `dot()`, `cascade_stage()` |
| AXPY 模式下激活值流动 | E 将乘法、加法、P/C 寄存器与红色回路对应到右侧两条更新式 | `axpy()` |
| AXPY 结果分级卸载 | F 用 C/P 寄存器链、归约 DSP、CLB 多路器和三级突发长度标注解释输出组织 | `offload()`, `offload_register_pair()` |

## 可迁移改造点 · Adaptation guide

- **换数据格式**，同步修改 `overview()` 的接口位宽和 `packing()` 的字段矩形、位数、结果说明。保持同一端口在两种模式下对齐。
- **换并行度**，调整 `chain_tree()` 中的重复模块位置、扇入箭头与倍数标注，再更新 F 的链数、输出宽度及 burst length。
- **换时序或累加路径**，修改 D 的 CE 接线、E 的反馈折线及更新式。用 `arrow()` 表示有向连接，用 `box()` 和 `outline()` 构造新部件。
- **换版式**，在 `LAYOUT` 与 `canvas()` 中设置画幅、分隔线和底色块，并在相应面板函数内移动元件。`PALETTE` 和 `FONTS` 统一控制配色与字体。
