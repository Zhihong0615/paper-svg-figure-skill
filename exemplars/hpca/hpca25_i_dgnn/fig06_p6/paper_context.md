# Paper Context — Figure 6
- **Paper**: I-DGNN: A Graph Dissimilarity-based Framework for Designing Scalable and Efficient DGNN Accelerators
- **Venue**: hpca 2025
- **PDF**: `pdf/hpca/hpca25_i_dgnn.pdf`

## Caption
> Fig. 6. Overview of the proposed I-DGNN accelerator architecture.

## Citing Paragraphs in Paper
- **[p.6]** As shown in Fig. 6, the proposed I-DGNN accelerator consists of a request dispatcher, an instruction buffer, a fine- grained pipeline scheduler, a dataflow generator, a PE con- figuration unit, a buffer controller, a global buffer (GLB), a Dissimilarity Identification Unit, and a PE array interconnected by a torus topology. The accelerator sends instructions to the fine-grained pipeline scheduler, which determines the resource allocation, dataflow, and mapping. The PE array is connected through a torus topology. The detailed microarchitecture of the PE will be described in the following sections.
