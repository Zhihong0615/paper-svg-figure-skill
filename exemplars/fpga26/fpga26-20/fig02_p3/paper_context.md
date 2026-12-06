# Paper Context — Figure 2
- **Paper**: TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-20.pdf`

## Caption
> Figure 2: System Architecture of TeLLMe

## Citing Paragraphs in Paper
- **[p.3]** The overall Bitnet model architecture is depicted in Fig. 1, com- prising attention computation, linear projections with quantization and dequantization, rotary position embedding (RoPE), RMSNorm, absolute maximum (ABSMAX) quantization, and SwiGLU modules. During the prefill phase, the KV projections are stored in the KV cache, whereas in the decoding phase, the cached KV values are loaded for attention computation. As illustrated in Fig. 2, the accel- erator architecture comprises the following key modules to address the challenges: (1) a TLMM engine that handles both decoding and prefill passes, integrated with element-wise operations and quantization, referred to as the TLMM-FUSE unit to address ❶, ❷; (2) an on-chip weight buffer management unit (WBMU) that handles the off-chip DDR weight data transfer and accessing of the URAM weight buffer to address ❶; (3) a reversed-reordered prefill
- **[p.7]** 3.4.3 Off-chip DDR Weight Transfer. As illustrated in Fig. 5, the WBMU connects to the DDR memory system via three high per- formance (HP) ports: HP0, HP1, and HP3. The AXI interface for these ports is configured with a 256-bit data width, a burst size of 16, and an outstanding transaction limit of 16, following the guidelines in [30]. During weight loading, the three HP ports trans- mit data in parallel, as each is connected to an independent DDR Quality of Service (QoS) channel as shown in Fig. 2. This paral- lelism results in a combined bandwidth of 768 bits per AXI access cycle. As shown in Fig. 5(b), each 768-bit transfer is structured to carry ⌈(768 −16)/(𝑇× 𝐵)⌉widx and one FP16 RMSNorm weight. In our design, with parameters 𝑇= 28 and 𝐵= 5, a single pipelined burst request can convey up to five weight index vectors and one RMSNorm weight in one transfer out of 16 burst AXI data.
