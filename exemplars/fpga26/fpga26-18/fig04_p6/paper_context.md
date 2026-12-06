# Paper Context — Figure 4
- **Paper**: SORCERI: Streaming Overlay Acceleration for Highly Contracted Electron Repulsion Integral Computations in Quantum Chemistry
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-18.pdf`

## Caption
> Figure 4: Rys polynomial calculation unit flexible architec- ture diagram.

## Citing Paragraphs in Paper
- **[p.6]** The Rys calculation unit views the roots and weights computa- tion as follows. It extracts all Horner polynomial patterns from the calculations and stores all the coefficients in a single large array. It then separates out the calculation into 3 distinct phases as shown in Fig. 4: 1) pre-calculation, 2) Horner polynomial calculation, and 3) post-calculation. This separation is possible because in the Rys polynomial calculation algorithm, no inputs to a Horner polynomial expansion ever depend on another Horner polynomial expansion. The pre-calculation phase takes the input, 𝑥, and based on its value, identifies which Horner polynomials should be solved. It also cal- culates the inputs to the polynomials which can vary. It then sends the inputs, along the indices of the coefficients for the Horner poly- nomials down to a set of streams. Each stream is connected to a Horner polynomial calculation unit which is fully unrolled and pipelined to compute a high-degree Horner polynomial with II=1. The last stage collects the results from the Horner calculation units, and proceeds with the remaining calculations. Both the pre- and post-calculation stages are tuned to minimize inefficient operations such as divisions, exponentials, and square roots.
