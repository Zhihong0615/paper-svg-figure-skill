# Paper Context — Figure 3
- **Paper**: Design Rules for Extreme-Edge Scientific Computing on AI Engines
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-202.pdf`

## Caption
> Fig. 3. Micro-benchmarking to understand resource–latency trade-off. Each colored line represents one layer shape on PL; each point on a colored line corresponds to a different reuse factor. Larger reuse factor (top-left) results in less resource usage and higher interval (weaker performance). The black points on colored lines mark the AIE performance (y axis) and LARE value (x axis) of the corresponding layer. The blue region represents congested PL resource, where large reuse factor is required for PL deployment, and the AIE achieves better latency. The red region indicates resource-redundant PL, where spatial dataflow PL implementations provide better latency than AIE.

## Citing Paragraphs in Paper
- **[p.4]** We repeat the experiment of reuse factor sweep and deter- mining LARE for different dense layer shapes (Fig. 3). For each shape, the colored curve traces the PL resource-latency trade-off, and the black point marks the PL resource required to match the AIE interval. In this sense, LARE identifies the crossover between the PL-favorable and AIE-favorable regimes for that layer shape. This metric provides:
- **[p.4]** Fig. 3 also shows that the LARE trend is not linear, or even monotonic. This indicates that AIE utilization depends strongly on workload size and shape. In this section, we consider only the naive mapping of one layer to one AIE tile, regardless of shape. The results, therefore, also motivate the next section: how to improve AIE performance through tiling and dataflow optimization.
