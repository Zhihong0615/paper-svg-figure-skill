# Paper Context — Figure 4
- **Paper**: ExSpike: A General Full-Event Neuromorphic Architecture for Exploiting Irregular Sparsity with Event Compression
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-188.pdf`

## Caption
> Fig. 4: Hardware implementation of event-driven convolution.

## Citing Paragraphs in Paper
- **[p.3]** 1) Proposed Architecture Features: Fig. 4 illustrates the hardware implementation of the proposed event-driven con- volution dataflow, which consists of five main components. First, the spike sequence storage strategy 1 is adopted, in which each address in the Spike SRAM stores spike data from all input channels at the same spatial location. Next, the fast event filter 2 identifies one valid event position per cycle. Specifically, it first extracts the one-hot code corresponding to the lowest active bit and then uses this code as an index to obtain the corresponding valid position from a look-up table.
