# Paper Context — Figure 11
- **Paper**: Pimba: A Processing-in-Memory Acceleration for Post-Transformer Large Language Model Serving
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_pimba.pdf`

## Caption
> Figure 11: P!"#$ command scheduling. For simplicity, we align C/A bus, data bus, and PIM.

## Citing Paragraphs in Paper
- **[p.9]** Command scheduling. Transferring operands and retrieving re- sults introduce signi"cant overhead, even with operand reuse. To reduce this overhead, P!"#$ overlaps data transfer between the host and P!"#$ during activation and precharge, minimizing this overhead, as depicted in Figure 11. Speci"cally, the REG_WRITE command is inserted into the idle time between ACT4 commands due to the 𝑍𝑆𝑇𝑈timing constraint. Similarly, PRECHARGES takes 𝑍𝑌𝑍time to complete, during which RESULT_READ is overlapped to reduce the overhead caused by data transmission.
