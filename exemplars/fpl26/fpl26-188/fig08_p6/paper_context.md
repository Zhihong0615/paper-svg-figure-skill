# Paper Context — Figure 8
- **Paper**: ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-188.pdf`

## Caption
> Fig. 8: Latency breakdown for SpikingFormer-2-512 under Baseline and APEC-2. For each block, the total execution latency is decomposed into waiting-for-weight-ready (Weight) cycles, buffer cycles, and calculation cycles.

## Citing Paragraphs in Paper
- **[p.6]** Another notable observation is that event reduction does not always translate into proportional throughput improve- ment for every layer. Some layers, such as Conv6+7 in VGG11 and Enc0 in SpikingFormer, exhibit reduced event counts but only marginal throughput changes, suggesting that their performance is constrained by other architectural bottle- necks beyond event-driven accumulation alone. As a concrete example, Fig. 8 shows the cycle-level latency breakdown of SpikingFormer-2-512 before and after applying APEC- 2. Although APEC-2 reduces the calculation cycles in both Enc0.SSA and Enc0.FFN, the Weight cycles increase signifi- cantly, offsetting the computation reduction and resulting in limited end-to-end latency improvement. Therefore, APEC- G2 is beneficial when the saved calculation cycles exceed the additional weight/buffer cycles; otherwise, the increased weight-ready latency may offset the event-compression gain, making APEC-G2 more suitable for computation-bound layers with strong adjacent-position spike overlap.
