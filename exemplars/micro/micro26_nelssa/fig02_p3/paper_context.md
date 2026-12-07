# Paper Context — Figure 2
- **Paper**: NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement
- **Venue**: micro 2026
- **PDF**: `pdf/micro/micro26_nelssa.pdf`

## Caption
> Fig. 2. GPU memory saturation, batch size collapse, and throughput stalls under mixed-length workload on a single H100 GPU (94 GB).

## Citing Paragraphs in Paper
- **[p.3]** When such heterogeneous requests share the same serving environment, inefficiency arises. A long-context request occu- pies a substantial portion of GPU HBM with its KV cache, preventing the scheduler from admitting new requests into the batch and, in memory-saturated conditions, forcing the running batch size to 1. This triggers Head-of-Line (HoL) blocking: subsequent short requests stall in the queue until the long request completes, leading to tail latency spikes and pending queue buildup. Figure 2 illustrates this effect on a single H100 GPU (94 GB), where scheduling a long-context request under HBM capacity pressure causes memory saturation, batch size collapse, and periodic throughput stalls.
