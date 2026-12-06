# Paper Context — Figure 6
- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-131.pdf`

## Caption
> Figure 6: Data access misalignment between the token-major input stream and the channel-major traversal of the associative scan.

## Citing Paragraphs in Paper
- **[p.5]** The selective SSM challenges efficient ViM inference due to its sequential state updates. GPUs accelerate it via associative scan [11]–[13], [56], but this conflicts with FPGA’s streaming model. As shown in Figure 6, a data access conflict arises: input arrives in token-major order, while associative scan requires channel-major traversal. Resolving this mismatch demands an expensive on-chip transposition buffer, consuming excessive BRAM and increasing control complexity. Thus, efficiently mapping the selective SSM onto spatially parallel FPGA architectures remains a key design challenge.
