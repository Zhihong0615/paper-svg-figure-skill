# 跨进程重配置泳道图 · Reconfiguration timeline

**出处 / Source**　*Cocotb-PYNQ-PR: From Co-Simulation to Deployment — A Unified DFX Framework for PYNQ*，FPL 2026，图 3，第 5 页。

**原图图注 / Caption**

> Fig. 3. Reconfiguration timeline. The old reconfigurable module (RM) keeps cycling until it exits at a barrier boundary; the static region spin-waits while no RM is present; the new RM then resets and resumes once ready.

**复刻指标 / Fidelity**　1058 × 466 px，ink_iou = 0.9820，mae = 1.90。

## 适用原文场景 / When to Use

当段落需要解释「一个参与者等待时，谁还在推进系统」时，可把各参与者排成共享时间轴上的泳道。本例中，嵌入 Verilator 的 cocotb 协程向控制邮箱提交请求，父 Python 进程中的控制线程执行切换。并排阅读主机与静态区两行，就能看到静态区自旋等待期间，协程仍在推进仿真时钟。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 论文概念 | 视觉编码 | 绘图入口 |
|---|---|---|
| 请求、切换、就绪是三个可辨认的事件 | 顶部编号、接口名和两条跨泳道竖虚线对齐各阶段 | `PHASES`、`draw_phases()` |
| 协程提交请求并持续推进时钟 | 蓝色主机泳道依次标出写请求、轮询推进时钟、完成 | `LANES` 的 `host` 行 |
| 无 RM 时静态区等待，就绪后恢复 | 黄色泳道连续占据三列，中段明确标注 spin-wait | `LANES` 的 `static` 行 |
| 旧 RM 在屏障处退出 | 红色泳道在切换列内以较短的退出框收尾，之后留白 | `old` 行的区间宽度 |
| 新 RM 启动、复位 10 周期后就绪 | 绿色泳道从切换列开始，末列用箭头关联 cycling 和 rm_ready | `new` 行、`transition()` |
| 每周期三个同步点维持进程同步 | 时间轴下的共享注释解释 barrier 的含义 | `NOTE`、`draw_axis()` |

## 可迁移改造点 / Adaptation Guide

- 替换 `PHASES` 的事件名和副标题，在 `LANES` 中按参与者填写阶段索引、可选宽度和状态文字。阶段索引决定区间起点，短框可表示阶段内提前退出。
- 用 `LAYOUT` 调整画布、行位置、列宽及分隔线。列宽表达阶段顺序和标签空间；若需表达实测时长，可将各事件时间换算为横坐标。
- 在 `PALETTE` 中为角色配色，在 `FONTS` 中设置字号。调整 `NOTE` 以记录新系统的同步条件。若改变阶段数量，同时更新 `draw_phases()` 内的标题宽度设置。
