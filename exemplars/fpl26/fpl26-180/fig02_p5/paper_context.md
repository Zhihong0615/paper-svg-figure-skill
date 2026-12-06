# Paper Context — Figure 2
- **Paper**: FPGA Acceleration of Fully Homomorphic Encryption with Adaptive Key Switching
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-180.pdf`

## Caption
> Fig. 2. Performance trade-off between HKS and KLSS across Ct levels

## Citing Paragraphs in Paper
- **[p.5]** With the proposed memory-efficient KLSS datapath and prior on-chip HKS datapaths [9], [12], intermediate Ct trans- fers to off-chip memory are avoided. Therefore, memory traffic mainly consists of input Ct, twiddle factors, and evaluation keys. Fig. 2 shows the modeled latency of HKS and KLSS across Ct levels. The results show that KLSS outperforms HKS at high Ct levels due to the reduced number of limbs during ModUp, which significantly lowers the cost of NTT, KeyInnerProd, and BConv. However, as the Ct level decreases, the KLSS digit size α′ ˜β approaches ℓ+k+1 of HKS, reducing the algorithmic advantage of KLSS. Combined with the higher
- **[p.8]** Table VII summarizes the results on deep benchmarks and compares latency with prior accelerators. For bootstrapping, the Adaptive configuration performs similarly to KLSS-only, which aligns with our expectations. Bootstrapping first restores the ciphertext level from 1 to L = 38 using an inexpen- sive ModUp operation, after which the subsequent expensive operations consume Lboot levels. As shown in Fig. 2, after bootstrapping, the remaining Ct level becomes Leff = 23,
