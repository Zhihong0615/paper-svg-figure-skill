# Paper Context — Figure 8
- **Paper**: The Optimal, The Fast, and The Hybrid: Automatic Placement and Routing for AIE Arrays
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-354.pdf`

## Caption
> Fig. 8. QoR of the SA + BBCG and LSMO placement algorithms, normalized to manual placement (averaged over 194 common-passing cases)

## Citing Paragraphs in Paper
- **[p.8]** Fig. 8 compares the best of the algorithms with tractable runtimes, LSMO and SA+BBCG, to manual placement over the 194 benchmarks which pass in all 3 flows. Both algorithms minimize routing usage well, and use less total NoC routing than the manual placements; they are also able to use shared memory communication more often, reducing total buffer usage. SA+BBCG is able to produce better results in all categories than LSMO, and achieves close to hand-optimized manual placement NPU runtime performance (7% higher). Despite the metric dominance of SA+BBCG, LSMO provides value due to its greater architectural adaptability. While SA+BBCG relies on carefully modelled penalty functions to predict routability and legality, LSMO’s generalized sub-problem approach makes it easier to port to new hardware architectures as only the router modelling needs to change.
