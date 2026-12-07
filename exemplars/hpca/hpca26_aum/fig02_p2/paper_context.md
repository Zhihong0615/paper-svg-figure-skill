# Paper Context — Figure 2
- **Paper**: AUM: Unleashing the Efficiency Potential of Shared Processors with Accelerator Units for LLM Serving
- **Venue**: hpca 2026
- **PDF**: `pdf/hpca/hpca26_aum.pdf`

## Caption
> Fig. 2: The block diagram of modern CPU with accelerator units and the implementation of typical AMX.

## Citing Paragraphs in Paper
- **[p.2]** To improve the performance of artificial intelligence (AI) applications on CPU platforms, hardware vendors have in- tegrated specialized functional units into recent processors, such as Intel Advanced Matrix Extensions (AMX) [59], ARM Scalable Matrix Extensions (SME) [5], and RISC-V M-extension [2]. They follow the Single-Instruction-Multiple- Data (SIMD) paradigm to accelerate operations like matrix multiplication. Different from dedicated accelerators (e.g., Data Streaming Accelerator, DSA [40]) outside the CPU pipeline, these accelerator units (AU) on every physical core share the instruction flow, microarchitectural resources, and data access path with normal functional units [24]. The layout of modern processors containing Intel AMX and AVX units is shown in Figure 2, which are the targeted AU in this paper with relatively mature software support. Every AMX unit contains an array of eight 2-dimensional registers (TILECFG) with the size of 1KB and a matrix multiply accelerator (TMUL) that performs 1024 ops per cycle with BF16 precision [25]. The matrix multiplications via TMUL compute C[M][N]+ = A[M][K] ∗B[K][N] with M ≤16 and N ≤64. AMX is introduced from SPR [59] with BF16 precision and the following generations add support for more data types like FP16 in GNR [28] and FP8 in DMR [31].
