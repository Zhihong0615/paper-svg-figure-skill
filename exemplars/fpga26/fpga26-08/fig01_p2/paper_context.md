# Paper Context — Figure 1
- **Paper**: Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-08.pdf`

## Caption
> Figure 1: Memory Dependency Graphs. (a) Code example. (b) Dependency graph after standard static analysis; each edge 𝑖→𝑗 means accesses from memory operator 𝑖should execute in program order with those from operator 𝑗on collision. (c) Dashed edges are automatically respected in dataflow circuits, and can thus be removed [21]. The operations corresponding to any connected component of the remaining graph can be mapped to a separate LSQ. (d) LSQ 1 is unaware of the residual edges within its induced subgraph, so it must conservatively check every access against all pending predecessor and successor instances.

## Citing Paragraphs in Paper
- (No additional citing paragraphs found outside caption.)
