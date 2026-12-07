# 局部分配器与可编程交换机 / Allocator and switch circuitry

**论文**　*Accelerator Polymorphism: Transcending Domain-Specific Architectures with Robotics*，ISCA 2026，第 6 页。

**图注**　“Fig. 4: Circuitry for (a) buddy tree allocator; (b) switch.”

**复刻范围**　下半部为 Fig. 4，上半部保留目标裁剪中可见的 Fig. 3 阵列、图注和边缘文字。全幅 1111 × 917 px，最终 ink IoU **0.9665**，RGB MAE **4.03 / 255**。

## 适用原文场景 / When to Use

当论文需要解释“一个执行阶段如何选出可用地址”和“多个核如何共享互连”时，可并列两张电路图。读者可沿左图从存储切片读到编码器，再沿右图从输入端口追到输出端口。局部资源分配与跨核通信各有清晰的阅读方向。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中如何读取 | Python 绘制入口 |
|---|---|---|
| 每个 8 KB 子存储体包含 32 个 256 B 切片 | 32 个叶端按对排列，向上逐级汇合到 OR 树根，呈现切片可用状态的层次结构 | `allocator()` 的叶端、门形曲线与层间连线 |
| 32-to-5 优先编码器给出首个可用切片的索引 | Bit Setter 和 Priority Encoder 占据与叶阵列等宽的两条横框；32 个位置共享一个编码结果 | `allocator()`、`circuit_labels()` |
| N、S、W、E、Local 五个端口通过可配置输入缓冲处理争用 | 五列重复的复用器和缓冲单元接入同一条 5 × 5 Crossbar，地址译码和控制逻辑位于左侧 | `port()`、`switch()` |
| 脉动模式用附加导线和复用器解决交叉开关冲突 | 沿粗绿线可追踪各个固定配对，含右侧 L_sys_in 与底部 L_sys_out。细黑线保留其余电路结构 | `ROUTES`、`PALETTE["route"]` |
| 同一物理阵列可切换为 systolic 或 graph morpha | 上方两图复用相同的核内部结构。左侧横纵绿色覆盖层跨越多个核，右侧淡色块划出各核边界 | `silicon()`、`morpha_panels()` |

## 可迁移改造点 / Adaptation Guide

- **更换存储粒度**　先用子存储体容量除以切片大小确定叶数。在 `allocator()` 中同步修改树的各层、`LAYOUT["leaf_pairs"]` 和编码器框宽。索引位数为叶数以 2 为底的对数向上取整。
- **更换端口或路由**　在 `LAYOUT["port_centres"]` 中调整端口中心，在 `port()` 中调整缓冲深度。变更端口数量时同步更新控制总线、交叉开关标注与 `circuit_labels()`。在 `ROUTES` 中按输入到输出的顺序写入转折点。
- **复用阵列与裁剪**　`core_pipeline()` 与 `control_unit()` 定义单核细节，`silicon()` 负责平铺。模式分色由 `PALETTE` 控制。单独展示 Fig. 4 时，可在 `generate()` 中只组合分配器、交换机与电路标签，并调整画布和裁剪范围。

运行 `python3 draw.py` 可重新生成 SVG。文字保持可编辑，电路和路由按功能分组。
