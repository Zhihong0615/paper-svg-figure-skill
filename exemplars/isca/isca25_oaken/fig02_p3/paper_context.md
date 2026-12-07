# Paper Context — Figure 2
- **Paper**: Oaken: Fast and Efficient LLM Serving with Online-Offline Hybrid KV Cache Quantization
- **Venue**: isca 2025
- **PDF**: `pdf/isca/isca25_oaken.pdf`

## Caption
> Figure 2: (a) Structure of LLM inference and decoder layer during the prefill and generation phases. (b) Operations in the multi-head attention layer, including activation-weight and activation-activation operations, during the generation phase of batched inference for three requests.

## Citing Paragraphs in Paper
- **[p.3]** As illustrated in Figure 2(a), inference of large language model is mainly divided into two phases: the prefill phase and the generation phase [4, 8, 25, 66, 84]. The prefill phase takes input tokens and passes them through decoder layers to generate a single output token. In the generation phase, the token generated in the previ- ous iteration is used to produce the next token. This process is autoregressive, with each iteration generating one token.
- **[p.3]** LLMs typically consist of multiple decoder layers, with multi- head attention being one of the key operations. As visualized in Figure 2(b), the multi-head attention begins with generating the query, key, and value activations. The key and value are buffered in the on-chip memory for subsequent operations and are also stored as KV cache in the off-chip memory for future iterations. The query is then multiplied with the transposed key, which is directly fetched from the on-chip memory during the prefill phase, while it is loaded from the off-chip KV cache during the generation phase. Similarly, subsequent computation using the value requires access to either on-chip memory or the KV cache in the same manner as the key.
- **[p.3]** Figure 2(b) depicts the two types of operations that comprises the multi-head attention layer. In activation-weight operations, includ- ing Generate QKV and Projection, the activations of the requests share the same weights. This enables on-chip data reuse, reduc- ing memory access and execution time. However, in activation- activation operations, where the query is multiplied by the trans- posed key or the score is multiplied by the value, each request requires distinct keys or values, making batched processing chal- lenging. As a result, batching fails to reduce memory accesses in this case, providing no performance benefits in terms of latency.
