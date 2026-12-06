# Paper Context — Figure 1
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 1: Example task-parallel execution. Task-level parallelism transforms a control-dominated graph into streaming tasks. We show the process from the example control graph at the top. (a) Accelerator initialization with root. (b) Processing element (PE) 0 generates tasks 1 and 2 to local queue. (c) PE 0 executes task 1; the scheduler moves task 2 into PE 1’s queue, and then PE 1 executes task 2. (d) Queues accumulate ready tasks for the PEs to execute as a continuous stream.

## Citing Paragraphs in Paper
- **[p.1]** Modern computing workloads, ranging from machine learn- ing to graph analytics, demand scalable and efﬁcient execution models that increasingly rely on parallel processing paradigms. Data-level parallelism (DLP) is highly effective for workloads characterized by uniform data operations, such as vectorized computations, but is insufﬁcient for control-intensive or irreg- ular applications. Task-level parallelism (TLP), in contrast, is well suited to control-intensive applications where parallelism emerges dynamically at runtime, as shown in Figure 1; it illustrates how an example execution control graph unfolds into a stream of parallel tasks. TLP is a fundamental parallel paradigm underpinning applications such as graph mining algorithms [1], [2]. While DLP is currently dominated by GPUs, TLP has been demonstrated to map efﬁciently onto FPGAs using sets of optimized processing elements (PEs) that resemble lightweight, application-speciﬁc cores. Prior work has extended TLP support to FPGAs through frameworks such as HardCilk [3] and ParallelXL [4] that provide runtime systems and compilation ﬂows tailored to task concurrency.
