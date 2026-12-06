# Paper Context — Figure 2
- **Paper**: HACE: HLS-Tool-Agnostic CDFG Extraction from RTL Designs
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-10.pdf`

## Caption
> Figure 2: HACE’s steps from HLS-produced RTL netlist to the CDFG of the originating code for the example C code from Section 3. HACE starts from an AST (a) and transforms it into an Assignment Graph (AG) (b) using an external parser. HACE elaborates the AG to separate the data and control subgraph; dotted red arrows represent the control interaction (i.e., conditions) between the two subgraphs. Then, HACE reconstructs the FSM-Datapath Graph in (c), and associates each node with the corresponding state. In (d), HACE merges the memory nodes and, in (e), it extracts the CFG. In (f), it instantiates phi nodes and separates all the datapath nodes into BBs. The final step generates branches for each BB and connects them with the corresponding condition, resulting in a complete CDFG corresponding to that of the original C code.

## Citing Paragraphs in Paper
- **[p.3]** where A is an input array. Figure 2 depicts HACE’s steps to extract the CDFG of this program from its HLS-produced RTL.
