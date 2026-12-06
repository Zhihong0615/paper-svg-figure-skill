# Paper Context — Figure 13
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 13: Detailed effect of the tasks stolen across FPGAs per request. Within a wide range of values, the parameter leads to acceptable efficiencies for the scheduler.

## Citing Paragraphs in Paper
- **[p.6]** Figure 13 illustrates the impact of the stealing policy parameter (stolen tasks per request) on efﬁciency. It focuses on Benchmark 1 running on eight FPGAs with a task latency of 16, one of the conﬁgurations most sensitive and least favourable to load balancing. Beyond 128 tasks, efﬁciency declines as excessive stealing induces oscillatory task migra- tion between FPGAs. While the parameter has a nonnegligible effect, the scheduler performs efﬁciently across a broad range of values.
