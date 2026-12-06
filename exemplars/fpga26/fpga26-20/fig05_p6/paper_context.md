# Paper Context — Figure 5
- **Paper**: TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-20.pdf`

## Caption
> Figure 5: The WBMU and AXI data packing strategy. The green arrows denote the connection to the weight access, and the yellow arrows are connected to the weight load module.

## Citing Paragraphs in Paper
- **[p.7]** 3.4.3 Off-chip DDR Weight Transfer. As illustrated in Fig. 5, the WBMU connects to the DDR memory system via three high per- formance (HP) ports: HP0, HP1, and HP3. The AXI interface for these ports is configured with a 256-bit data width, a burst size of 16, and an outstanding transaction limit of 16, following the guidelines in [30]. During weight loading, the three HP ports trans- mit data in parallel, as each is connected to an independent DDR Quality of Service (QoS) channel as shown in Fig. 2. This paral- lelism results in a combined bandwidth of 768 bits per AXI access cycle. As shown in Fig. 5(b), each 768-bit transfer is structured to carry ⌈(768 −16)/(𝑇× 𝐵)⌉widx and one FP16 RMSNorm weight. In our design, with parameters 𝑇= 28 and 𝐵= 5, a single pipelined burst request can convey up to five weight index vectors and one RMSNorm weight in one transfer out of 16 burst AXI data.
