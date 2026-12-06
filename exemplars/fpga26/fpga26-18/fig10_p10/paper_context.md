# Paper Context — Figure 10
- **Paper**: SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-18.pdf`

## Caption
> Figure 10: Average throughput comparison between SOR- CERI, libint on 64-core CPU, libintx on an A40 GPU, and best previous FPGA design.

## Citing Paragraphs in Paper
- **[p.9]** Fig. 10 shows that SORCERI achieves an average 1.50x speedup against the 64-core CPU, 0.96x speedup against the A40 GPU, and 1.57x speedup against SERI. Please note the PCIe data transfers are excluded in the SERI and libintx benchmark on the Nvidia A40 GPU, while SORCERI includes the transfer of result ERIs back to host memory. This demonstrates that our design is competitive in the majority of mid-to-large quartet classes and achieves signif- icant speedups for smaller quartet classes compared to the CPU, while performing on par with libintx on GPU. Compared to SERI, SORCERI outperforms for most quartet classes despite integrating additional computation stages for contracted ERIs.
