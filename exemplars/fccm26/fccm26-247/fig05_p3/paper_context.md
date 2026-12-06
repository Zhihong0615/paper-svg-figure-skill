# Paper Context — Figure 5
- **Paper**: TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-247.pdf`

## Caption
> Fig. 5: TransDot multi-mode multiplier architecture. The red part shows new hardware for dot-product operations compared to an array multiplier. (G: Gate).

## Citing Paragraphs in Paper
- **[p.3]** Fig. 5 illustrates the proposed multi-mode multiplier, which enables datapath reuse across scalar, SIMD, and DPA modes. The original 24-bit mantissas in FP32 mode are partitioned into four 6-bit segments. 8 12-bit and 2 24-bit partial products are generated once and selectively combined according to the execution mode. In scalar mode, the full adder tree is enabled to produce a full-precision result. In low-precision SIMD and DPA mode, corresponding partial sums are gated. In DPA mode, six shifters are added for alignment shifting, and six negate units are added to determine conditional negation for subtraction cases. A reconfigurable pipeline stage can be inserted to alleviate timing pressure across modes.
