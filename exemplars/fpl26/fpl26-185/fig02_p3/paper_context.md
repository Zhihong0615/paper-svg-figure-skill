# Paper Context — Figure 2
- **Paper**: Jack of All Scales: A Versatile FPGA Tensor Block for MXFP Precisions
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-185.pdf`

## Caption
> Fig. 2: Illustrations of multiplier packing with 2b, 3b, or 4b operands packed into an 18b input multiplied with a shared operand. The resulting products are extracted from the 36b multiplier output. An appropriately sized padding is introduced between packed operands such that their corresponding outputs do not overlap in the final result.

## Citing Paragraphs in Paper
- **[p.3]** In this approach, we exploit the fact that MXFP elementwise multiplications reduce to narrow unsigned fixed-point signifi- cand multiplications, which can be packed into the DSP block’s fixed-point multiplier arrays. Since the significand products must be aligned by their per-element exponent sums before summation, we cannot use the DSP block’s sum-of-two 18×18 or sum-of-six 9×9 modes, which perform fixed summation of products without alignment. Instead, we configure the DSP block in the two independent 18×18 multiplication mode and pack multiple significand multiplications into each multiplier. The DSP packing follows a similar approach to that presented in [21], [22]; multiple narrow multiplications are mapped to a single wide multiplier by spacing the operands such that their partial products do not overlap in the output word. This requires that all multiplications packed into the same array share one operand, with the other operands concatenated and spaced appropriately across the input word as illustrated in Fig. 2. The
