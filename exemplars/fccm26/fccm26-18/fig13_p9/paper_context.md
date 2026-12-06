# Paper Context — Figure 13
- **Paper**: LUT-LLM: Efficient Language Model Inference with Memory-based Computations on FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-18.pdf`

## Caption
> Fig. 13. Speedup of LUT-LLM over InTAR, Allo, and FlightLLM.

## Citing Paragraphs in Paper
- **[p.9]** 3) Comparison with SoTA FPGA Accelerators: Figure 13 compares the latency of LUT-LLM with InTAR, Allo, and FlightLLM. Overall, LUT-LLM is 5.6× and 1.9× faster than Allo and InTAR. The performance gain arises from improvements in both the prefill and decode stages. In the prefill stage, LUT-LLM leverages on-chip memory access as computation for higher peak TOPs than Allo and InTAR. In the decode stage, LUT-LLM performs computations more efficiently, fully utilizing the available memory bandwidth. Moreover, Allo and InTAR incur additional overhead from dequantization, which requires extra data loading and costly floating-point computations. Compared with FlightLLM, LUT- LLM is 1.6× faster than FlightLLM end-to-end, with larger speedup as sequence length grows.
