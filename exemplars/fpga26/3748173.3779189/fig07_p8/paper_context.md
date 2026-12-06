# Paper Context — Figure 7
- **Paper**: 3748173.3779189
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/3748173.3779189.pdf`

## Caption
> Figure 7: Optimizations of floating point multiplier.

## Citing Paragraphs in Paper
- **[p.8]** still consume multiple DSPs. Eliminating even a single DSP can significantly impact scalability when instantiating multi- ple token processors. An FP16 multiplication consists of an 11-bit mantissa multiplication and a 5-bit exponent addition. We observe that operand packing and DDR techniques can be applied to these operations as well shown in Fig.7, effectively halving the DSPs compared with the IP implementation. We assume two sets of FP16 inputs (𝑥,𝑤) and (𝑦,𝑧) need to be multiplied to yield 𝑥𝑤and 𝑦𝑧. We place the extended 11-bit mantissa of 𝑥and 𝑦on the A and D ports of the DSP, respectively, and once again exploit the IN- MODE[1][2] gating logic inside the DSP 2 to gate between 𝑥and 𝑦{(𝑔?𝑥: 0) + (𝑔?0 : 𝑦)}, thereby eliminating the need for an addi-
