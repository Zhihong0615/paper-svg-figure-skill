# Paper Context — Figure 3
- **Paper**: Bat: Efficient Generative Recommender Serving with Bipartite Attention
- **Venue**: asplos 2026
- **PDF**: `pdf/asplos/asplos26_bat.pdf`

## Caption
> Figure 3. Overall Architecture of Bat.

## Citing Paragraphs in Paper
- **[p.7]** 5.1 Overall Architecture Building on Bipartite Attention, we develop Bat, an efficient GRs serving system that designs a compute-storage disag- gregated KV cache pool to proactively manage user- and item-prefix caches, as illustrated in Figure 3. During the of- fline initialization, Bat will allocate a pooled memory for item cache and use the rest memory for user cache (See de- tails in § 5.2). During the online serving process, Bat relies on a centralized hotness-aware prompt scheduler to decide the attention pattern of each request based on cache hotness and cache indexes queried from a centralized cache meta service (See details in § 5.3). Once a decision is made, the scheduler dispatches the input sequences to 𝑀inference workers to perform computation, while the cache metadata service initiates the transfer of physical KV caches from cache workers to inference workers. Hotness-aware Prompt Scheduler. The scheduler takes the ranking requests as inputs. Each request is generated from the retrieval stage in the recommendation pipeline and consists of a user ID and a set of candidate items’ IDs. The user profile, item description, and system instructions are pre-encoded into tokens and stored. The scheduler will periodically query a batch of the related users/items’ KV cache state, e.g., cache hit/miss and cache hotness, from the cache meta service, which will be used to determine
