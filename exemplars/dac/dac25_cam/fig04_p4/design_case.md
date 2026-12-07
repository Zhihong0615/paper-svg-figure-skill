# 分组 CAM 的查询与更新通路 / Grouped CAM search and update paths

**原型与来源**　双通路硬件微架构图。*Configurable DSP-Based CAM Architecture for Data-Intensive Applications on FPGAs*，DAC 2025，图 4。

**原图注**　“Fig. 4: Architecture of DSP-based CAM unit.”

**复现结果**　1050 × 547 px，ink_iou = 0.9917，mae = 2.60。

## 适用原文场景 / When to Use

当论文需要解释同一组物理存储块如何支持多键查询和数据更新时，可采用这种并列通路图。第 3 页的架构描述确定模块边界，第 4 页的双块分组示例决定箭头的去向。读者可以沿一个查询键查看它在哪组广播，也可以沿一个更新包查看哪些组接收副本。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 图中如何表达 | 对应代码 |
|---|---|---|
| CAM 单元通过输入、输出接口与用户内核通信 | 左右两端标出 User kernel，实线外框限定 CAM unit；入口处将控制信号和数据位分别引入 DeMUX | `interfaces()`、`compute()` |
| Routing Compute 根据块与组的对应关系计算路由 | 两行表格将 BlockID 1、2 对齐至 GroupID 1，路由表下方的虚线连接两个 Mapping 模块 | `routing_grid()`、`mapping-control` 分组 |
| 最多 M 个查询键各选一组，再广播到组内两个块 | 橙色查询交叉开关旁重复标出键 1 和键 2；同号输出分别进入同组的两个 DSP-CAM 块 | `post_router()`、`ROUTES["search"]` |
| 更新包复制到全部组，每组先写第一个块，满后切换到第二个块 | 蓝色路径经过 Mapping 和 Block Address Controller；重复的包格与跨组箭头表现复制，控制器承担组内写入顺序 | `update_pair()`、`compute()`、`ROUTES["update"]` |
| 每组两个块，共 M = N/2 组 | 虚线框分别圈住块 1–2、3–4；竖省略号接到 Group N/2 与末块 N | `GROUPS`、`banks()` |

## 可迁移改造点 / Adaptation Guide

- 改分组规模时，先在 `GROUPS` 修改组名和成员块，再同步调整 `routing_grid()` 的块组映射、`post_router()` 的包编号以及 `ROUTES` 的目的端口。保留一个完整组即可看清组内广播。
- 改路由时，`ROUTES` 每项依次给出起点高度、转折列、终点高度和箭头尖端横坐标。用查询键与更新包各走一遍，检查广播范围和复制范围。
- 改版式时，在 `LAYOUT` 调整画布、模块边界、交叉开关位置和包格尺寸，再移动模块内标签。`PALETTE` 统一管理通路及浅色填充，`FONTS` 控制标题、模块名和小字号表项。
