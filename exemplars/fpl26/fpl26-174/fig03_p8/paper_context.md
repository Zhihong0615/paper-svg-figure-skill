# Paper Context — Figure 3
- **Paper**: Taming the Exponential: A Fast Softmax Surrogate for Integer-Native Edge Inference
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-174.pdf`

## Caption
> Fig. 3. Aggregate softmax throughput vs. number of AMD AI Engine tiles.

## Citing Paragraphs in Paper
- **[p.8]** Multi-tile scaling: Figure 3 illustrates aggregate through- put as the number of AI Engine tiles grows from 1 to 184 on the AIE-MLv2 array (AMD Versal VEK385). The reason we can use multi-tile scaling is that since each softmax row is completely independent, each tile will process a completely different set of rows than all other tiles with no need for inter-tile communication. Each tile also loads the per-head parameters (Bh, Sh, Dmax,h) for its assigned rows from local tile memory based upon the row’s head identifier and therefore does not require any synchronization. Aggregate throughput is obtained by scaling the measured single-tile throughput across independent rows processed on multiple tiles. Due to
