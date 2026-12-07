# Paper Context — Figure 1
- **Paper**: Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_oaken.pdf`

## Caption
> Figure 1: Existing solutions for LLM inference serving sys- tems plotted on the bandwidth-capacity trade-off space. The “effective bandwidth” and “effective capacity” represent the scale of data that can be transmitted to/from and stored on memory, respectively. We also delineate their corresponding throughput (i.e., tokens/sec) using the colors presented on a 1D heatmap on the right side.

## Citing Paragraphs in Paper
- **[p.2]** Consequently, LLM serving systems require both high bandwidth and high capacity to enable fast inferencing. This resource demand aligns with the immense user demand for LLM services, making it challenging for service providers to build cost-effective LLM serving systems. Existing solutions often choose to trade-off one resource for the other, as visualized in Figure 1. Below, we classify the existing solutions into the following three categories: (1) Prioritizing bandwidth over capacity: Currently, using HBM-
- **[p.2]** Alone, none of the solutions is sufficient for building fast and effi- cient LLM serving systems, which motivates us to develop an accel- eration solution, namely Oaken. By jointly leveraging algorithmic and hardware techniques, Oaken achieves otherwise unattainable levels of effective bandwidth and capacity, resulting in substantially higher throughput than alternatives, as shown in Figure 1. Oaken comprises (1) Algorithmic technique: an online-offline hybrid KV cache quantization technique, and (2) Hardware technique: the hardware incarnations of the proposed algorithms, including quantization/dequantization engines and memory management units that can be integrated with any existing LLM accelerators. Oaken makes the following contributions:
