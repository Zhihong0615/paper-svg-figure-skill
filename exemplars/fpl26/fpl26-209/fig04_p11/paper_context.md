# Paper Context — Figure 4
- **Paper**: ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-209.pdf`

## Caption
> Fig. 4. Convolution, max-pooling and GEMM compute engines.

## Citing Paragraphs in Paper
- **[p.10]** Convolution Compute Engine (CCE): Figure 4 depicts the architecture of the CCE. The CCE instantiates 𝑁pe parallel convolution processing elements (PE), each supporting 𝐾×𝐾multipliers for the convolution kernel size 𝐾. The number of PEs, 𝑁pe, is typically configured to match the number of output channels (𝐶𝑙) for a given convolution layer. Depending on the resource availability, we apply channel folding by limiting 𝑁pe = 𝑁max
- **[p.11]** Max-Pooling Compute Engine (MCE): The MCE operates at the same parallel granularity as the CCE, consuming 𝑁pe parallel outputs per cycle. In streaming mode, max-pooled outputs are forwarded directly to the next compute engine, whereas in temporal reuse mode, they are written back to external memory. The MCE maximizes throughput by computing max-pooling over streamed input feature maps. As shown in Figure 4, it operates in a fully-pipelined manner, overlapping input buffering, max-pool window reduction, and requantization to achieve a high processing rate of pixels. The MCE comprises 𝑁pe parallel comparator trees, each supporting a 𝐾m × 𝐾m window, where 𝐾m denotes the max-pooling window size. Each comparator tree reduces its inputs to a single maximum value, yielding 𝑁pe outputs. These outputs are then requantized using precomputed scales and zero-points and streamed to the next layer.
