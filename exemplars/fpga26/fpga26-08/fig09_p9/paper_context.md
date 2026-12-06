# Paper Context — Figure 9
- **Paper**: Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-08.pdf`

## Caption
> Figure 9: Comparison with LSQ. The graphs plot execution time versus resources for all benchmarks, relative to the LSQ solution (where available, with optimal sizing [27]). The data marked with circles uses the best value for 𝑁, and the data marked with squares corresponds to 𝑁= 0 (i.e., simple sequentialization). When the best 𝑁is 0, a square is used. The larger black points are the geometric means of each data series. Our best-𝑁solution is always Pareto-optimal with respect to LSQ solutions.

## Citing Paragraphs in Paper
- **[p.8]** Table 2 summarizes the comparison of our method, sized with the best 𝑁, with the standard LSQ, sized with the optimal parameters where available [27]. The second column lists these parameters as an ordered pair, where the first value denotes the load queue size and the second denotes the store queue size. The same results are also visualized in Figure 9, plotted relative to the LSQ version (bold triangle). The dataset represented with circles in the figure refers to the configuration with the best 𝑁while the dataset represented with squares shows our results with 𝑁= 0, where accesses that have a potential dependency are simply sequentialized. The colors identify the benchmark. The larger data points in black show the geometric means of the two datasets.
- **[p.9]** (b) Best 𝑁 Figure 9: Comparison with LSQ. The graphs plot execution time versus resources for all benchmarks, relative to the LSQ solution (where available, with optimal sizing [27]). The data marked with circles uses the best value for 𝑁, and the data marked with squares corresponds to 𝑁= 0 (i.e., simple sequentialization). When the best 𝑁is 0, a square is used. The larger black points are the geometric means of each data series. Our best-𝑁solution is always Pareto-optimal with respect to LSQ solutions.
