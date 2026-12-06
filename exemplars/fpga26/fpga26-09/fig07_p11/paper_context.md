# Paper Context — Figure 7
- **Paper**: EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-09.pdf`

## Caption
> Figure 7: Execution time vs. eager loop re-entry count (𝑛), and execution time in cycles vs. resource usage for different eager loop re-entry count (𝑛). Increased eager execution decreases latency, but increases resource usage. After the condition bottleneck has been eliminated, increasing eager execution does not improve performance, and can reduce performance on nested loops (dashed lines).

## Citing Paragraphs in Paper
- **[p.10]** Auxiliary Experiment 2: Eager Loop Re-Entry. As discussed in Section 5, our sequence of rewrites has a parameter 𝑛, which decides how many times to eagerly re-enter a loop. We use a throughput-based analysis to calculate the value of 𝑛which maxi- mizes performance. However, 𝑛can also be used to trade-off per- formance vs. area. Fig. 7 illustrates execution cycles vs. 𝑛, as well
- **[p.11]** as execution cycles vs. resource usage, for various kernels. While a branch-condition-based bottleneck is still present, increasing 𝑛 multiplies the original throughput by 𝑛+ 1 (𝑛= 1 doubles through- put, 𝑛= 2 triples throughput, etc.), decreasing the execution length. This comes at a resource cost, creating the Pareto frontier shown in Fig. 7—we show LUTs here, but FFs also follow a similar trend. Once the bottleneck has been completely eliminated, increasing 𝑛 no longer provides performance gains. For nested loops, further in- creasing 𝑛worsens execution time—the loop cannot be re-executed until the first execution finishes, which eager execution delays.
