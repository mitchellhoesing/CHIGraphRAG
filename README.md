# CHIGraphRAG

A [GraphRAG](https://microsoft.github.io/graphrag/) knowledge graph built from a subset of CHI conference papers. The pipeline extracts entities, relationships, and community summaries from the paper corpus, enabling graph-augmented retrieval and question answering over CHI literature.

## How It Works

GraphRAG indexes the corpus in stages:

1. **Chunking** — papers are split into 400-token text units (100-token overlap).
2. **Graph extraction** — an LLM extracts entities (organizations, people, locations, events) and the relationships between them from each chunk.
3. **Community detection** — the graph is clustered and each community is summarized into a report.
4. **Embedding** — text units and descriptions are embedded and stored in LanceDB.

Queries then run against the graph and embeddings using one of several search strategies (global, local, DRIFT, or basic vector search).

Models are configured in `settings.yaml`: `gpt-4o-mini` for chat/extraction and `text-embedding-3-small` for embeddings, both via the OpenAI API.

## Project Structure

```
├── settings.yaml   # GraphRAG pipeline configuration
├── prompts/        # Prompts for extraction, summarization, and search
├── src/            # Helper scripts (run_query.py: query + save results)
├── tests/          # pytest suite for the helper scripts
├── results/        # Saved query answers (timestamped markdown)
├── input/          # Source corpus: CHI paper full texts (.txt)
├── output/         # Indexed artifacts (parquet tables, LanceDB vectors)
├── cache/          # LLM call cache (avoids re-billing on re-runs)
└── logs/           # Indexing reports
```

`input/`, `output/`, `cache/`, and `logs/` are gitignored — the corpus and index artifacts stay local.

## Setup

1. Create and activate a virtual environment, then install dependencies:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root with your OpenAI API key:

   ```
   GRAPHRAG_API_KEY=<your-openai-api-key>
   ```

3. Place the corpus `.txt` files in `input/`.

## Usage

### Build the index

```powershell
graphrag index --root .
```

Indexing makes many LLM calls and can take a while for the full corpus. Completed calls are cached in `cache/`, so interrupted or repeated runs only pay for what's new.

### Query the index (and save the answer)

`src/run_query.py` wraps `graphrag query` and saves each answer to a timestamped
markdown file in `results/`, alongside the question and method that produced it:

```powershell
python src\run_query.py "What are the major research themes in VR interaction?"
python src\run_query.py --method local "What does the research say about VR sickness for cyclists?"
python src\run_query.py --community-level 1 "Cheaper global search for iterating on phrasing"
```

To query without saving, use the `graphrag` CLI directly:

```powershell
# Global search: broad questions across the whole corpus
graphrag query --root . --method global --query "What are the major research themes in VR interaction?"

# Local search: questions about specific entities
graphrag query --root . --method local --query "What does the research say about VR sickness for cyclists?"

# DRIFT search: local search expanded with community context
graphrag query --root . --method drift --query "How is self-determination theory used in games research?"

# Basic search: plain vector similarity over text chunks
graphrag query --root . --method basic --query "text entry on everyday surfaces"
```
