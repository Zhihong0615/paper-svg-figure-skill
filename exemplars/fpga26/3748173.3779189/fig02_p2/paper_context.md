# Paper Context — Figure 2
- **Paper**: 3748173.3779189
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/3748173.3779189.pdf`

## Caption
> Figure 2: Radar chart of advantages of various accelerators.

## Citing Paragraphs in Paper
- **[p.2]** Despite emerging opportunities, most prior work still focuses on architectural prototyping with large, high-end FPGAs rather than deployable solutions, and MoE LLM deployment is yet to be explored. FlightLLM[62] and AccLLM[35] ran LLaMA2-7B on the Alveo U280, while Chen et al.[8] implemented GPT-2-1.5B on the same platform. EdgeLLM[23] deployed ChatGLM-6B on the VCU128, another HBM-equipped FPGA. LoopLynx[67] deployed GPT-2-345M on the U50, ChatOPU[66] ran OPT-1.3B on the U200, and LightMamba[57] and MambaOPU[39] deployed Mamba2-2.7B on the VCK190 and U200. The high cost of these FPGAs hinders prat- ical productization. Recent work on embedded FPGAs aims to lower this barrier: Li et al.[31] deployed LLaMA2-7B on the KV260, and Hummingbird[29] further cut resource use to enable even cheaper platforms. However, both focus only on decode-stage acceleration. TeLLMe[43] introduced prefill acceleration on the KV260 but tar- gets a much smaller BitNet LLM and relies on extreme ternary quantization, which severely limits LLM quality. Xiang et al.[59] achieved high prefill speed but target 0.6B LLM. The hardware cost, LLM quality, prefill and decode speed appear to form an impossible trade-off , where improving any one dimension typically comes at the expense of the others, as shown in Fig.2.
