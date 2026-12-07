# Paper Context — Figure 6
- **Paper**: I/O Analysis is All You Need: An I/O Analysis for Long-Sequence Attention
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_attenio.pdf`

## Caption
> Figure 6. Overview of AttenIO.

## Citing Paragraphs in Paper
- **[p.8]** Figure 6 presents an overview of AttenIO, an I/O-driven ac- celerator designed for the exact self-attention mechanism on long input sequences. The key components of AttenIO include a controller, a PE array, an EXP unit, a KV buffer, and an on-chip cache. The controller implements the I/O-optimal dataflow to minimize I/O operations between off-chip mem- ory and the on-chip cache. It also coordinates the execution of computations and data movement to enable three levels of fine-grained communication-computation overlapping during self-attention with online softmax. The KV buffer alternately stores one block of 𝐾and 𝑉, increasing opportu- nities for overlap between computation and data movement. The PE array supports both matrix processing and the gen- eral arithmetic operations required by softmax. The EXP unit consists of multiple exponential modules [44, 72, 75] that compute the exponentials involved in the softmax func- tion. Moreover, the PE array and EXP unit work together to support parallel patterns in a pipelined fashion, enabling efficient softmax execution. Together, these components en- able reduced I/O operations, fine-grained communication- computation overlapping, and parallel softmax execution.
