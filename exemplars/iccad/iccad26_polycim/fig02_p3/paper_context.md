# Paper Context — Figure 2
- **Paper**: PolyCIM: Improving Data Reuse in Digital CIM Accelerators with Polyhedral-Based Compilation
- **Venue**: iccad 2026
- **PDF**: `pdf/iccad/iccad26_polycim.pdf`

## Caption
> Figure 2: Overview of the PolyCIM framework.

## Citing Paragraphs in Paper
- **[p.3]** PolyCIM is a compilation framework that transforms DNN oper- ators into optimized mappings for CIM accelerators. It leverages the insight that data reuse in DNNs naturally forms hyperplane structures in the iteration space, often along oblique directions that conventional axis-aligned methods cannot exploit. As illus- trated in Fig. 2, the framework takes an operator description and a hardware configuration as input and constructs a common polyhe- dral representation, which is then refined through three successive stages before being lowered to executable code: data reuse exposure, computation mapping, and data movement optimization.
- **[p.4]** For hardware abstractions, PolyCIM models a representative CIM architecture consisting of CIM units, auxiliary compute units, and supporting memory hierarchies. As shown in Fig. 2, each CIM unit is composed of multiple macros with flexible inter-macro par- allelization, unlike the rigid data reuse constraints within each macro. Similar to the operator abstraction, a CIM unit is modeled as ⟨DCIM, Ain_reg, Amem, Aout_reg⟩, where DCIM indexes the computa- tion space (𝑖𝑚,𝑖𝑟,𝑖𝑐) across macros, rows, and columns. These three access relations encode the structural constraints that give each macro its rigidity. Input broadcasting appears in Ain_reg, which indexes only (𝑖𝑚,𝑖𝑟) so that every column in a row reads the same register. Output accumulation appears symmetrically in Aout_reg, which indexes only (𝑖𝑚,𝑖𝑐) so that every row in a column writes to the same register. The local memory relation Amem, however, retains the full (𝑖𝑚,𝑖𝑟,𝑖𝑐) triple and maps each position to its own memory location. This unified abstraction across software and hard- ware enables systematic transformation between operator iteration spaces and CIM computation spaces while preserving data depen- dencies and hardware constraints.
