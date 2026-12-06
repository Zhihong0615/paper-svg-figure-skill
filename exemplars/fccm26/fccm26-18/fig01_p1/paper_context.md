# Paper Context — Figure 1
- **Paper**: LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-18.pdf`

## Caption
> Fig. 1. Motivations and challenges of memory-based computation for LLM inference on FPGA, with the corresponding solutions as the technical contri- butions in LUT-LLM.

## Citing Paragraphs in Paper
- **[p.1]** When competing with GPUs, the major challenge is that FPGAs often have fewer computational resources than GPU [16]–[19]. This leads to slow input processing and under- utilized memory bandwidth when FPGAs spend more time on computation than on memory access. However, FPGAs typically provide larger amounts of distributed on-chip mem- ory units: the AMD V80 (7nm) [18] integrates 14.9× more on-chip memory units with a 2.5× larger capacity than the NVIDIA A100 (7nm) [19]. Therefore, shifting the computa- tional paradigm to memory-based computations is promis- ing. Prior memory-based accelerators [20]–[23] show the efficiency on neural networks within 10M parameters, but face two challenges when deploying language models (Figure 1):
