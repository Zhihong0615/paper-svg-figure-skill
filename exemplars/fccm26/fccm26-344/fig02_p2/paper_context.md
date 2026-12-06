# Paper Context — Figure 2
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 2: Multi-FPGA support for Cilk-like task parallel acceler- ators. The core concept is single-chip schedulers are connected via a high-bandwidth network, constructing a multi-FPGA scheduler. A new latency-insensitive region, across FPGAs, exploits bandwidth to hide the higher connection latency.

## Citing Paragraphs in Paper
- **[p.2]** Unlike traditional circuit partitioning approaches, hardware TLP maps naturally onto multi-FPGA systems due to the in- herent independence of tasks and their loose coupling require- ments. This model offers a scalable and modular abstraction for distributing parallel workloads, as it avoids centralized coordination and favors composability. Figure 2 illustrates the core concept: TLP systems on FPGAs balance tasks across PEs in what is effectively a latency insensitive, application agnostic network. Extending this model to multiple FPGAs preserves the same conceptual structure as single-chip systems, enabling a natural scaling path. While the approach generalizes across TLP applications and arbitrary-scale deployments, its practical deployment remains challenging due to differences between intra- and inter-FPGA communication networks. In this paper, we propose NetCilk, an architecture that efﬁciently extends TLP schedulers to multi-FPGAs.
