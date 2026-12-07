# Paper Context — Figure 3
- **Paper**: I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_attenio.pdf`

## Caption
> Figure 3. Two example parallel patterns: Map and Zip.

## Citing Paragraphs in Paper
- **[p.4]** Softmax computation introduces another key bottleneck in long-sequence attention due to its row-wise normaliza- tion and strict data dependencies. Both FlashAttention and FLAT are constrained by these dependencies and thus strug- gle to fully exploit parallelism in softmax operations. An I/O-optimal dataflow must not only minimize I/O operations but also enable parallel patterns within softmax execution. Parallel patterns provide structured abstractions that effec- tively represent a wide range of machine learning compu- tations [20, 54, 55]. As illustrated in Figure 3, identifying and exploiting parallel patterns such as Map and Zip allows softmax to be decomposed into parallel-friendly, pipelinable units, further improving the performance of long-sequence self-attention.
