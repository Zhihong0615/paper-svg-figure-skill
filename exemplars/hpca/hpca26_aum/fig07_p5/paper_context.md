# Paper Context — Figure 7
- **Paper**: AUM: Unleashing the Efficiency Potential of Shared Processors with Accelerator Units for LLM Serving
- **Venue**: hpca 2026
- **PDF**: `pdf/hpca/hpca26_aum.pdf`

## Caption
> Fig. 7: Comparison of cycle distributions with variable AU usages on evolving platforms. The yellow, gray, blue, and green categories are retiring, bad speculation, frontend bound, and backend bound, respectively.

## Citing Paragraphs in Paper
- **[p.5]** 1) Frontend resources are oversupplied.: Frontend re- sources are responsible for providing µops for AU execution, and frontend bound means execution stalls at the L1 instruc- tion cache, fetch unit, and decoder components. As shown in Figure 7, we compare applications with variable AU usages with traditional non-AU applications, mcf benchmark from SPECCPU [8], and ads services from Google [35]. Based on CPU cycle distributions, we mainly have three observations: (1) AU frontend bound is significantly less than the general functional units. AU follows the SIMD paradigm with a smaller instruction working set and fewer i-cache misses, leading to lower fetch latency than before [35] (5% →1%). (2) Increasing AU usages cause similar frontend bound by comparing pure matrix multiplication (GEMM), prefill, and decode on the GenA platform. (3) Higher bandwidth platforms cause greater frontend bound.
- **[p.6]** abundant frontend resources for AU, backend resources are un- der strain and restrict AU performance, as shown in Figure 7. To investigate the overload causes, we further decompose the backend resource in Figure 8.
