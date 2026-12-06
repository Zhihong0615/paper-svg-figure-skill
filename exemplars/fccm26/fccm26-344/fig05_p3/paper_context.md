# Paper Context — Figure 5
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 5: HardCilk instantiation for the Fibonacci example (Figure 4). Each task type uses a dedicated scheduler for task load balancing. fib tasks obtain empty sum closures from the sum closure allocator and both task types return arguments via the sum argument notifier. This work redesigns the schedulers and argument notifiers for multi-chip task parallelism.

## Citing Paragraphs in Paper
- **[p.2]** HardCilk [3] implements Cilk-like task parallelism on FPGAs by instantiating a hardware template that combines an architectural description with user-provided PEs written in HLS or RTL. Figure 5 shows a HardCilk instance that implements the Fibonacci example given in Figure 4. HardCilk
- **[p.3]** Fig. 6: HardCilk scheduler. This ﬁgure is a zoomed-in version of the scheduler in Figure 5. The scheduler load balances tasks through a local ring network. The scheduler server extends hardware queue capacity by spilling tasks to off-chip FPGA memory and reﬁlling the queues when utilization drops.
