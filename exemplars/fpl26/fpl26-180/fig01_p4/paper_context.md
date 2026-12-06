# Paper Context — Figure 1
- **Paper**: FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-180.pdf`

## Caption
> Fig. 1. Proposed memory-efficient KLSS datapath on FPGA

## Citing Paragraphs in Paper
- **[p.3]** forms without transferring intermediate ciphertexts to off-chip memory, significantly reducing memory traffic and latency. In contrast, KLSS is a relatively new technique; no prior work has optimized the KLSS datapath for FPGAs. KLSS introduces two main challenges: (1) a decomposed evaluation key (evk) that increases the buffer requirements, and (2) an additional limb recovery step that requires extra basis conversions and generates a large number of intermediate Ct limbs that are difficult to buffer on-chip. To address these challenges, we propose a memory-efficient KLSS datapath (Fig. 1) that avoids intermediate Ct transfers to off-chip memory on the target FPGA device with 43 MB SRAM capacity.
