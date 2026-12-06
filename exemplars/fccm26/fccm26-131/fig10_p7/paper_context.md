# Paper Context — Figure 10
- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-131.pdf`

## Caption
> Figure 10: Physical floorplan of the implementation on ZCU102 FPGA after place-and-route.

## Citing Paragraphs in Paper
- **[p.7]** 1) Physical Implementation and Resource Utilization: We implemented the proposed ViM-Q accelerator on an AMD ZCU102 FPGA. Figure 10 shows the post-implementation floorplan. Table V summarizes the post-route metrics. The design achieves robust timing closure at 350 MHz. Block RAMs are the dominant resource, utilizing 80.81% of capacity for buffering weights and intermediate states to minimize off-chip access. Logic (LUTs/FFs) and DSP usage remain balanced at approximately 50%, leaving room for expansion. Total power consumption is approximately 12.77 W.
