# Paper Context — Figure 3
- **Paper**: TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-20.pdf`

## Caption
> Figure 3: High Level Dataflow of TLMM (𝐺= 3,𝑇= 3,𝑄= 3)

## Citing Paragraphs in Paper
- **[p.4]** 3.2.1 TLMM Engine Design. The TLMM method, illustrated in Fig. 3, consists of two main stages: offline weight preprocessing and online matrix multiplication. In the offline stage, the ternary weight matrix W ∈{−1, 0, 1}𝑛×𝑘is partitioned into groups of size 𝐺, which are then encoded into compact indices. This encoding yields 𝑁TB = 3𝐺unique combinations per group, requiring an index bitwidth of 𝐵idx = ⌈log2(3𝐺)⌉bits.
- **[p.4]** 𝑛 𝑇×𝐺×𝑘. Regarding the scheduling in Fig. 3 with 𝐺= 4, 𝑇= 3, and 𝑄= 3 and the detailed architecture in Fig. 4a, the innermost loop first performs vector operations to establish the𝑇TL tables through the precompute tree in parallel, based on the first unpacked𝑇×𝐺entries of the A matrix from the stream FIFO channel. Then, leveraging the multiple reading traits of multiple independent partitioned URAM blocks (array partition strategy and parameter will be detailed in the 3.4), 𝑄widx ∈Widx index vectors are processed in parallel for TL table addressing, returning 𝑄×𝑇outcomes. The corresponding TL table return values are then accumulated in INT32 into an output buffer of size 𝑘. The 𝑘index vectors on each row of𝑊are traversed in steps of 𝑄. The TL table addressing and accumulation process can be fully pipelined with an interval of one cycle, as there are no
