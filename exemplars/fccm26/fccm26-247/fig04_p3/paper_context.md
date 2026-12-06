# Paper Context — Figure 4
- **Paper**: TransDot: An Area-efficient Reconfigurable Floating-Point Unit for Trans-Precision Dot-Product Accumulation with Emerging AI Formats
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-247.pdf`

## Caption
> Fig. 4: Reconfigurable barrel shifter architecture. Blue regions indi- cate additional hardware enabling two half-width modes, while red regions show further extensions supporting four quarter-width modes. sh: shift amount signals; In quarter mode, mode[1:0]=2’b11; in half mode, mode[1:0]=2’b10

## Citing Paragraphs in Paper
- **[p.3]** Fig. 4 illustrates the microarchitecture of the proposed reconfigurable barrel shifter using an 8-bit example for clarity. The area overhead of supporting multiple modes can be esti- mated by the additional multiplexers required. A conventional n-bit barrel shifter consists of log2(n) stages, each containing n 2:1 multiplexers, for a total of n log2(n) multiplexers.
