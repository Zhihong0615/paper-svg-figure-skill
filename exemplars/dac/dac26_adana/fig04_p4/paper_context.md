# Paper Context — Figure 4
- **Paper**: Adana: Accelerating Large Language Models via Adaptive Nonuniform Asymmetric Quantization
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_adana.pdf`

## Caption
> Figure 4: Overview of the Adana accelerator, consisting of on-chip SRAM buffers, an MM engine, and a QUANT engine.

## Citing Paragraphs in Paper
- **[p.4]** Accelerator and Dataflow. To accelerate the matrix multiplication (MM) under low-bit group-wise quantization in LLM inference, we propose the Adana microarchitecture incorporating a scalable accelerator and an optimized dataflow. As shown in Figure 4, the Adana accelerator consists of an MM engine and a QUANT engine, together with on-chip SRAM buffers. The unquantized activations are first processed by the QUANT engine and converted into low-bit Adana values. Once all inputs are quantized, the left-hand-side matrix is loaded into the MM engine. After passing through a column of decoders (DEC), the data are distributed across tiles and stored within the processing element (PE) arrays. Each tile contains 16 PE columns, matching the minimum group size of 16, and all PEs in a row within a tile store the decoded Adana values belonging to the same quantization group. The right-hand-side matrix is then streamed from the top of the MM engine. After decoding, the data are sent to the PE arrays and then multiplied row-by-row with the locally stored values. Within each tile, the 16 multipliers in every row
