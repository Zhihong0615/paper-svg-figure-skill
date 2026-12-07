# Paper Context — Figure 1
- **Paper**: SPIMOE: Exploiting Hybrid Sparsity for Reasoning MoE Inference on Heterogeneous PIM Architectures
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_spimoe.pdf`

## Caption
> Figure 1: Model structure of MoE transformer.

## Citing Paragraphs in Paper
- **[p.2]** MoE has emerged as a representative sparse scaling architecture in modern LLMs [5, 6, 22]. As illustrated in Fig. 1, each MoE layer comprises a router and multiple expert FFNs. A lightweight router selects the top-k experts for each token, and only the corresponding expert FFNs are executed. This token-wise sparse activation mech- anism improves model scalability, but it also makes expert compu- tation highly dependent on routing decisions. As LLM applications increasingly shift from short-response generation to long-chain reasoning, such routing-dependent execution exhibits substantially different runtime characteristics.
