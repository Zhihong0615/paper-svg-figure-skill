# Paper Context — Figure 5
- **Paper**: HAP: Efficient Quantization Harnessing Adaptive Precision for DNN Hardware Acceleration
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_hap.pdf`

## Caption
> Figure 5: HAP architecture overview.

## Citing Paragraphs in Paper
- **[p.4]** Fig. 5 illustrates the overall architecture of the HAP accelerator, which includes a processing array, a reorder engine (RE), SRAM buffers, and a controller. The RE is the key module of HAP, which schedules the permutations in ORD. As described in Section 3.2, it seeks to reorder the activation groups within each submatrix, such that the 𝐿precisions in each iteration are matched as closely as pos- sible. To achieve this, each submatrix is equipped with a cache-like register page consisting of 𝑅entries, where an entry contains a valid tag, a precision tag, and the addresses of the corresponding weight rows and activation columns. Once the dispatcher detects a match (or an exception), it returns the permuted addresses and precisions. The array then retrieves the data from SRAMs for execution. The register pages, dispatcher, and array work in a pipelined fashion, ensuring continuous computing iterations.
