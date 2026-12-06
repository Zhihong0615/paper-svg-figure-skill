# 代理指标验证：双对数散点图与分组误差直方图

**Archetype** · Two-backend surrogate validation with a stacked relative-error histogram

**论文来源** · *HGQ: High Granularity Quantization for Real-time Neural Networks on FPGAs*, FPGA ’26, Figure 3, p. 8.

**Figure caption** · “The relationship between EBOPs and the post place- and-route resource consumption with (top left) and without (top right) DA optimization, and the distribution of error between the estimated and actual LUT consumption after place-and-route with DA (lower). For the error distribution, LUTpred is given by exp(0.985 · log(EBOPs)).”

**复现指标** · 987 × 967 px，ink IoU **0.9226**，MAE **2.27**（0–255 色阶）。

## 适用原文场景 · When to use

当论文提出一种低成本代理指标，并分别讨论“能否正确排序候选模型”和“能把实际开销估得多准”时，可采用此图式。上排按实现后端拆分，读者沿同色散点检查模型排序。下排选定一个后端，把偏差换算为相对误差，显示误差的方向、频数和来源。

## 原文语义 → 视觉元素映射表 · Text-to-visual mapping

| 原文概念 | 视觉编码 | Python 入口 |
|---|---|---|
| da4ml 下，实际 LUT 开销随 EBOPs 单调增加 | 左上双对数散点，一点代表一个模型检查点。黑色虚线表示近似关系 LUT ≈ EBOPs⁰·⁹⁸⁵ | `SCATTER_DA`, `scatter()` |
| hls4ml 同时消耗 LUT 与 DSP | 右上保留 EBOPs 横轴，纵轴换成 LUT + 55 · DSP，以虚线对照两者相等时的位置 | `SCATTER_HLS`, `scatter()` |
| 大多数模型的相对误差在 ±20% 以内 | 下图横轴为 (LUT_true − LUT_pred) / LUT_true，纵轴为每个区间内的模型数。正值表示低估 | `BIN_COUNTS`, `histogram()` |
| SVHN 的额外缓冲和多路选择逻辑增加实际开销 | 同一绿色贯穿散点与堆叠柱，超过 +20% 的绿色右尾将低估定位到 SVHN | `SERIES["svhn"]`, `PALETTE["svhn"]` |

## 可迁移改造点 · Adaptation guide

1. 用新实验的（代理指标，实测开销）数值替换两个散点字典。原图中的数值由论文标记中心反算，属于近似读数。用 `scatter()` 的原点和每十倍区间的像素跨度设置对数范围，并同步更新纵轴单位和参考线。
2. 按新研究的误差定义计算各组的分箱频数，填入 `BIN_COUNTS`。改动分母或符号时，同步修改 `histogram()` 的分式。通过 `LAYOUT` 的 `bin_origin`、`bin_width` 和 `count_unit` 调整柱形几何，并配套更新刻度。
3. 在 `SERIES` 和 `PALETTE` 中统一组名、顺序与颜色。保留跨面板的颜色对应，只在有观测值的面板绘制该组。
