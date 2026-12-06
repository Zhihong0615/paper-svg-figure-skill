# Paper Context — Figure 8
- **Paper**: ViM-Q: Scalable Algorithm-Hardware Co-Design for Vision Mamba Model Inference on FPGA
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-131.pdf`

## Caption
> Figure 8: Design space exploration of weight bit-widths W and quantization block sizes B.

## Citing Paragraphs in Paper
- **[p.7]** 2) Design Space Exploration: We conduct a design space exploration across weight bit-widths W ∈{3, 4, 5} and block sizes B ∈{16, 32, 64}, as illustrated in Figure 8. Results indicate a sharp performance cliff below 4 bits: for ViM-t (B = 32), reducing W from 4 to 3 degrades Top-1 accuracy by 11.3%, whereas increasing to W = 5 yields diminishing re- turns, with the larger ViM-b exhibiting identical accuracy. This suggests that 4-bit weights provide sufficient representational capacity without the storage overhead of 5-bit. Regarding quantization granularity, while larger models remain robust to block size variations, ViM-t is more sensitive to coarse granularity. While increasing to B = 64 causes distinct degradation compared to B = 32, refining the granularity further to B = 16 yields negligible returns. Consequently, we select B = 32 as the global configuration to secure fidelity for compact models while minimizing hardware overhead.
