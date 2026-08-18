import os
import sys
import warnings
from dotenv import load_dotenv

# Filter library-level warnings for clean CLI output
warnings.filterwarnings("ignore", category=UserWarning, module="langchain_google_genai")

load_dotenv()

from database import init_database
from agent import build_support_agent
from langchain_core.messages import HumanMessage

def extract_text_content(content) -> str:
    """Cleanly extracts plain text from raw string or multimodal/structured list content."""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        text_parts = []
        for part in content:
            if isinstance(part, dict) and "text" in part:
                text_parts.append(part["text"])
            elif isinstance(part, str):
                text_parts.append(part)
        return "".join(text_parts)
    return str(content)

def main():
    # Verify Google API Key
    if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
        print("\n[ERROR]: 'GEMINI_API_KEY' or 'GOOGLE_API_KEY' environment variable is not set.")
        print("Set it before running:")
        print("  Windows CMD: set GEMINI_API_KEY=AIzaSy...")
        print("  PowerShell:  $env:GEMINI_API_KEY=\"AIzaSy...\"\n")
        sys.exit(1)

    print("Initializing support database and vector knowledge base...")
    init_database()
    print("✓ Support database ready.")

    agent_app = build_support_agent()
    conversation_state = {"messages": []}

    print("\n=======================================================")
    print("   AI Customer Support Agent Online (Type 'exit' to quit)")
    print("   Try asking:")
    print("   - 'Where is my order ORD-9012?'")
    print("   - 'What is your return policy?'")
    print("   - 'I want a refund on order ORD-9011 because it arrived late'")
    print("=======================================================\n")

    while True:
        try:
            user_input = input("\nCustomer: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit", "q"):
                print("Ending session. Goodbye!")
                break

            conversation_state["messages"].append(HumanMessage(content=user_input))

            output = agent_app.invoke(conversation_state)
            conversation_state["messages"] = output["messages"]

            # Parse and display formatted text
            raw_content = output["messages"][-1].content
            clean_reply = extract_text_content(raw_content)

            print(f"\nAgent:\n{clean_reply}")

        except KeyboardInterrupt:
            print("\nSession aborted.")
            break

if __name__ == "__main__":
    main()