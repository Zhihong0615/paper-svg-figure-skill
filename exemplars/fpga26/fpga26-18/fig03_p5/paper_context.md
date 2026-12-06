# Paper Context — Figure 3
- **Paper**: SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-18.pdf`

## Caption
> Figure 3: SORCERI streaming architecture diagram.

## Citing Paragraphs in Paper
- **[p.4]** SORCERI splits the 21 most commonly used canonical quartet classes into three overlays in order to make it easier to balance the varying computational demands of different quartet classes. Each computation stage is implemented as a Vitis HLS kernel and are connected to each other using kernel-to-kernel streams as shown in Fig. 3. Unless the stage has an internal buffer, it is implemented using free-running pipelines to allow for continuous and high- throughput processing with less fanout and simpler pipeline control logic. Stages that do contain an internal buffer are implemented using PIPOs (ping-pong buffers) in a dataflow fashion, such that the throughput is not affected by data reads/writes and data can be processed every cycle. SORCERI takes the basis set and a list of basis
