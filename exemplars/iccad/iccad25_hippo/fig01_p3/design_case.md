# 双支路汇合的分层建模流程图 · HIPPO

**论文**　*HIPPO: A Hierarchy-Preserving and Noise-Tolerant Pre-HLS Power Modeling Framework for FPGA*，ICCAD 2025。  
**图注**　“Fig. 1: The overall design flow of HIPPO.”  
**复刻验证**　1071 × 822 px，ink_iou = 0.9856，mae = 4.04。

## 适用原文场景 · When to use

当方法段落需要同时回答“推理时从哪里获得特征”和“训练时从哪里获得真值”时，可将两条路径上下排列。HIPPO 的上支路从源程序构造特征图，供训练和推理共用。下支路通过工具链和板上测量提取功耗标签，仅供训练。两路在右侧汇合，读者可以按行找到每种粒度对应的模型。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 定位 |
|---|---|---|
| 操作与应用的 C/C++ 程序、测试平台、pragma 配置 | 左列四个灰框列出输入，两支粗蓝箭头引向不同流程 | `PANELS["input"]`、`BRANCHES` |
| 构造 HP-CDFG、保留功耗层级、自适应粗化数据流 | 上排左组按执行顺序纵向连接；向右逐行对应图结构、功耗特征和粗化后的循环结构 | `PANELS["design-flow"]`、`PANELS["feature-graph"]`、`LINKS` |
| 从 HLS 到板上功耗测量，取得训练真值 | 下排工具链依序列出四个步骤，组间箭头指向按粒度组织的标签 | `PANELS["eda"]`、`PANELS["labels"]` |
| 特征图与实测标签配对，用于训练分层模型 | 粗蓝箭头将特征图接入模型组；标签逐行连接操作级解析模型、内层与外层循环 GNN，模型间的细竖箭头表示层级依赖 | `PANELS["models"]`、`LINKS`、`BRANCHES` |

## 可迁移改造点 · Adaptation guide

- 在 `PANELS` 中替换输入、步骤、产物和模型名称。增减层级时同步调整行边界和文字基线，让标签与模型继续按行对齐。
- 在 `LINKS` 中修改步骤依赖和标签配对，在 `BRANCHES` 中修改分流与汇合。若新方法在推理时也使用测量数据，应按实际数据来源重画下支路。
- `PALETTE` 控制角色配色，`LAYOUT` 控制画布、边框和箭头尺寸。`FONTS` 与 `PRINT_WIDTH` 控制字形大小和排字间距；新增分组时在 `FRAME_PHASES` 设置四边的虚线起点。
