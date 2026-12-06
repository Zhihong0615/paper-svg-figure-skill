# Paper Context — Figure 10
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 10: Remote notifier server, dark blue region, inside the HardCilk argument notifier.

## Citing Paragraphs in Paper
- **[p.5]** Fig. 10: Remote notiﬁer server, dark blue region, inside the HardCilk argument notiﬁer.
- **[p.5]** To implement this strategy, we develop the remote notiﬁer server and integrate it into the argument notiﬁer of the single- FPGA system, as shown in Figure 10. The remote notiﬁer server is responsible for correctly delivering the address of the join counter to the FPGA at which the address was allocated. This new server is connected as a ﬁlter between the Argument Notiﬁer Network and the argument notiﬁer server. It allows addresses targeting closures residing on the local FPGA to pass to the local argument notiﬁer server while forwarding addresses residing on remote FPGAs to the correct node.
