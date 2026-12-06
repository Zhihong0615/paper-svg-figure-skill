# Paper Context — Figure 7
- **Paper**: TeLLMe: An Efficient End-to-End Ternary LLM Prefill and Decode Accelerator with Table-Lookup Matmul on Edge FPGAs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-20.pdf`

## Caption
> Figure 7: Design of Fused Attention at Iteration Step 4 (𝑁PE = 4)

## Citing Paragraphs in Paper
- **[p.7]** Regarding detailed schedule, instead of starting from the first token q1, our schedule begins from q𝑁−1. Specifically, the level of parallelism is set to 𝑁pe. The factor 𝑁pe also implies that the PE buffer can store 𝑁pe tokens of q𝑖. In each iteration, one q𝑖token is loaded onto the buffer of PEs with unicast (with the first batch loading q𝑁to q𝑁−3). Simultaneously, the corresponding k𝑗and v𝑗 tokens are loaded to PEs in multicast. After all 𝑁k𝑗and v𝑗tokens have been loaded and the fused-kernel computation is completed, the next iteration will evict 𝑁pe k𝑗and v𝑗tokens, starting from k𝑁−3 and v𝑁−3, to avoid redundant computations arising from the causal attention mask. Once all computation with regard to the loaded qs is completed, the o(𝑖)/ℓ(𝑖),𝑖= 𝑁to 𝑁−3 for all heads are pushed to the as consecutive heads consist the hidden dimension. The microarchitecture state at step 4 is depicted in Fig. 7. Each PE is divided into a head-wise multiplication and accumulation (MAC) unit, a rescale and accumulation unit for the output vector and denominator factor, and a final division and output unit.
