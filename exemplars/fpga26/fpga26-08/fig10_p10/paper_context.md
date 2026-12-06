# Paper Context — Figure 10
- **Paper**: Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-08.pdf`

## Caption
> Figure 10: Detailed Timing and Area Results of Our Approach Compared to the LSQ-Based Approach for Histogram.

## Citing Paragraphs in Paper
- **[p.8]** Figure 10 shows more detailed results for the Histogram bench- mark (other benchmarks follow a similar pattern). Figure 10a shows the execution time and the number of slices for different LSQ sizes and 𝑁values, and demonstrates that our approach consistently achieves Pareto-dominant solutions across different LSQ sizes. Fig- ure 10b further confirms that both LSQ-based designs and ours exploit the same access reordering opportunities, leading to similar clock cycle counts. It is important to emphasize that, as shown in Figure 10a, beyond a certain point, there are no further reordering opportunities. Increasing the sizing parameters past this point only increases the critical path without reducing the cycle count, leading to an increase in overall execution time. Finally, Figure 10c shows that for 𝑁≤3, when the critical path is dominated by other parts of the design, our approach achieves a shorter critical path than the LSQ-based implementation. However, beyond this point, once the critical path becomes dominated by the circuitry introduced by our approach, the critical path increases—a drawback of the dataflow- based implementation. A similar pattern appears for individual resources, LUTs and FFs, in Figures 10d–10i.
- **[p.10]** (i) CP vs. FF Count Figure 10: Detailed Timing and Area Results of Our Approach Compared to the LSQ-Based Approach for Histogram.
