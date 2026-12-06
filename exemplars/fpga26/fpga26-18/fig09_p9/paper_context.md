# Paper Context — Figure 9
- **Paper**: SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-18.pdf`

## Caption
> Figure 9: Energy efficiency comparison in primitive ERI equivalents per watt between SORCERI, libint on a 64-core CPU, libintx on an A40 GPU, and best previous FPGA design. Curves correspond to contraction degrees STO-4G/5G/6G.

## Citing Paragraphs in Paper
- **[p.9]** 5.3.1 Energy Efficiency Comparison. For energy efficiency, Fig. 9 shows that SORCERI achieves an average 5.96x better performance per watt against libint on EPYC 7713 64-core CPU, 1.99x better against libintx on A40 GPU, and 1.16x better against SERI. Overall, SORCERI offers superior energy efficiency compared to the CPU, and is on par with the prior best-performing primitive ERI FPGA design despite performing more calculation stages. SORCERI, being able to achieve up to 0.58 GERIS/W, also has the low absolute power consumption ranging between 61-77 W compared to 241-246 W of libint on the CPU, 120-163 W of libintx on the GPU.
- **[p.9]** As seen in Fig. 9, when comparing energy efficiency between highly contracted basis sets, different degrees of contraction (i.e. STO-4G/5G/6G) have nearly the same performance (per watt) in terms of primitive ERIs. This is because the majority of the calcula- tions, specifically Rys, VRR, and GQ, are dedicated to solving for the large number of primitive ERI components.
