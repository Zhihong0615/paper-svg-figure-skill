# 数据流组件符号表 / Dataflow component key

**论文**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*，FPGA 2026，图 3。

**Caption**　“Figure 3: Dataflow Components. They steer data in accordance with control-flow decisions. INIT is a transparent buffer initialized with a particular token.”

**复现结果**　675 × 381 px，ink_iou = 0.9896，mae = 1.44。

## 适用原文场景 / When to Use

当段落从“将程序操作映射为数据流组件”转向“用握手通道传递 token”时，可用这类符号表介绍后文电路图的读法。每个符号独立展示端口，读者可以直接数出输入和输出，再通过条件标记或初始 token 判断组件的行为。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 中的位置 |
|---|---|---|
| 控制流决定 token 从哪个输入进入，或向哪个输出传递 | 蓝色 MUX 与 BRANCH 用相反方向的梯形表现二选一与一分二。cond 从左侧进入，F、T 标在备选数据端口旁 | COMPONENTS 中的 mux、branch；component() |
| 数据依赖经握手通道连接 | 短箭头标明端口方向。FORK 的一入三出与 JOIN 的三入一出并排展示 | inputs、outputs 端口偏移；arrow() |
| token 的源端与汇端 | SOURCE、SINK 共用灰色，分别只有输出箭头或输入箭头 | source、sink；PALETTE 中的 endpoint |
| INIT 是预置特定 token 的透明缓冲器 | 底行先给出普通 BUFFER，再用等号连接 INIT 与内含圆形 X 的 BUFFER。X 表示其初始 token | init、initialized-buffer；initial-token 与 equivalence 分组 |

## 可迁移改造点 / Adaptation Guide

- **替换算子**　编辑 COMPONENTS 的标签、轮廓及端口偏移元组。空元组表示该侧无端口，(0,) 表示居中单端口。
- **调整版式**　用 LAYOUT 的 rows、columns 设置组件中心，用 width、height 与 port_pitch 调整框体和端口间距。增减行列时同步调整 canvas。
- **复用符号**　PALETTE 管理类别色，FONTS 管理字体。在 component() 的 initial-token 分组修改 X 可表示新的初始值；等价关系由 main() 的 equivalence 分组绘制。
