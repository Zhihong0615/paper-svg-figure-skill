# 条件令牌旁路电路 · Conditional token bypass

**出处**　*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*，FPGA 2026，Figure 7。

**Caption**　“Figure 7: Skip. This circuit anticipates incoming control tokens (without payload) by emitting fresh tokens when the condition is true; in such cases, the corresponding tokens arriving from the top are later discarded.”

**复现验证**　852 × 901 px，ink_iou = 0.9404，mae = 1.80。

## 适用原文场景 · When to Use

当论文声称「地址比较已证明两个访问互不依赖，因此后继可以提前获得完成令牌」时，这种图能同时交代两个正确性问题：提前发出的令牌来自哪里，以及稍后到达的真实完成令牌由谁接收。图中三个错位排列的 Skip 单元对应 N = 3 的示例，每个单元都有独立的输入与输出。

## 原文语义 → 视觉元素映射表 · Text-to-Visual Mapping

| 原文语义 | 图中如何读出 | 对应代码 |
|---|---|---|
| 同一比较结果控制两个选择 | 左侧实线进入粉红色 FORK，再分送给 BRANCH 与 MUX | `stage()` 中的 `control` |
| 比较为真，可提前通知 JOIN | 灰色 SOURCE 沿 T 端虚线送出新令牌，经 MUX 向下输出 | `flow` 与 `primitive()` |
| 提前通知后，真实完成令牌仍会到达 | 从顶部沿虚线进入 BRANCH，在 T 端右折进入 SINK | `flow` 的顶部输入与折线路径 |
| 比较为假，必须等待真实完成 | 从 BRANCH 的 F 端沿竖直虚线直达 MUX 的 F 端 | `flow` 的直线路径与 `ports` |
| 多个在途实例分别判定 | 同一单元沿对角线重复三次，各自的输出朝向底部 JOIN 接口 | `LAYOUT["stages"]` |

## 可迁移改造点 · Adaptation Guide

- **改实例数与位置**　编辑 `LAYOUT["stages"]`。每项依次给出 BRANCH 中心横坐标、顶部纵坐标、输出横坐标和箭头尖端纵坐标。配合调整画布尺寸及 `main()` 中的接口说明位置。
- **改分支行为**　在 `stage()` 中同步调整令牌路径、端口标签和元件。逐条检查 T、F 两种情况下哪个令牌抵达下游，以及迟到的令牌最终去了哪里。
- **改视觉规范**　用 `PALETTE` 和 `FONTS` 更换配色与字号，用 `LAYOUT["stroke"]`、`LAYOUT["dash"]` 调整线条，用 `primitive()` 修改同类元件的外形。
