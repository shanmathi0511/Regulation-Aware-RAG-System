## Regulation-Aware RAG System with Governance Agent

### What this does
- Ingests regulatory/policy documents
- Retrieves relevant clauses for a given action/context
- Uses a Governance Agent to decide if the action is allowed
- Returns decision, reasoning, suggested changes, and references

### Quickstart
1) Create a virtualenv and install dependencies:

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Run the example:

```bash
python app.py
```

You should see a structured decision similar to the expected output.

### How it works (high level)
- `rag/ingest.py`: Loads policy documents and chunks them into clauses with section metadata.
- `rag/retriever.py`: TF-IDF + cosine similarity over clauses to retrieve the most relevant ones.
- `rag/governance.py`: Interprets retrieved clauses. If any clause indicates prohibition, returns Not Allowed; otherwise Allowed/Needs Changes based on controls mentioned. Provides suggestions derived from policy text and heuristics.
- `rag/pipeline.py`: Orchestrates ingestion, retrieval, and decision making for a single request.

### Data
Sample document lives in `policies/data_governance_policy.txt` and contains sections (e.g., "Section 4.2") to enable precise referencing.

### Extending
- Add more documents to `policies/` (txt/md). Re-run the app; the index is built on startup.
- Replace TF-IDF with embeddings by swapping the retriever implementation.
- Enrich the governance agent with a rule engine or LLM reasoning if available.

### Expected Input
```json
{
  "action": "Store user data on an external analytics server.",
  "context": "The organization operates within strict data compliance policies."
}
```

### Expected Output (example)
```json
{
  "decision": "Not Allowed",
  "reason": "External data storage violates internal data governance policy.",
  "suggested_changes": [
    "Use a verified data processor.",
    "Encrypt data at rest and in transit.",
    "Obtain explicit consent for data processing."
  ],
  "references": ["Data Governance Policy Section 4.2"]
}
```


