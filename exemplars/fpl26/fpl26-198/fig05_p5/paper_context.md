# Paper Context — Figure 5
- **Paper**: DGNNFlow: A Streaming Dataflow Architecture for Real-Time Edge-based Dynamic GNN Inference in HL-LHC Trigger Systems
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-198.pdf`

## Caption
> Fig. 5. Average E2E Latency per graph by Batch size

## Citing Paragraphs in Paper
- **[p.5]** We evaluated E2E latency for DGNNFlow, CPU, and GPU. E2E latency consists of data transfer time between host and de- vice (for DGNNFlow, GPU) and edge-based dynamic GNN in- ference runtime. Input dynamic graph construction time is only for generation of model’s input and excluded from E2E latency for all of DGNNFlow, CPU, GPU to allow for measurement of model’s actual execution time. Fig. 5 illustrates average E2E latency per graph for GPU at batch sizes 1 to 8 and for CPU, DGNNFlow at batch size 1. DGNNFlow achieves 0.36 ms per graph. DGNNFlow is 3.54x and 2.29x faster than CPU Baseline SW and Optimized SW versions respectively. DGNNFlow outperforms GPU Baseline SW version by 4.36x, 2.14x and outperforms GPU Optimized SW version by 2.59x, 1.30x for batch sizes 1 and 2 respectively. Higher batch size reduces GPU’s average E2E latency per graph, so GPU can deliver higher throughput when batching. However, due to real-time, event-triggered nature of HL-LHC trigger systems, only batch size of 1 remains the main comparison point.
