# Paper Context — Figure 7
- **Paper**: NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement
- **Venue**: micro 2026
- **PDF**: `pdf/micro/micro26_nelssa.pdf`

## Caption
> Fig. 7. KV cache partitioning strategies for multi-PNM development: (i) head-wise and (ii) cluster-wise.

## Citing Paragraphs in Paper
- **[p.8]** NELSSA distributes the KV cache across multiple PNM modules to scale both memory capacity and attention through- put in proportion to deployment needs. The partitioning strat- egy is a key design choice that determines the efficiency of the multi-PNM system (see Figure 7). Cluster-wise partitioning (Figure 7(ii)) stores complete clusters on individual modules, preserving large access granularity. However, depending on workload characteristics and sparse selection patterns, target clusters may concentrate on specific modules, potentially leading to load imbalance. While this effect may diminish as context length grows, NELSSA adopts head-wise partitioning (Figure 7(i)), where all PNM modules process the same list of clusters but compute only their assigned attention heads. This provides robust load balancing regardless of context length or dynamic sparsity patterns. Although partitioning across multiple modules reduces the access granularity per cluster, this size still exceeds the typical row buffer capacity (1–2 KB) of DDR5 DRAM, sufficiently amortizing the row activation penalty (t RCD). Combined with bank-level parallelism, head- wise partitioning maintains high effective bandwidth even under random access patterns.
