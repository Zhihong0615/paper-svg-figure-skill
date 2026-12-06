# Paper Context — Figure 2
- **Paper**: TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-247.pdf`

## Caption
> Fig. 2: FPnew FMA SIMD slice and TransDot microarchitecture.

## Citing Paragraphs in Paper
- **[p.2]** Fig. 2(a) illustrates the open-source FPnew multi-format FMA slice, which supports FP32, FP16, and FP8 execution in both scalar and SIMD modes. The FMA (A × B + C) is implemented by multiplying the mantissas of A and B to generate a carry-save product, while the exponent datapath computes the alignment shift for operand C. An alignment shifter aligns the mantissa of C with the product, after which the aligned operands are accumulated using an adder sized to a no-precision-loss range ((3p + 4), where p denotes the precision in bits, i.e., mantissa bits + 1).
- **[p.2]** In contrast, TransDot introduces explicit DPA support for various formats, allowing trans-precision FMA to achieve SIMD-equivalent throughput. For better area efficiency, Trans- Dot abandons FPnew’s lane-replication approach in favor of fine-grained datapath reuse across precision modes through configurable arithmetic and logic subcomponents. The mi- croarchitecture of TransDot is shown in Fig. 2(b).
