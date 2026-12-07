# Paper Context — Figure 10
- **Paper**: Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_oaken.pdf`

## Caption
> Figure 10: Operations of memory management unit (MMU) for handling dense and sparse data.

## Citing Paragraphs in Paper
- **[p.9]** Since the dequantization engine does not require the entire KV cache for its operation, we designed it to function in a streaming manner. This design allows the dequantization engine to maintain low latency, while efficiently processing all past KV cache. Memory management unit. Figure 10 illustrates the operations of memory management unit, which manages the reading and writing of quantized KV cache. We design the MMU unit to handle dense- and-sparse matrices in a page-based manner, optimizing bandwidth utilization. It supports multiple memory accesses in burst mode and streamlined operations to hide latency of memory and quantiza- tion/dequantization operations. Since Oaken’s MMU units share a common address space, MMU operates in each compute core inde- pendently, preventing interference. Without this specialized MMU, processing variable-sized sparse matrices would require additional overhead for indexing, reshaping, and subsequent operations. There are two major challenges associated with the design of MMU unit:
