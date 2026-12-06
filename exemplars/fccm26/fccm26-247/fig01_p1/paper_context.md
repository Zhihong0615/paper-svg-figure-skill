# Paper Context — Figure 1
- **Paper**: TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-247.pdf`

## Caption
> Fig. 1: Throughput comparison among FP32 scalar FMA, FP8 packed SIMD FMA, and FP8-to-FP32 trans-precision FMA, with and without native dot-product accumulation (DPA) support.

## Citing Paragraphs in Paper
- **[p.2]** width, which can produce only a single high-precision result per cycle when software workloads require trans-precision execution, forcing SIMD datapaths and input bandwidth to be underutilized, as illustrated in Fig. 1. Dot-product ac- cumulation (DPA) execution overcomes this limitation by packing reduced-precision operands into a SIMD datapath and accumulating all products into a higher-precision output. As Fig. 1 shows, by collapsing multiple low-precision products into one high-precision result, DPA preserves FPU input and output bandwidth while achieving throughput comparable to non-trans-precision SIMD execution within a single FPU.
