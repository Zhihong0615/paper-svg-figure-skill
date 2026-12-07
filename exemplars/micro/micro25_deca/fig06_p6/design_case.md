# 核旁加速器与共享缓存拓扑 · Near-core accelerator placement

**来源**　*DECA: A Near-Core LLM Decompression Accelerator Grounded on a 3D Roofline Model*，MICRO 2025，Figure 6。

**图注（中文译文）**　DECA 位于处理器核旁。DECA PE 从内存读取压缩 tile，解压后将结果写入 TOut 寄存器。CPU 核读取 TOut，用 AMX 指令执行 GeMM。PE 通过 L2 发出常规加载请求和内置预取器生成的预取请求，不向内存发出存储请求。与已有工作 [19, 24, 66] 类似，DECA 与核共享 L2 TLB，使用该核的虚拟地址空间。CPU 对 L1 的写入按共享 L2 的双核簇机制 [2] 传播。写入会改变包含式 L2 中对应缓存行的状态；当 DECA 随后读取该行时，最新副本从 CPU 的 L1 移至 L2，再送达 DECA。

**复现指标**　882 × 439 px，ink_iou = 0.9286，mae = 1.62。

## 适用原文场景 · When to use

当段落同时回答「加速器放在哪里」「输入数据从哪一级缓存到达」「CPU 如何发命令、取结果」时，可采用此构图。DECA 的两个接口承担不同职责，把它们分别接到 L2 和 CPU，读者就能沿图辨认压缩输入与解压输出各自的路径。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | draw.py 中的位置 |
|---|---|---|
| 每个核配备一个 DECA | 左侧独立加速器框与中央 CPU Core 配对 | `accelerator`、`core` |
| PE 解压，控制寄存器接收配置，TOut 保存结果 | 加速器框上层为 PE，下层分为 Ctr Regs 与 TOut Regs | `deca-accelerator` 组与 `divider` |
| PE 从 L2 取得压缩数据 | 从 L2 左侧引出折线，箭头指向 PE，线上方标注 “DECA reads memory” | `read_elbow`、`read_y`、`route(..., end=True)` |
| 核写控制命令、读解压结果 | 一条双端带箭头的折线连接寄存器组与 CPU；合并表示两种寄存器操作 | `connections` 组中的双端 `route` |
| 核与 PE 共用 L2 访问层级 | CPU、L1、L2 垂直对齐，PE 接到 L2；右侧椭圆路由器接 LLC slice，上行线通往其他 NoC tile 和内存 | `l1`、`l2`、`noc-router`、`llc-slice` |

## 可迁移改造点 · Adaptation guide

- **调整放置层级**　在 `LAYOUT` 中修改模块边界；若新设计通过 L1 读取输入，将 `wires` 中读路径的起点移到 L1 边缘，并移动对应的 `interface-labels` 注释。
- **替换寄存器协议**　在 `acc` 组中修改分隔线和寄存器名称。若命令和结果走独立端口，可将双端折线拆为两条 `route`，分别标出生产者和接收方。
- **适配版面**　用 `LAYOUT["canvas"]`、`stroke`、`arrow_length` 调整画布与连线，用 `FONTS`、`label` 和 `lines` 调整字号、基线和换行；配色集中在 `PALETTE`。
