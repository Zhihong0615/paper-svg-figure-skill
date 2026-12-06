# Paper Context — Figure 2
- **Paper**: Design Rules for Extreme-Edge Scientific Computing on AI Engines
- **Venue**: fpl26
- **PDF**: `pdf/fpl26/fpl26-202.pdf`

## Caption
> Fig. 2. HLS4ML performance scalability. Performance is measured by Interval, i.e., the time between output batches in steady-state execution. A smaller Interval indicates higher throughput and thus better performance. In the resource-abundant regime, HLS4ML can fully parallelize the design, so Interval remains nearly constant while resource consumption increases with workload sizes. In the constrained-resource regime, arithmetic units must be time- multiplexed with a reuse factor, thereby reducing throughput and increasing the interval. AIE performance is also shown for reference.

## Citing Paragraphs in Paper
- **[p.3]** We construct a synthetic workload of dense layers and ex- amine how performance scales with workload size in HLS4ML (see Fig. 2). As workload size increases, both strategies see an increase in the interval (the time between output batches in steady-state execution), especially when the design no longer fits on the PL with rf=1. Under the Latency strategy, the interval rises sharply, and resources are quickly exhausted. Under the Resource strategy, the interval grows steadily, making it a more practical option for medium-sized NNs that require a resource-latency trade-off.
