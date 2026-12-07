# Paper Context — Figure 10
- **Paper**: Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_pimba.pdf`

## Caption
> Figure 10: (a) KV cache data layout and (b) attention mode data#ow. M denotes a multipler, A an adder, and D a dot product unit.

## Citing Paragraphs in Paper
- **[p.8]** Having described how P!"#$ accelerates state update operations, we now describe its support for attention operations. Notably, P!"#$ reuses its existing logic to e$ciently execute attention opera- tions without requiring dedicated hardware extensions. Figure 10(a) illustrates the layout of the key-value (KV) cache for attention in P!"#$. Similar to the state update data layout, we partition each KV cache along the 𝑐𝑉𝑕𝐿𝑂𝑃𝑄dimension into sub-chunks sized to match the DRAM column width. These sub-chunks are then grouped into chunks and mapped contiguously within DRAM rows, preserving spatial locality and reducing access overhead.
- **[p.8]** The attention computation in P!"#$ proceeds in two phases: score and attend. In the score phase, P!"#$ performs dot products between the query vector and key vectors using its in-pipeline dot product unit as shown in the score data#ow of Figure 10(b). The intermediate results are sent to the GPU, where they are accumu- lated and passed through a softmax function to produce normalized attention scores. In the attend phase, P!"#$ multiplies each atten- tion score with its corresponding value vector and accumulates the results. This phase utilizes P!"#$’s multiplier and adder units, as shown in the attend data#ow of Figure 10(b). By leveraging a shared microarchitectural substrate, P!"#$ achieves e$cient sup- port for both state update and attention operations, demonstrating the versatility of its PIM-based execution model.
