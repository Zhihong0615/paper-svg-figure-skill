# Paper Context — Figure 6
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 6: HardCilk scheduler. This figure is a zoomed-in version of the scheduler in Figure 5. The scheduler load balances tasks through a local ring network. The scheduler server extends hardware queue capacity by spilling tasks to off-chip FPGA memory and refilling the queues when utilization drops.

## Citing Paragraphs in Paper
- **[p.3]** First, the scheduler, shown in Figure 6, provides an interface for the PEs to create new tasks or fetch tasks for execution. It manages a number of hardware task queues where each PE has its local task queue. A task-stealing approach is used to load-balance the tasks among the available PEs. The scheduler overcomes the limited size of the hardware task queues by maintaining virtual task queues in main memory, which are used in case of hardware queues overﬂow.
- **[p.3]** This section describes how to extend variations of the HardCilk scheduler to execute on multiple FPGAs by connect- ing the HardCilk building blocks described in Section II-B. HardCilk has three main component types; each subsection describes the required multi-FPGA extension. Section III-A describes how to expand the scheduler network, Figure 6, across multiple FPGAs while maintaining task load balance. Section III-B handles argument notiﬁcation across FPGAs and how to maintain join counter atomicity while tasks migrate across FPGAs. Section III-C explains why the closure allocator does not need multi-FPGA extensions; however, it needs speciﬁc host initialization for the HardCilk system to function correctly. Finally, Section III-D describes how we integrate closure data writes in the multi-FPGA system.
- **[p.3]** The remote task server is designed as a natural extension to the single-FPGA architecture. Figure 8 shows its placement with respect to the HardCilk scheduler. Comparing Figure 8 to Figure 6, the remote task server acts as an additional unit connected to the single-FPGA scheduler network. This unit is primarily driven by the steal/serve signal from a modiﬁed scheduler server and uses AXI4 Stream ports to connect to the network. AXI4 Stream matches existing networking technologies like the AlveoLink IP, in Figure 7.
