# Paper Context — Figure 4
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 4: Fibonacci in task-level parallelism with explicit con- tinuations. This is more suited for hardware as each function executes till termination and no context switching is needed.

## Citing Paragraphs in Paper
- **[p.2]** Cilk supports an explicit continuation-passing style that avoids blocking and context storage, shown in Figure 4. Dependencies are made explicit via spawn_next and values are returned through send_argument. Each task runs to com- pletion and terminates, which ﬁts FPGA execution well and enables lightweight PEs written in HLS/RTL. Accordingly, frameworks such as ParallelXL [4] and HardCilk [3] adopt this explicit formulation.
- **[p.2]** HardCilk [3] implements Cilk-like task parallelism on FPGAs by instantiating a hardware template that combines an architectural description with user-provided PEs written in HLS or RTL. Figure 5 shows a HardCilk instance that implements the Fibonacci example given in Figure 4. HardCilk
- **[p.3]** Fig. 5: HardCilk instantiation for the Fibonacci example (Figure 4). Each task type uses a dedicated scheduler for task load balancing. ﬁb tasks obtain empty sum closures from the sum closure allocator and both task types return arguments via the sum argument notiﬁer. This work redesigns the schedulers and argument notiﬁers for multi-chip task parallelism.
