# 跨区域 RDMA 多路径传输与故障 · Multipath RDMA with failures

**论文 / Source**　*Scalable Packet Tracking on FPGAs for Erasure-Coded RDMA over Lossy WANs*，FPL 2026，图 1，第 2 页。

**图注 / Caption**　“Fig. 1: Cross-region datacenter communication involves multiple network paths with possible packet loss and link failure.”

**复刻验证 / Fidelity**　936 × 314 px，最终 ink_iou = 0.9087，mae = 2.03。

## 适用原文场景 / When to Use

当段落需要解释“同一条 RDMA 流为何会在接收端出现乱序”时，可把两个数据中心固定在两侧，将带序号的分组分配到中间几条路径上。本文第 2 页用这个场景说明动态负载均衡带来的接收端跟踪需求。图中给出传输过程的一个瞬间，包的位置只表达相对进度。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉表达 | 对应实现 |
|---|---|---|
| Cross-region datacenter communication | 左右各一座黑色服务器机架，区域名标明通信端点 | `server()`、`LAYOUT["labels"]` |
| One RDMA flow, multiple WAN paths | 蓝色接入线连接圆柱形端口，三条不同颜色的路径从左端分流、在右端汇合 | `terminal()`、`ROUTES`、`PALETTE` |
| Dynamic load balancing and out-of-order delivery | 同一序号体系的蓝色包块散布在不同路径上，包块顺着所在路径旋转 | `packet()`、`LAYOUT["packets"]` |
| Link failure | 上方红叉落在橙色链路上，标出故障位置 | `LAYOUT["failures"][0]` |
| Packet loss | 中央红叉直接覆盖一个包块，把丢失事件定位到单个分组 | `LAYOUT["failures"][1]` |

## 可迁移改造点 / Adaptation Guide

- 改写通信端点时，调整 `LAYOUT["servers"]` 和 `LAYOUT["labels"]`。换标签后可在 `LABEL_POSITIONS` 中设置新字距，也可移除文字元素的逐字 x 坐标以使用字体默认间距。
- 调整路径数量或几何时，编辑 `ROUTES` 的 SVG 路径数据，并在 `PALETTE` 中设置同名颜色。各路径首尾应与端口对齐。
- 在 `LAYOUT["packets"]` 中指定每个包的中心、旋转角和序号。将旋转角对齐到路径切线，再用 `LAYOUT["failures"]` 把红叉放到发生故障的链路或丢失的包上。
