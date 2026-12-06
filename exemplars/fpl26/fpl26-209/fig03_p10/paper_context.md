# Paper Context — Figure 3
- **Paper**: ARMOR: Robust and Efficient CNN-Based SAR ATR through Model-Hardware Co-Design
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-209.pdf`

## Caption
> Fig. 3. Overview of the hardware architecture. (Left: Streaming dataflow design, Right: Temporal resource- reuse design)

## Citing Paragraphs in Paper
- **[p.10]** available resources. For large FPGAs, we use the templates to instantiate a fully pipelined streaming dataflow accelerator. As shown in Figure 3, the architecture consists of a sequence of compute engines connected by FIFO streams, forming a pipelined chain that forwards intermediate results directly between layers. This streaming design enables continuous data flow and avoids off-chip accesses. Once inference is complete, the results are written back to the FPGA’s external memory. For resource-constrained FPGAs, we use the templates to instantiate a temporal, resource-reuse accelerator (Figure 3). In this mode, compute engines are reused across layers, and all intermediate results are written back to off-chip memory. Our parameterized template design preserves the same model mapping flow while enabling deployment across devices with different resource budgets. The modularity of the computation core also allows flexible implementation of different layers based on the model architecture.
