# Paper Context — Figure 7
- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-131.pdf`

## Caption
> Figure 7: Fine-grained pipelined SSM architecture.

## Citing Paragraphs in Paper
- **[p.5]** State Update (b) Micro-architecture of state space update engine. Figure 7: Fine-grained pipelined SSM architecture.
- **[p.5]** To exploit FPGA spatial parallelism, we design a fine- grained accelerator that decomposes SSM computation into three decoupled, concurrently operating macro-pipeline stages: State Space Update, State Projection, and Fused Output Gen- eration, as shown in Figure 7(a). We employ a tiling strategy along the state dimension, processing blocks of NB states in parallel to adapt to varying state dimensions.
- **[p.6]** Discretization Step. We employ a broadcasting architecture to compute the discretized state transition gate ¯A = exp(∆·A) and the input-modulated control term ¯Bu = (∆· u) · B, as illustrated in Figure 7(b). For token t and channel d, the scalar pair (∆t[d], ut[d]) is fetched. The product (∆u)t[d] is computed locally, and both ∆t[d] and (∆u)t[d] are broadcast across NB parallel PE lanes. These lanes simultaneously receive the projection slice Bt and the corresponding local weights A. Inside the PEs, two parallel operations execute: (1) The ∆value multiplies local A weights via an optimized exponential approximation to generate the decay gate ¯A. (2) The ∆u value multiplies vector Bt to produce ¯Bu. This dataflow decouples the feature dimension D from the state expansion N, enabling high spatial parallelism.
