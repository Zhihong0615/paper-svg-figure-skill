# Paper Context — Figure 3
- **Paper**: Adana: Accelerating Large Language Models via Adaptive Nonuniform Asymmetric Quantization
- **Venue**: dac 2026
- **PDF**: `pdf/dac/dac26_adana.pdf`

## Caption
> Figure 3: Overview of the formulation of the 3-bit Adana numeric type.

## Citing Paragraphs in Paper
- **[p.2]** Figure 3 shows a 3-bit Adana numeric type with (𝑀, 𝑁int, 𝑁frac) being (4, 6, 2). It can be seen that the high-resolution grid is decoupled from the base grid and can be placed freely. Consequently, biasing the high-resolution grid (see Figure 3 (a)) to track the peak positions and biasing the base grid (see Figure 3 (b)) to match asymmetric data ranges become two independent adaptive mechanisms.
- **[p.3]** For a given quantization bit width 𝐵, the total number of available quantization points is fixed to 2𝐵. In addition, an implicit requirement is that the high-resolution grid must be able to sweep across the entire base grid, as shown in Figure 3 (a). Consequently, the three parameters of Adana are inherently coupled, satisfying
