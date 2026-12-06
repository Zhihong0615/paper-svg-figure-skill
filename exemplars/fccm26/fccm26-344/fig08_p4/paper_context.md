# Paper Context — Figure 8
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 8: Remote task server. It connects the schedulers of HardCilk, load balancing tasks among connected FPGAs. It uses information from the local scheduler server to decide task movement direction. When the local scheduler has a surplus of tasks, the server listens for task requests. Conversely, when local queues are near depletion, it gets tasks from remote schedulers.

## Citing Paragraphs in Paper
- **[p.3]** The remote task server is designed as a natural extension to the single-FPGA architecture. Figure 8 shows its placement with respect to the HardCilk scheduler. Comparing Figure 8 to Figure 6, the remote task server acts as an additional unit connected to the single-FPGA scheduler network. This unit is primarily driven by the steal/serve signal from a modiﬁed scheduler server and uses AXI4 Stream ports to connect to the network. AXI4 Stream matches existing networking technologies like the AlveoLink IP, in Figure 7.
