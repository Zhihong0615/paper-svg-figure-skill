# Paper Context — Figure 5
- **Paper**: Towards Compute-Aware In-Switch Computing for LLMs Tensor-Parallelism on Multi-GPU Systems
- **Venue**: hpca 2026
- **PDF**: `pdf/hpca/hpca26_cais.pdf`

## Caption
> Fig. 5: Switch Micro-architecture for CAIS.

## Citing Paragraphs in Paper
- **[p.5]** 2) Switch Micro-architecture for Request Merging: To sup- port CAIS instructions, we enhance NVSwitch datapath with a dedicated merge unit (Fig. 5), mainly consisting of two tables: 1) CAM Lookup Table matches incoming requests based on memory address and type (load or reduction). On a match, re- quest is merged into an existing session; otherwise, a new entry is created. 2) Merging Table maintains partial results for each session, including cached data for loads or accumulated sums
