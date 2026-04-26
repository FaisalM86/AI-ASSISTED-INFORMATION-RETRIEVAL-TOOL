#!/usr/bin/env python3
"""Test chat completion directly to see what GPT-4o-mini generates"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from openai import AzureOpenAI
from app.config import settings
from app.services.query import query_service
from app.services.retrieval import retrieval_service

# Get real citations
test_query = "What are the credit requirements for bachelor degrees?"
query_data = query_service.process_query(test_query, language="en")
retrieval_result = retrieval_service.retrieve(
    query_text=query_data["normalized_query"],
    query_embedding=query_data["embedding"],
    top_k=3,
    use_hybrid=True
)

print("Retrieved Citations:")
print("=" * 80)
for i, citation in enumerate(retrieval_result.citations, 1):
    print(f"[Citation {i}]")
    print(f"Paragraph ID: {citation.paragraph_id}")
    print(f"Section: {citation.section_reference}")
    print(f"Content: {citation.content[:200]}...")
    print()
print("=" * 80)
print()

# Build prompt with real citations
formatted_citations = []
for i, citation in enumerate(retrieval_result.citations, 1):
    formatted_citations.append(
        f"[Citation {i}]\n"
        f"Paragraph ID: {citation.paragraph_id}\n"
        f"Section: {citation.section_reference}\n"
        f"Content: {citation.content}\n"
    )

citations_text = "\n".join(formatted_citations)

messages = [
    {
        "role": "system",
        "content": f"""You are an expert assistant for Norwegian educational regulations.

CRITICAL CITATION RULES - YOU MUST FOLLOW THESE:
1. ALWAYS cite your sources using the EXACT Paragraph ID from the citations below
2. Use this format: [paragraph_id] - for example: [60ea267e-dcc8-4d8a-a7f6-c7367249fd38]
3. Place citations immediately after each sentence that uses information from that source
4. ONLY use information from the provided citations below
5. Answer in English, even though the citations may be in Norwegian

RETRIEVED CITATIONS (use the Paragraph ID exactly as shown):
{citations_text}

REMEMBER: You MUST include at least one [paragraph_id] citation in your answer."""
    },
    {
        "role": "user",
        "content": f"Question: {test_query}"
    }
]

client = AzureOpenAI(
    api_key=settings.AZURE_OPENAI_API_KEY,
    api_version="2024-08-01-preview",
    azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
)

print("Testing GPT-4o-mini with REAL citations...")
print()

response = client.chat.completions.create(
    model=settings.AZURE_OPENAI_CHAT_DEPLOYMENT,
    messages=messages,
    temperature=0.3,
    max_tokens=500
)

answer = response.choices[0].message.content

print("Generated Answer:")
print("=" * 80)
print(answer)
print("=" * 80)
print()

# Check for citations
import re
pattern = r'\[([a-zA-Z0-9_-]+)\]'
matches = re.findall(pattern, answer)

print(f"Citations found: {len(matches)}")
if matches:
    print(f"Citation IDs: {matches}")
    print("✅ Citations are being generated!")
else:
    print("❌ NO CITATIONS FOUND IN ANSWER!")
    print()
    print("This is the problem - GPT-4o-mini is not following citation instructions.")

