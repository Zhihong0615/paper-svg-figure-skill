# Paper Context — Figure 6
- **Paper**: SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-18.pdf`

## Caption
> Figure 6: Element rotation scheme with lower congestion and resource utilization.

## Citing Paragraphs in Paper
- **[p.7]** We solve this by applying a progressive multistage element shift to rotate values when reading, as shown in Fig. 6 (right half). This reduces fanout, the size of the multiplexers connecting ports, and the number of connections. This enables practical implementation for large buffer sizes. The only limitation is that the implemented buffer sizes need to be square and the dimensions must be a power of 2. This is needed in order to allow for efficient modulo operations in the shifting stages.
