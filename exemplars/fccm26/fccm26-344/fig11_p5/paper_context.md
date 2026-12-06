# Paper Context — Figure 11
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 11: Remote notifier server architecture. It filters addresses sent to the argument notifier and checks whether the address of the counter targets the current or a remote FPGA. It forwards the addresses to the correct FPGA and listens for incoming addresses to forward to the local argument notifier server.

## Citing Paragraphs in Paper
- **[p.5]** The internal design of the remote notiﬁer server is shown in Figure 11. The upper bits of the address indicate the index of the FPGA where the counter was allocated. An elastic demux uses the index bits to route the address either to a local argument notiﬁer or to the correct remote FPGA through the
- **[p.5]** Fig. 11: Remote notiﬁer server architecture. It ﬁlters addresses sent to the argument notiﬁer and checks whether the address of the counter targets the current or a remote FPGA. It forwards the addresses to the correct FPGA and listens for incoming addresses to forward to the local argument notiﬁer server.
- **[p.5]** We also developed a generic multi-FPGA HardCilk driver that automatically preallocates and extends these closures on all FPGAs existing in the system. Our approach does not modify the architecture of the single-FPGA closure allocator; however, it serves the construction of the remote notiﬁer server described in Figure 11. The driver allocates closures in each FPGA address space and tags the upper address bits to indicate the owning FPGA. The remote notiﬁer server uses the upper bits to route the closure address to the argument notiﬁer server on the corresponding FPGA to decrement the join counter.
