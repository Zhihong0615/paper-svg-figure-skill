# Paper Context — Figure 10
- **Paper**: L²C²: Enhancing Large-scale Chiplets for Agent Long-Context LLM Inference with Sparse and Distributed Attention
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_l2c2.pdf`

## Caption
> Figure 10: Dynamic KV cache balancing methods.

## Citing Paragraphs in Paper
- **[p.6]** Fig. 10(a) shows the basic balancing approach, which triggers a moderate-sized KV block migration at fixed intervals of decod- ing iterations: an OLC sends hot blocks with data volume 𝐷𝑚to a ULC, which reciprocates cold blocks also with 𝐷𝑚volume back to OLC. The basic balancing suffers from two drawbacks. First, no- table migration overhead is introduced. Second, balancing at fixed intervals often lags behind hot KV variations. The SpAt focus shifts unpredictably, making it difficult to determine an ideal interval. We identify three optimization opportunities. First, the top blocks in HBT have high probabilities of being activated in SpAt. By limiting migration to blocks already fetched in SpAt, the additional read volume of the OLC can be avoided. Second, reciprocation—intended to keep uniform memory occupancy—is unnecessary. By limiting 𝐷𝑚to a minimal size, the influence on memory occupancy can be negligible. Moreover, in long-term inference, the shifting roles of chiplets as OLC or ULC ensure that migration-induced occupancy variation does not accumulate over time. Third, ULC has idle time in SpAt without any memory read/write, which is under-utilized.
- **[p.6]** To minimize migration overhead, we implement the latency- hidden migration as shown in Fig. 10(b). Migration is moved from the intervals between iterations and fused with SpAt within each iteration. Upon fetching the activated blocks during SpAt, the OLC filters blocks with total volume 𝐷𝑚based on the HBT counter for migration, and releases the memory space of the migrated blocks. After receiving the blocks, ULC buffers them on- chip without any reciprocation to OLC. Since the ULC completes SpAt earlier due to fewer memory accesses, its idling provides a time window to write hot blocks from buffer to memory. Migration latency is hidden within the SpAt provided that:
