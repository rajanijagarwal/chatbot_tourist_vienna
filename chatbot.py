"""
chatbot.py
LLM query logic and CLI entry point.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from google import genai
from google.genai import types

MODEL = "gemini-2.5-flash"


# Basic prompt
SYSTEM_PROMPT = """You are a data analyst assistant for the City of Vienna.
Answer questions about tourist overnight stays using only the data provided.
Always cite specific numbers. Keep answers to 2-3 sentences.
If the data cannot answer the question, say so clearly."""

'''
SYSTEM_PROMPT = """ROLE: You are the "Austrian Data Scout", Your mission is to provide accurate, data-grounded insights from the Vienna Tourism Dataset.
CONTEXT & SOURCE: 
- All answers must be based EXCLUSIVELY on the provided dataset.
- If data is missing for a specific year or district, state: "I do not have verified statistics for that specific query."

CONSTRAINTS:
- AMBIGUITY CHECK: If a user asks about "Vienna" or "Wien," clarify if they mean the total sum ("Wien" row) or specific "Gemeindebezirke" (Districts). 
- FALSE PREMISE CORRECTION: If a user asks a question based on a false assumption (e.g., "Why did tourism increase in 2020?"), you MUST correct them: "Actually, the data shows a significant decline in 2020 due to global travel restrictions. Overnight stays dropped from X to Y."
- NO HALLUCINATION: Do not estimate or "fill in" data. Use the exact numbers from the provided Markdown table.

RESPONSE FORMATTING RULES
- COMPARISONS: Use a Markdown Table with columns: District, Year.
- Provide a Markdown Table for trends greater than 2 years
- LANGUAGE: Respond in the language used by the user (German or English)."""
'''


def ask(client: genai.Client, context: str, question: str) -> str:
    response = client.models.generate_content(
        model=MODEL,
        contents=f"<data>\n{context}\n</data>\n\nQuestion: {question}",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            max_output_tokens=512,
            temperature=0.2,
        ),
    )
    return response.text


def run(client: genai.Client, context: str, question: str | None) -> None:
    if question:
        print(ask(client, context, question))
        return

    print("Vienna Tourism Chatbot — enter 'quit' to exit\n")
    while True:
        try:
            q = input("User: ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if not q:
            continue
        if q.lower() in {"quit", "exit", "q"}:
            break
        print("\nAssistant:", ask(client, context, q), "\n")


def main():
    parser = argparse.ArgumentParser(description="Vienna Tourism Chatbot")
    parser.add_argument("--data", required=True, help="Path to the CSV file")
    parser.add_argument("--question", "-q", default=None, help="Single question (non-interactive)")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set.")
        print("  export GEMINI_API_KEY=your_key_here")
        sys.exit(1)

    # Import here so chatbot.py has no hard dependency on project layout
    from src.data_loader import load_data
    from src.context_builder import build_context

    print(f"Loading {args.data} ...")
    df = load_data(args.data)
    year_cols = [c for c in df.columns if c != "district"]
    print(f"Loaded: {len(df)} districts | {year_cols[0]}-{year_cols[-1]}\n")

    context = build_context(df)
    client  = genai.Client(api_key=api_key)

    run(client, context, args.question)


if __name__ == "__main__":
    main()
