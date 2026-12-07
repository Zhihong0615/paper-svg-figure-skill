# Paper Context — Figure 4
- **Paper**: Configurable DSP-Based CAM Architecture for Data-Intensive Applications on FPGAs
- **Venue**: dac 2025
- **PDF**: `pdf/dac/dac25_cam.pdf`

## Caption
> Fig. 4: Architecture of DSP-based CAM unit.

## Citing Paragraphs in Paper
- **[p.3]** The CAM unit consists of multiple CAM blocks, supplemented by additional control and routing logic to facilitate multi-query opera- tions. As illustrated in Figure 4, the overarching microarchitecture includes a Routing Compute module and a Post-Router module, alongside multiple CAM blocks. These components are encapsulated by input and output interfaces that communicate with the user kernel.
- **[p.4]** 4) Example: Consider the conﬁguration shown in Figure 4, where each CAM group consists of two blocks. During the update process, each incoming data packet is duplicated across all M = Ntotal/2 groups and written sequentially: data is ﬁrst stored in the ﬁrst block of each group, and upon reaching capacity, subsequent entries are directed to the second block following a round-robin schedule. In the search phase, the CAM unit supports up to M concurrent search keys, each routed to a distinct CAM group. Within each group, the key is broadcast to both blocks, enabling parallel comparison and efﬁcient multi-query processing.
