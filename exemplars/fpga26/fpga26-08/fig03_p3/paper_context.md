# Paper Context — Figure 3
- **Paper**: Out with LSQs: Custom Circuits for Memory Access Reordering in Dynamic HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-08.pdf`

## Caption
> Figure 3: Dataflow Components. They steer data in accor- dance with control-flow decisions. INIT is a transparent buffer initialized with a particular token.

## Citing Paragraphs in Paper
- **[p.3]** The first step in the generation of a dataflow circuit from a software program is the translation of operations into dataflow components and the connection of components corresponding to data-dependent operations through handshake channels. Following this, the control flow of the program is implemented in the circuit using one or more steering components to manage the possibly conditional transfer of tokens from its sender to its recipients. These components are depicted in Figure 3. A Mux has two data inputs (𝑇 and 𝐹), a condition input (cond), and one data output: it sends the 𝑇-input token to the output if the condition token has value true
