# Paper Context — Figure 3
- **Paper**: NELSSA: A GPU-PNM Heterogeneous System for Mixed-Length LLM Serving via Length-based Request Placement
- **Venue**: micro 2026
- **PDF**: `pdf/micro/micro26_nelssa.pdf`

## Caption
> Fig. 3. Decode attention latency across sequence lengths. A crossover point exists beyond which PNM execution can outperform GPU execution, with its location varying across hardware configuration and system conditions.

## Citing Paragraphs in Paper
- **[p.4]** However, existing PNM-based approaches uniformly route all requests to PNM regardless of length, which is not al- ways the most efficient strategy. As shown in Figure 3, a crossover point exists between GPU dense attention and PNM sparse attention as a function of sequence length. Below this threshold, the fixed overhead of PNM offloading, including network latency and host-side dispatch, outweighs the band- width advantage PNM provides, making the GPU the faster execution path. Naively routing all requests to PNM can therefore introduce performance regression for short requests, which constitute the majority of real-world workloads.
- **[p.6]** PNM < C−1 C·BWGPU , a condition that becomes progressively easier to satisfy as N increases. Figure 3 illustrates how Lcrossover(N) varies with device count. With a single PNM device, the crossover lies at a sequence length that exceeds most practical workloads, motivating the multi-PNM design. As N increases, the crossover shifts toward shorter sequences, enabling a broader range of requests to be efficiently served on the PNM tier.
