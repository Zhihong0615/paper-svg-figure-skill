# 有界地址窗口与后继放行 / Windowed dependency enforcement

**来源**　FPGA 2026，*Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS*，Figure 5。

**原图注 / Caption**

> Figure 5: Circuit to Enforce a Potential Dependency. Example shown for two memory operations in the same basic block with 𝑁 = 3. For each edge of the memory dependency graph, this circuit is inserted between the predecessor memory operation Pred Mem and the successor Succ Mem. The three subcomponents inside the Skip block are shown in Fig. 7.

**复刻指标**　943 × 933 px。Ink IoU = 0.9695，MAE = 2.11（RGB 通道范围 0–255）。

## 适用原文场景 / When to use

当段落要解释“后继访存何时可以执行”，且安全性取决于有限个在先访问时，可用此图把判定过程展开到信号级。原例中，前驱与后继位于同一基本块，执行次数一一对应。读者可以选定一个窗口位置，沿其地址比较结果与完成令牌两条路径，追踪该位置如何参与最终放行。

## 原文语义 → 视觉元素 / Text-to-visual mapping

| 原文概念 | 图中编码 | Python / SVG 定位 |
|---|---|---|
| 最近三个前驱地址 | 左侧 Delay Generator 用当前输入和两级 INIT 的输出提供三个比较输入。蓝点表示隐式 Fork 的分支处 | `address_taps`、`init-1`、`init-2`、`forks` |
| 追踪前驱完成事件 | PRED MEM 的 done 通道进入右侧 Delay Generator。带 0 的虚线表示无载荷控制令牌 | `completion-channels`、`control_taps` |
| 后继地址逐项比对 | 同一后继地址分送至三个黄色 != 单元，与三个窗口位置分别比较。32 标注地址位宽，1 标注“不相等”结果的位宽 | `successor_taps`、`comparison_x`、`width_mark()` |
| 按位置解除依赖 | Skip 灰框内，每个叉形方块接收一条水平比较结果和一条垂直完成通道。错层布线使配对关系可逐条追踪 | `result_y`、`skip_top`、`skip-1` 至 `skip-3` |
| 安全时才向后继交付地址 | 宽 JOIN 汇合三个控制输出，底部 JOIN 再同步该许可与 succ addr，向 SUCC MEM 交付地址 | `completion-join`、`successor-join`、`successor` |

## 可迁移改造点 / Adaptation guide

- **修改窗口深度**时，在 `LAYOUT` 中同步修改抽头、比较器、结果线与 Skip 的坐标序列。随之调整 `init_x`、`draw()` 中级间连线及分支点、灰框范围和末端 JOIN 跨度。
- **替换比较条件或地址格式**时，修改 `component()` 的比较符号参数与 `width_mark()` 的位宽标注，按新协议选择 `wire()` 的实线或虚线。
- **扩展至多条依赖边**时，同一前驱可共享两个 Delay Generator。为每条边放置对应的比较与 Skip 电路，并让后继地址等待所有入边的许可。
- **统一论文视觉风格**时，在 `PALETTE` 与 `FONTS` 中修改色彩和字体，在 `LAYOUT` 中修改线宽与虚线节距。
