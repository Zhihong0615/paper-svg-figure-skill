# Paper Context — Figure 7
- **Paper**: TensorPrism: Rethinking Sparse High-Order Tensor Acceleration via Co-Occurrence Graph
- **Venue**: isca 2026
- **PDF**: `pdf/isca/isca26_tensorprism.pdf`

## Caption
> Fig. 7. Proposed co-occurrence graph-based dataflow for multidimensional tensor reuse.

## Citing Paragraphs in Paper
- **[p.7]** Target Fig. 7. Proposed co-occurrence graph-based dataflow for multidimensional tensor reuse. (O(k2) pairwise interactions) while incurring linear storage cost (O(k)), establishing a 2 : 1 benefit-to-cost ratio that pri- oritizes data reuse. The unit penalties λcut = 1.0 and λb = 1.0 match unit communication cost (already normalized by data volume) and the typical coefficient of variation in workload distributions for power-law graphs [67]. Section VII-G pro- vides empirical validation of these parameter choices across diverse tensor structures. The detailed process is depicted in Algorithm 1, Lines 21-29.
- **[p.8]** The key idea of our dataflow is to perform computation based on the traversal order of the co-occurrence graph and dynamically employ pull or push operations to fully utilize the data. Specifically, in the proposed dataflow, any contraction- mode vertex in the co-occurrence graph, such as vertex K0, pushes its feature to the corresponding target vertex sets, such as (I2, J0) and (I0, J0), as illustrated in Figure 7. Please note that two vertices are needed to locate data in dense tensors. This operation indicates that row B[K0, :] will be multiplied with all nonzero elements in the sparse tensor slice A[J0, : , K0], during which B[K0, :] is temporally reused. The partial products, i.e., rows of C[J0, :, :], are stored in the buffer.
