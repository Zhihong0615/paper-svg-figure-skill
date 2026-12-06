# Paper Context — Figure 3
- **Paper**: NetCilk: Extending Task-Level Parallelism Seamlessly Across FPGAs
- **Venue**: fccm26
- **PDF**: `pdf/fccm26/fccm26-344.pdf`

## Caption
> Fig. 3: Fibonacci in task-level parallelism with typical fork- join approach. This style is challenging for hardware imple- mentation as it requires support for context switching.

## Citing Paragraphs in Paper
- **[p.2]** Cilk [7] manages dynamic task parallelism using a work- stealing scheduler. It is widely used for control-intensive and irregular algorithms (e.g., graph analytics [1], [2]). Figure 3 shows a classical fork-join Fibonacci, where spawn creates parallel work and join synchronizes. While convenient, fork- join requires context save/restore, making hardware implemen- tations costly due to context switching.
