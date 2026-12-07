# Paper Context — Figure 6
- **Paper**: Towards Compute-Aware In-Switch Computing for LLMs Tensor-Parallelism on Multi-GPU Systems
- **Venue**: hpca 2026
- **PDF**: `pdf/hpca/hpca26_cais.pdf`

## Caption
> Fig. 6: In-switch Micro-Functions Workflow.

## Citing Paragraphs in Paper
- **[p.6]** 3) In-Switch Micro-Functions for Load and Reduction: With the ISA and switch microarchitecture extensions, CAIS perform request merging with two micro-functions that handle load and reduction requests inside the NVSwitch. These micro-functions extend the existing NVLS pipeline by per- forming dynamic request detection, caching, and response generation in-flight, thereby reducing redundant traffic and avoiding unnecessary synchronization. Fig. 6 illustrates the flow of the two micro-functions.
- **[p.6]** Micro-Function 2: Reduction Request Merging. Reduc- tion request merging eliminates redundant reduction requests. Similar to load request merging, for red.cais, multiple contributions to the same address are accumulated directly within the switch. Once all expected requests are received, the sum is written to the destination memory, avoiding duplicate transmissions. The white blocks in Figure 6 indicate datapaths reused from NVLS.
