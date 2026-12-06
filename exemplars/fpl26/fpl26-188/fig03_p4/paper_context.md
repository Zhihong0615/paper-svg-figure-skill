# Paper Context — Figure 3
- **Paper**: ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-188.pdf`

## Caption
> Fig. 3: The overall architecture of ExSpike.

## Citing Paragraphs in Paper
- **[p.3]** Fig. 3 illustrates the overall architecture of ExSpike, which consists of four computing cores: the Sparse Core, the event- driven processing element (EPE) Core, the Attention Core, and the event-driven average-pooling and fully connected (EAFC) Core. In the Sparse Core, spike sequences are fetched from either the Spike SRAM or the Residual Spike SRAM, depending on the input source of the current SNN layer. The Residual Spike SRAM stores source spike feature maps used by shortcut or residual connections. Valid event addresses are then extracted by the fast event filter and stored in the address- event representation (AER) FIFO. When the AER FIFO is non-empty, it triggers the computation of the EPE Core.
- **[p.5]** As shown in Fig. 3, when an average-pooling layer is followed by a fully connected (FC) layer, the EAFC Core is activated to process valid events forwarded from the Sparse Core. Specifically, upon receiving a valid event, the FC Con- troller generates the corresponding read address for the FC Weight Memory and triggers FC computation. Therefore, the FC computation is carried out in a fully event-driven manner. To fuse average pooling with the FC layer, the FC weights are scaled offline during the generation of ExSpike configuration files. For example, for a pooling window of size 4 × 4, each FC weight is divided by 16 before the FC weight configuration files are generated.
