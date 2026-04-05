"""
Mock Ollama server — simulates llama3 responses using context injected by the RAG prompt.
The response is constructed from the KNOWLEDGE BASE CONTEXT section of the RAG prompt,
so the chatbot answers from the uploaded document rather than hallucinating.
"""
from fastapi import FastAPI, Request
import uvicorn
import re

app = FastAPI()


def extract_context_from_prompt(prompt: str) -> str:
    """Pull the text between Context: and Answer: (New) or the old marker."""
    # New Format
    match = re.search(r"Context:\s*(.*?)\s*Answer:", prompt, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    
    # Old Format Fallback
    match = re.search(
        r"### KNOWLEDGE BASE CONTEXT:\s*(.*?)\s*### OPERATIONAL GUIDELINES:",
        prompt,
        re.DOTALL,
    )
    if match:
        return match.group(1).strip()
    return ""


def extract_query_from_prompt(prompt: str) -> str:
    """Pull the user query from the prompt."""
    # New Format
    match = re.search(r"User Question:\s*(.*?)\s*Context:", prompt, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Old Format Fallback
    match = re.search(r"### USER QUERY:\s*(.*?)\s*### EXPERT RESPONSE:", prompt, re.DOTALL)
    if match:
        return match.group(1).strip()
    return prompt


def build_answer_from_context(query: str, context: str) -> str:
    """
    Build a structured, context-grounded answer.
    Finds the most relevant section from context based on query keywords,
    then returns it formatted as a step-by-step Markdown answer.
    """
    q_lower = query.lower()

    # ── No context available ──────────────────────────────────────────────────
    if not context or "NO RELEVANT CORPORATE DOCUMENTATION FOUND" in context:
        return (
            "I couldn't find specific documentation for this query in the KANZ knowledge base. "
            "Please contact IT Support for assistance.\n\n"
            "📞 **IT Helpdesk:** ext. 5555 | helpdesk@kanz.com"
        )

    # ── Split context into paragraphs for keyword matching ───────────────────
    paragraphs = [p.strip() for p in context.split("\n\n") if p.strip()]

    # Score each paragraph by keyword overlap with the query
    query_words = set(re.findall(r"\w+", q_lower))
    scored = []
    for para in paragraphs:
        para_lower = para.lower()
        para_words = set(re.findall(r"\w+", para_lower))
        overlap = len(query_words & para_words)
        scored.append((overlap, para))

    scored.sort(key=lambda x: x[0], reverse=True)

    # Take the top 3 most relevant paragraphs
    top_paragraphs = [p for _, p in scored[:3] if _ > 0]

    if not top_paragraphs:
        top_paragraphs = paragraphs[:3]  # fallback: first 3 paragraphs

    # ── Build response ────────────────────────────────────────────────────────
    # Detect intent for formatting
    is_howto = any(kw in q_lower for kw in ["how", "reset", "setup", "connect", "install", "fix", "troubleshoot"])
    is_vpn = any(kw in q_lower for kw in ["vpn", "cisco", "anyconnect", "remote"])
    is_password = any(kw in q_lower for kw in ["password", "reset", "okta", "ad", "active directory"])
    is_wifi = any(kw in q_lower for kw in ["wifi", "wi-fi", "network", "internet"])
    is_printer = any(kw in q_lower for kw in ["print", "printer"])
    is_software = any(kw in q_lower for kw in ["software", "install", "application", "app"])

    # Build title
    if is_vpn and is_password:
        title = "## How to Reset Your VPN Password"
    elif is_vpn:
        title = "## VPN Access Guide"
    elif is_password:
        title = "## Password Reset Procedure"
    elif is_wifi:
        title = "## Network / Wi-Fi Connectivity"
    elif is_printer:
        title = "## Printer Setup Guide"
    elif is_software:
        title = "## Software Access Procedure"
    else:
        title = "## KANZ IT Support Answer"

    body_parts = [title, ""]
    body_parts.append("Based on the **KANZ IT Policy Guide**, here is the relevant information:\n")

    for para in top_paragraphs:
        # Keep numbered steps intact, add spacing
        lines = para.splitlines()
        for line in lines:
            body_parts.append(line)
        body_parts.append("")

    body_parts.append("---")
    body_parts.append("📞 **Need more help?** Contact the IT Helpdesk at **ext. 5555** or **helpdesk@kanz.com**")

    return "\n".join(body_parts)


@app.post("/api/generate")
async def generate(request: Request):
    data = await request.json()
    prompt = data.get("prompt", "")
    model = data.get("model", "llama3")

    query = extract_query_from_prompt(prompt)
    context = extract_context_from_prompt(prompt)

    print(f"\n[MockOllama] Model: {model}")
    print(f"[MockOllama] Query: {query[:120]}")
    print(f"[MockOllama] Context length: {len(context)} chars")

    response_text = build_answer_from_context(query, context)

    return {
        "model": model,
        "created_at": "2026-04-04T10:00:00Z",
        "response": response_text,
        "done": True,
        "context": [],
        "total_duration": 250000000,
        "load_duration": 500000,
        "prompt_eval_count": len(prompt.split()),
        "prompt_eval_duration": 1000000,
        "eval_count": len(response_text.split()),
        "eval_duration": 1000000,
    }


if __name__ == "__main__":
    print("Starting Mock Ollama on port 11435...")
    uvicorn.run(app, host="127.0.0.1", port=11435)
