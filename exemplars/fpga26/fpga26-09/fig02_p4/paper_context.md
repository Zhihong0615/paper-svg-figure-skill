# Paper Context — Figure 2
- **Paper**: EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-09.pdf`

## Caption
> Figure 2: Execution schedules for Circuit 2A, 2B, and 2C in Fig. 1. Blue arrows show control flow dependencies, orange arrows show the loop output, and red lines indicate discarded results. As shown, eager execution can multiply throughput.

## Citing Paragraphs in Paper
- **[p.4]** Circuit 2A is a standard elastic circuit implementation of a do-while loop. Fig. 2 shows loop execution schedules for Circuit 2A, 2B and 2C, demonstrating how delaying the branch condition dependency multiplies loop throughput. In a standard do-while loop, the first iteration begins immediately, but the second iteration must wait for the branch condition before beginning. In Circuit 2B, loop re-entry is eagerly executed once, delaying the dependence on the branch condition by one loop iteration: the second iteration begins as soon as its inputs are ready. If the branch condition is the bottleneck, this alone doubles the throughput of the loop. In Circuit 2C, loop entry is eagerly executed twice, meaning the
