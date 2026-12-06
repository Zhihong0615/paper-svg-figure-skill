# Paper Context — Figure 6
- **Paper**: The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-354.pdf`

## Caption
> Fig. 6. Success rate of different placement algorithms across different benchmark categories.

## Citing Paragraphs in Paper
- **[p.7]** Our PnR outperforms AMD’s in both success rate and solution quality. Our SA with a BBCG cost function (SA+BBCG) placer achieves the highest success rate (200/202), solving 60% more benchmarks than AMD’s sequential placer (125/202). Fig. 6 breaks down success rates by benchmark category. Nearly all of our placers outperform AMD’s placer across most subsets, with the exception of the pure MILP placer (i.e., joint PnR approach in Sec. IV) and SA with MILP router cost (Sec. V-3), which frequently timeout on large benchmarks due to exponential runtime growth. Two design categories prove most challenging for solution legality: (1) large pipeline-communication synthetic benchmarks, where high-fanout communication and complex dataflow offset their low logical-core count, and (2) large real-world applications, where extensive multicast traffic creates challenging congestion.
