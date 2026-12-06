# Paper Context — Figure 4
- **Paper**: EagerlyElastic: Correct-by-Construction Eager Execution in Dynamically-Scheduled HLS
- **Venue**: fpga26
- **PDF**: `pdf/fpga26/fpga26-09.pdf`

## Caption
> Figure 4: Rewrite D has a powerful property: it can be infinitely re-applied to a single loop header, as the initial circuit required can repeatedly occur. Each time the rewrite is applied, loop re-entry is eagerly executed an additional time. With enough eager execution, we can completely eliminate branch conditions as a bottleneck on loop pipelining.

## Citing Paragraphs in Paper
- **[p.8]** Fortunately—and uniquely among the convergent-control-flow rewrites we have presented—Rewrite D has an incredibly powerful property: it is infinitely re-applicable. This means Rewrite D can be applied to a single loop header as many times as desired. Fig. 4 shows the header of a do-while loop in a standard elastic circuit, as Rewrite D and Rewrite A are repeatedly applied to it. The sub-circuit highlighted in blue is the initial circuit required to apply Rewrite D—it repeatedly reoccurs at the loop header no matter how many times Rewrite D is applied. While in this specific example, several applications of Rewrite A are used, the reoccurrence is not tied to any specific sequence of rewrites: the requirement is only for the suppressor to again reach the loop header. Each time Rewrite D is applied, the number of eagerly executed loop re-entries increases by one, allowing us to completely eliminate branch conditions as a source of bottlenecks for loop pipelining. Referring back to Fig. 1, it is a single application of Rewrite D that allows Circuit 2A to become Circuit 2B, and double its throughput. However, it is the re-applicability of Rewrite D that allows Circuit 2B to become Circuit 2C, which has instead tripled throughput.
