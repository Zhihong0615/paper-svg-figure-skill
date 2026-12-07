# Paper Context — Figure 8
- **Paper**: DECA: A Near-Core LLM Decompression Accelerator Grounded on a 3D Roofline Model
- **Venue**: micro 2025
- **PDF**: `pdf/micro/micro25_deca.pdf`

## Caption
> Figure 8: CPU core pseu- docode DECA invocation.

## Citing Paragraphs in Paper
- **[p.7]** We explore two options for a CPU core to communicate with DECA. The first one uses regular stores to the memory-mapped DECA interface; the second uses ISA extensions that we describe in Section 5.3. Using the first approach, Figure 8 shows the pseudocode of the core as it processes tiles as shown in Figure 7. The key instructions are those in Lines 4-6. The core uses TLoad (an AMX instruction) to load tile 𝑇𝑖−1 from a DECA TOut register into a tile register TReg1 (Line 4). It then uses this tile in a TComp instruction (an AMX instruction that performs a GeMM), saving the output in a tile register TReg2 (Line 5). Finally, it writes the metadata for tile𝑇𝑖+1 (shown as 𝑀𝑖+1) to a memory-mapped register in DECA’s Loader2 using a plain store. The write prompts Loader2 to initiate the fetch of tile 𝑇𝑖+1. In parallel with Lines 4-6, DECA is decompressing 𝑇𝑖.
- **[p.7]** Figure 8 also shows a piece of the previous iteration (Line 2) and of the subsequent iteration (Lines 8-9). To prevent incorrect memory operation reordering, we add a memory fence per iteration. Specifically, the load of tile𝑇𝑖(Line 8) should not execute before the metadata for𝑇𝑖is written to the control register in DECA’s Loader1 (Line 2), which resets TOut Register 1 and initiates the tile fetch from memory. Since these two instructions do not depend on each other, we place a fence in Line 3. There is a fence in each iteration.
- **[p.7]** To reinstate out-of-order execution and hide the core–DECA com- munication, we propose a different approach that relies on an exten- sion to the CPU AMX ISA. We call the extension Tile External Prepro- cess and Load (TEPL). The main idea is to eliminate the per-iteration fence in Figure 8 by combining, in hardware, the instructions in Lines 2 and 8 into a single instruction. This instruction updates the control register of a loader with metadata, triggering a tile fetch, and only returns to the core when DECA has decompressed the tile and stored it in a core tile register (e.g., TReg1).
- **[p.7]** With this design, the code in Figure 8 is rewritten as Figure 9. Fences are removed and an iteration has only two instructions (Lines 4, 5). There are no register dependencies between the itera- tions because TReg1 and TReg2 are renamed. However, a structural
