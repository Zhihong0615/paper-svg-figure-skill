# Paper Context — Figure 2
- **Paper**: HLSDebugger: Identification and Correction of Logic Bugs in HLS Code with LLM Solutions
- **Venue**: iccad 2025
- **PDF**: `pdf/iccad/iccad25_hlsdebugger.pdf`

## Caption
> Fig. 2: Our proposed dataset generation flow in HLSDebugger. It consists of two parts: 1) unsupervised dataset collection and 2) supervised bug dataset generation. The second supervised dataset generation process consists of three sub-steps: 1 Function analysis, 2 Bug insertion procedure, 3 Debugging strategy analysis.

## Citing Paragraphs in Paper
- **[p.3]** As Figure 2 shows, the dataset generation process consists of two main parts: 1) Unsupervised dataset collection; and 2) Supervised bug dataset generation. We first collected an unsupervised dataset with correct HLS code from GitHub and GPT-3.5 [19] generations. Based on this initial unlabeled dataset, we generate the supervised bug dataset by inserting bugs to the original code through the CoT process by GPT-3.5 [19]. As introduced, the final supervised dataset provides buggy code Cbuggy, correct code Ccorrect, and bug information for each data sample.
