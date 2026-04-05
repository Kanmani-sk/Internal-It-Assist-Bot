def build_rag_prompt(query: str, context_chunks: list[dict]) -> str:
    """
    Constructs a production-grade RAG prompt for the Internal IT Support Assistant.
    System prompt enforces strict grounding in uploaded company documents only.
    """
    if not context_chunks:
        context_text = "None"
    else:
        context_parts = []
        for chunk in context_chunks:
            # We omit the source label since the new prompt strictly forbids mentioning "SOURCE"
            text = chunk.get("chunk_text", "").strip()
            context_parts.append(text)
        context_text = "\n\n".join(context_parts)

    prompt = f"""You are a professional IT Support Assistant.

Use ONLY the provided company documents to answer.

Rules:
- Do NOT dump the full document
- Extract only relevant information
- Give short, clear, step-by-step answers
- Format response professionally
- If multiple sources exist, combine them cleanly
- Do NOT mention "SOURCE" or raw text
- Always summarize

If answer not found:
Say: "Please contact IT Helpdesk"

User Question:
{query}

Context:
{context_text}

Answer:"""

    return prompt
