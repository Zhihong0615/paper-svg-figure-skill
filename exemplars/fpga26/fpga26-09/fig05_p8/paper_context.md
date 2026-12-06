# Paper Context — Figure 5
- **Paper**: EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-09.pdf`

## Caption
> Figure 5: A selection of additional elastic circuit rewrites, which allow eager execution to continue past more examples of convergent control flow.

## Citing Paragraphs in Paper
- **[p.8]** A common feature of Rewrite B, C, and D is that they contain only one branch condition: it controls both the mux units and sup- pressors, and so is used to both steer tokens and commit the results of eager execution. If suppressors move downwards until they reach convergent control flow that is dependent on a second conditional branch, these rewrites are no longer enough—some crucial simple examples include loops with multiple exits, or loops containing an if statement. For eager execution to continue into, through, and out of this control flow, a new circuit rewrite is required for each distinct case. Fig. 5 shows four more examples of rewrites we have designed and verified—specifically targeted to the above-mentioned crucial examples: Rewrite E and Rewrite F are for loops with multiple exits, while Rewrite G and Rewrite H allow eager execution to continue past an if statement contained within a do-while loop, or past an if statement underneath another if statement. We have
