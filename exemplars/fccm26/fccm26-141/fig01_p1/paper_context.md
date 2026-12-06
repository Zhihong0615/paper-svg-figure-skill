# Paper Context — Figure 1
- **Paper**: Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-141.pdf`

## Caption
> Fig. 1. Latency comparison for both software and hardware implementation of the literature solution, compared to the respective pyramidal versions. Notably, the hardware does not benefit from the pyramidal as the software version does.

## Citing Paragraphs in Paper
- **[p.1]** Image registration is a representative case where runtime flexibility is essential. The goal of such a procedure is to align a floating 3D image with a reference, correcting acquisition distortions caused by differences in modality or time instants [14]–[17]. It is widely used in multiple scenarios, such as robotic surgery [18], atlas construction [19], and augmented reality [20]. Image registration pipelines typically combine heuristic pre-processing with deep-learning-based non-rigid alignment. However, the workload is highly unbalanced, as pre-processing can be orders of magnitude slower [21]. Accordingly, state-of- the-art AIE–PL accelerators focus on pre-processing, outper- forming FPGA and GPU solutions [6], [12]. However, these approaches are unsuitable for modern applications requiring flexible, multi-stage workflows. In particular, modern pipelines adopt pyramidal, coarse-to-fine schemes [22], [23], in which the alignment starts at low resolution and is progressively refined at higher resolutions. As shown in the first two bars of Figure 1, a pyramidal strategy alone nearly doubles the performance of the state-of-the-art software implementation. In contrast, applying the same strategy to the hardware-accelerated pipeline (third and fourth bars in Figure 1) is unsatisfactory: the multi-level scheme is even slower than single-resolution registration because each pyramid level requires a different bitstream, and the resulting reconfiguration overhead dominates.
