# Paper Context — Figure 10
- **Paper**: TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-20.pdf`

## Caption
> Figure 10: TeLLMe LLM Inference Performance

## Citing Paragraphs in Paper
- **[p.9]** Fig. 10 presents the performance characteristics of our TeLLMe ac- celerator across ten different [prompt, generation] configurations. The results demonstrate a clear inverse relationship between se- quence length and performance metrics. Our design achieves up to 25 tokens/s throughput with great real word prefill latency. Notably, configurations with prompt lengths less than 256 tokens achieve decoding throughput above 16 tokens/s and prefill latency below 2.25s, demonstrating TeLLMe’s performance under limited resource & power budget. These results also suggest that practical FPGA deployments should target moderate sequence lengths to balance latency requirements with inference throughput, achieving optimal efficiency ratios exceeding 20 tokens/s per prefill second for configurations [64,128] through [128,256].
