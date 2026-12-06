# Paper Context — Figure 7
- **Paper**: SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-18.pdf`

## Caption
> Figure 7: Contraction unit architecture diagram.

## Citing Paragraphs in Paper
- **[p.7]** To implement an accumulation unit capable of performing this addition without interruption between quartets, we design a stream- ing contraction unit shown in Fig. 7. This unit is comprised entirely of flush-able pipelines, with all except the packet router, which has complex control logic, being free-running. The packet router gets information during runtime on how many sequential values should be accumulated together, along with the distance between values that need to be accumulated. It then uses a loopback mechanism where it can send pairs of packets to be summed that will come back to it after a hardware loopback latency delay. When a value loops-back, it can either be directed into the loopback sum again for further accumulation, or, if accumulation is complete, be directed out to the final stage.
