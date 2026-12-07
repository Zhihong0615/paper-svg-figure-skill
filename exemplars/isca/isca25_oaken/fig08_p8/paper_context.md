# Paper Context — Figure 8
- **Paper**: Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_oaken.pdf`

## Caption
> Figure 8: Overall Oaken accelerator architecture.

## Citing Paragraphs in Paper
- **[p.8]** Figure 8 illustrates the overview of the proposed architecture, which mainly consists of compute cores, memory controllers, a host inter- face, and an interconnect. The compute cores are designed to sup- port end-to-end LLM inference operations. The memory controllers handle device memory to read data, including model parameters, keys, and values, and are also responsible for writing keys and values back to memory. The host interface employs a PCIe-based connection to communicate with the host system. This interface
