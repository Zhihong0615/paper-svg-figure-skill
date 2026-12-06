# Paper Context — Figure 5
- **Paper**: Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-141.pdf`

## Caption
> Fig. 5. Data pre-processing pipeline. Combining ITK modules with custom parallel operations, PeterPan application pre-processes the input volumes to find the most informative sub-volumes. Such a sub-volume is then resized to build the pyramidal levels requested by the end-user. Finally, each pair of reference and floating sub-volumes, once per level, is reshaped into a depth-wise data layout to favour the accelerator processing.

## Citing Paragraphs in Paper
- **[p.5]** Given this workflow, software pre-processing can dominate runtime, as it must (i) extract the sub-volume and (ii) prepare the inputs for each pyramid level. We therefore introduce a DPPU, depicted in Figure 5. We design the DPPU to be efficient and, when applicable, to overlap with bitstream programming (which in our case takes roughly 2 seconds). It extracts and resizes either a manually specified sub-volume or an automatically selected sub-volume, chosen according to image features properly weighted by user-defined coefficients. In our implementation, we constrain 𝐷𝑧to be a multiple of 32 to align with the AIE vector access granularity. To remain general and reusable, the DPPU supports multiple feature maps, including
