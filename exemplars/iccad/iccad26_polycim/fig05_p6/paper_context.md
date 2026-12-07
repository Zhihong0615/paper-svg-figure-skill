# Paper Context — Figure 5
- **Paper**: PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_polycim.pdf`

## Caption
> Figure 5: Example of computation mapping.

## Citing Paragraphs in Paper
- **[p.6]** After exposing data reuse along iteration space bases, PolyCIM must map the transformed computation onto the CIM architecture while respecting both the rigid constraints within each macro and the flexible parallelization opportunities across multiple macros. Following affine scheduling, each iteration axis is labeled by the operand whose reuse it carries. An input-reuse axis has its basis in B𝐼, so that iterations along it access the same input element. Output-reuse and weight-reuse axes are defined analogously via B𝑂 and B𝑊, while an axis whose basis lies in none of these sets is a non-reuse axis that iterates over distinct elements of every operand. PolyCIM employs a hierarchical mapping strategy that first coa- lesces scattered reuse dimensions into unified axes matching macro structure, tiles them to fit physical macro dimensions, and finally distributes the remaining iterations across multiple macros to fur- ther exploit available parallelism. Fig. 5 illustrates the macro-level mapping process, showing how a transformed Conv1D operator maps to CIM macros through coalescing, tiling, and binding.
- **[p.6]** For the example in Fig. 5(b), axes 𝑖and 𝑗𝑖are coalesced into 𝑞for input reuse, while 𝑝requires no coalescing as it already forms a single output-reuse axis.
- **[p.6]** where (𝑟𝑖,𝑐𝑖) = (𝑟mod 𝑅,𝑐mod 𝐶) map directly to macro rows and columns, while (𝑟𝑜,𝑐𝑜) = (⌊𝑟/𝑅⌋, ⌊𝑐/𝐶⌋) form outer loops over macro-sized computation blocks. Fig. 5(c)-(d) shows the final map- ping for our Conv1D example, with 𝑝𝑖and 𝑞𝑖bound to 𝑟𝑖and 𝑐𝑖, respectively. With data reuse now aligned to macro structure, re- maining iterations can be distributed temporally or across multiple macros.
