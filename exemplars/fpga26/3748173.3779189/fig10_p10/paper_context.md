# Paper Context — Figure 10
- **Paper**: 3748173.3779189
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/3748173.3779189.pdf`

## Caption
> Figure 10: Decode and prefill speed comparision with commercial CPU and embedded GPU.

## Citing Paragraphs in Paper
- **[p.9]** 6.4.1 Performance with embedded GPU and CPU. Qwen3-30B-A3B targets personal computers, so we select DDR4-based CPUs and the Jetson AGX Orin as baselines (Fig.10, Table.6). Power consumption is measured with an external power meter. We use llama.cpp[17] framework with the Q4_0_GGUF format on both CPU and GPU. For decode speed, we fix the prefill sequence length at 32 and vary the output length from 32 to 16384. XCZU2CG shows lower speed than XCZU3EG at longer contexts, since it integrates only half as many token processors, limiting its GQA performance. Both platform achieves nearly 2× higher decoding throughput than a DDR4-based CPU under the same bandwidth. Compared to Jetson AGX Orin, we sustain over half its decoding speed while using only 17% of its bandwidth, achieving 7× higher token-per-dollar efficiency and
