# Context Compression

LLMs have a limited context window and cost/latency grow with token count, so we
cannot send the entire product documentation with every request. We compress.

## Techniques used / recommended

1. **Chunking + selective retrieval (primary):** Split docs into small logical
   chunks (see the 5 areas below) and, at query time, retrieve only the top-k
   most relevant chunks instead of the whole corpus. This is the biggest saving.

2. **Extractive summarization:** Pre-summarize long manuals into short bullet
   digests offline; store both. Send the digest unless deep detail is needed.

3. **Deduplication & templating:** Strip repeated boilerplate (headers, legal
   footers) and collapse near-duplicate FAQ entries before indexing.

4. **Metadata filtering:** Tag each chunk (area, doc-type, product). Filter by the
   ticket's predicted category/product first, then rank — fewer chunks to embed.

5. **Token budgeting:** Cap retrieved context to N tokens; if over budget, keep
   the highest-similarity chunks and drop the rest.

## In this project
We implement technique **1** (chunk + top-k retrieval) in `src/rag.py`, with
metadata (area) per chunk, and a configurable `top_k` to bound the context size.
