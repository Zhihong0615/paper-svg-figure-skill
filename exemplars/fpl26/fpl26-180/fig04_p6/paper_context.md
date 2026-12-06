# Paper Context — Figure 4
- **Paper**: FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-180.pdf`

## Caption
> Fig. 4. (a) Permute unit with an example of dp = 4; (b) Temporal permutation example with a stride 4 for 16-point (i)NTT

## Citing Paragraphs in Paper
- **[p.6]** The permutation unit provides a physical throughput of 256 coefficients per cycle. As shown in Fig. 4(a), the network consists of two spatial permutation networks based on butterfly topology and one temporal permutation network. Each spatial network has log dp stages composed of 2 × 2 switches, while the temporal network uses reorder buffers to permute data across cycles. Routing tables store switch configuration bits, and the address generation unit (AGU) generates mem- ory addresses for temporal permutations, including (i)NTT permutations based on initial addresses and automorphism permutations based on precomputed powers of 5. Fig. 4(b) shows an example of temporal permutation.
