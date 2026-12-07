# 共享 Profiles 驱动的三级调度架构 / Profile-guided scheduling architecture

**论文**　*TAPAS: Thermal- and Power-Aware Scheduling for LLM Inference in Cloud Platforms*，ASPLOS 2025，第 9 页。  
**图注**　“Figure 18. TAPAS architecture overview.”  
**复刻结果**　1041 × 686 px，ink_iou **0.9872**，mae **4.13**。

## 适用原文场景 / When to Use

当架构段落同时介绍集群、服务端点和单个实例上的决策时，可用此图交代每个决策由谁执行、作用于哪里、共享哪些输入。TAPAS 有两个入口。运营者创建 VM 时触发放置决策，用户提交推理请求时触发路由决策。两条路径指向同一组物理资源，读者可以看到同一服务的实例分布在不同机架行。

## 原文语义 → 视觉元素映射表 / Text-to-Visual Mapping

| 原文概念 | 视觉编码 | draw.py 中的实现 |
|---|---|---|
| 维护多个 Profiles，供决策使用 | 顶部金色带按指标和采集位置分格。向上的箭头表示离线 profiling，向下的浅色点线指向使用方 | `PROFILE_TILES`、`profiles()`、`flows()` |
| 扩展每个集群的 VM Allocator | 运营者经黑色箭头提交创建请求，黄色分配器通过黑色虚线指向行内放置位置 | `cluster-vm-allocator`、`vm-placement` 组 |
| 扩展每个端点的 Load Balancer | 错位叠层表示多个端点，最前面的 Endpoint A 展开显示蓝色负载均衡器 | `controllers()` 中的 `saas-frontends` 组 |
| 在实例之间路由 LLM 推理请求 | 红线从用户进入负载均衡器，底部分支指向两行中的 SaaS-A。相同的红框标识该请求的候选实例 | `request-routing` 组、`PALETTE["route"]` |
| 为每个 SaaS VM 引入 Instance Configurator | 深绿模块嵌在浅绿 VM 内。两个 SaaS-A 实例显示全称，其他 SaaS VM 用 IC 缩写 | `cluster()` 中的 `vm()` 和两个实例分组 |
| VM 放置与物理布局有关 | Aisle 包含 Row，Row 内并置 SaaS、IaaS 和 Idle 槽位 | `LAYOUT["rows"]`、`cluster()` |

## 可迁移改造点 / Adaptation Guide

1. **换输入指标**　编辑 `PROFILE_TILES` 的框尺寸、指标名和下标。采集范围可以通过下标表达，例如 GPU、Server 或 Row。
2. **换部署层级**　先改 `LAYOUT` 中的画布和行框，再在 `cluster()` 调整实例、槽位和嵌套组件。用 `controllers()` 定义集群或端点共享的控制器。
3. **换决策路径**　在 `flows()` 修改 `arrow()` 的折点与终点。若路由候选变化，同时更新实例外框，使分支箭头和高亮对象对应。
4. **换版式风格**　通过 `PALETTE` 和 `FONTS` 调整颜色与字体。更换字体后检查长标签，`label()` 的字距按本图原始排版校准。
