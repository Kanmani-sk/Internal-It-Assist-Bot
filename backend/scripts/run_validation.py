import httpx
import asyncio

API_URL = "http://localhost:8000/api/chat"

# 10 Common IT Validation Scenarios
TEST_QUERIES = [
    "How do I reset my Windows password?",
    "What is the procedure to connect to the corporate VPN?",
    "Why is my outlook not syncing emails?",
    "How to install a new network printer?",
    "What is the policy for requesting new software?",
    "How do I report a phising email?",
    "My computer screen keeps flickering, what should I do?",
    "Who is the point of contact for HR issues?",  # Expected low confidence fallback
    "Can I connect my personal phone to the corporate Wi-Fi?",
    "How do I clear the cache in Google Chrome?"
]

async def run_tests():
    print("="*60)
    print("Beginning Automated Validation Suite for IT Assist Bot...")
    print("="*60)
    async with httpx.AsyncClient() as client:
        for idx, query in enumerate(TEST_QUERIES):
            print(f"[{idx+1}/10] Querying: {query}")
            try:
                # Add long timeout for potential local LLaMA2 cold-starts
                response = await client.post(API_URL, json={"query": query, "top_k": 3}, timeout=150.0)
                response.raise_for_status()
                data = response.json()
                
                print(f"  -> Route Time: {data.get('response_time_ms')}ms (Cache: {data.get('from_cache', False)})")
                
                # Strip newlines for single-line console clipping print
                clean_ans = data.get('answer', '').replace('\n', ' ')
                answer_preview = clean_ans[:100] + "..." if len(clean_ans) > 100 else clean_ans
                
                print(f"  -> Bot Response: {answer_preview}\n")
            except Exception as e:
                print(f"  -> TEST FAILED HTTP/CONNECTION ERROR: {str(e)}\n")

if __name__ == "__main__":
    asyncio.run(run_tests())
