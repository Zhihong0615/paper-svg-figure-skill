# Paper Context — Figure 6
- **Paper**: Adaptive AIE–PL Systems for Efficient End-to-End Pyramidal 3D Image Registration
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-141.pdf`

## Caption
> Fig. 6. Registration step (TX+MI) latency analysis. The non-optimized PeterPan version presents a 60% overhead, mitigated by the AIE-PL co-design strategy.

## Citing Paragraphs in Paper
- **[p.7]** Figure 6 depicts the latency analysis, showcasing both version of PeterPan. The 2-level merging, PeterPan2, hits slightly higher working frequencies (210MHz vs 200MHz), leading to better performance. Against competitors, PeterPan2 consis- tently outperforms the FPGA- and GPU-accelerated solution, attaining 21.66× improvement against the fastest GPU-based implementation on NVIDIA A5000. Compared with AIE-PL competitors, PeterPan2 achieves performance comparable to the current state-of-the-art implementation, TRILLI. Such a similarity is attributable to the similar partitioning strategy applied. Indeed, the design is currently compute-bounded on the interpolation task, and both solutions leverage 128 IPEs to parallelize it. Furthermore, as we use the same algorithm to overlap transformation and interpolation, both PeterPan2 and TRILLI are bound to power-of-two IPE; consequently, further scaling IPEs would exceed the AIE budget. In terms of energy efficiency, instead, PeterPan2 is less efficient than TRILLI (0.90×) as it has a higher power cost and equal latency.
