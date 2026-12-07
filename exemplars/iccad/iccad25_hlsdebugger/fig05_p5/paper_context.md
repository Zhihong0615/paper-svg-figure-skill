# Paper Context — Figure 5
- **Paper**: HLSDebugger: Identification and Correction of Logic Bugs in HLS Code with LLM Solutions
- **Venue**: iccad 2025
- **PDF**: `pdf/iccad/iccad25_hlsdebugger.pdf`

## Caption
> Fig. 5: The interaction between the HLS encoder and HLS decoder within HLSDebugger, along with the ensemble combined loss. The total loss function is the sum of the bug type prediction loss, bug location loss, and bug correction loss.

## Citing Paragraphs in Paper
- **[p.4]** Based on this observation, we propose to adopt an encoder-decoder structure for HLSDebugger, which consists of an HLS Encoder and an HLS Decoder, as shown in Figure 5. The HLS Encoder is tasked to identify the location and type of bugs. It also provides contextual
- **[p.5]** HLS Decoder. The HLS Decoder is tasked to generate the bug correction Cgen, which is similar to the HLS Encoder as a set of transformer blocks, but it also includes cross-attention layers that allow it to ‘attend’ to the encoded input representation. The final layer of the decoder generates sequences of corrected buggy snippets. Figure 5 shows the dynamics between the encoder and decoder. At each time, Decoder will generate the probability prediction for the next token ck in all vocabularies, based on all previous tokens before
