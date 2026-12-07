# Paper Context — Figure 7
- **Paper**: Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_pimba.pdf`

## Caption
> Figure 7: Overview of the proposed P!"#$ system.

## Citing Paragraphs in Paper
- **[p.6]** Building upon the aforementioned principles, we propose P!"#$, a PIM-enabled system designed to accelerate state update and atten- tion operations while minimizing PIM area overhead. We "rst focus on P!"#$ as a state update operation accelerator, while attention operation acceleration is detailed in Section 5.4. Figure 7 provides a high-level overview of P!"#$ system. (1) P!"#$ system. P!"#$ handles user requests in two phases: pre"ll and generation. In the pre"ll phase, all operations, including state updates, run on the GPU, as they can be restructured into compute-intensive forms [15, 70]. In the generation phase, P!"#$ o%oads the state update and attention operations to the PIM, while other operations remain on the GPU. For the PIM-executed opera- tions, P!"#$ transfers operands to PIM registers, computes partial sums, and sends the results back to the GPU for accumulation.
