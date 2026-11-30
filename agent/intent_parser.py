
import json
import re
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama

# Load credentials from the project root .env file
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

# Primary model: DeepSeek through OrcaRouter
API_KEY = os.getenv("ORCAROUTER_API_KEY")

deepseek_llm = None

if API_KEY:
    deepseek_llm = ChatOpenAI(
        model="deepseek/deepseek-v4.1-flash-free",
        api_key=API_KEY,
        base_url="https://api.orcarouter.ai/v1",
        temperature=0
    )

# Fallback model: Ollama running on the Windows host
ollama_llm = ChatOllama(
    model="llama3.2:3b",
    base_url="http://192.168.119.1:11434",
    temperature=0,
    format="json"
)

# Hosts that exist in our simulated university network
ALLOWED_HOSTS = ["student", "teacher", "portal", "exam"]
HOST_ALIASES = {
    "student": ["student", "students"],
    "teacher": ["teacher", "teachers", "professor", "professors", "lecturer", "lecturers"],
    "portal": ["portal", "university portal"],
    "exam": ["exam server", "examination server", "exam", "examination"],
}
ACTION_WORDS = {
    "block": ["block", "deny", "prevent", "forbid", "prohibit", "disallow", "cut off"],
    "allow": ["allow", "permit", "enable", "let"],
}
NEGATION_WORDS = ["not", "never", "except", "unless", "without", "don't", "dont", "do not", "doesn't", "cannot", "can't"]

SYSTEM_PROMPT = """
You are an Intent-Based Networking assistant.

Your job is to translate a university administrator's natural-language
network instruction into structured firewall rules.

The network contains only these hosts:
- student
- teacher
- portal
- exam

Rules must use:
- source: one of the allowed host names
- destination: one of the allowed host names
- action: either "block" or "allow"

Return valid JSON using exactly this structure:

{
  "rules": [
    {
      "source": "student",
      "destination": "exam",
      "action": "block"
    }
  ],
  "needs_clarification": false,
  "clarification_question": ""
}

Important:
- Do not invent hosts.
- Do not invent network addresses.
- If the instruction is ambiguous, set needs_clarification to true.
- If clarification is needed, explain what is unclear in clarification_question.
- Do not guess when the instruction is unclear.
- Return JSON only. Do not include Markdown or explanations outside JSON.
- If the instruction does not clearly identify the source host, set needs_clarification to true.
- If the instruction does not clearly identify the destination host, set needs_clarification to true.
- If the instruction does not clearly specify whether access should be allowed or blocked, set needs_clarification to true.
- Never assume that "the server" means "exam".
- Never assume that "users" means "students".
- When in doubt, request clarification instead of generating firewall rules.
"""

def find_hosts(text):
    text = text.lower()
    matches = []

    for host, aliases in HOST_ALIASES.items():
        for alias in aliases:
            pattern = r"\b" + re.escape(alias) + r"\b"
            for m in re.finditer(pattern, text):
                matches.append((m.start(), m.end(), host))

    # Longest matches first, so "examination server" wins over "exam"
    matches.sort(key=lambda x: -(x[1] - x[0]))

    kept = []
    for start, end, host in matches:
        if all(end <= ks or start >= ke for ks, ke, _ in kept):
            kept.append((start, end, host))

    # Put them back in the order they appear in the sentence
    kept.sort()

    found = []
    for _, _, host in kept:
        if host not in found:
            found.append(host)

    return found

def find_actions(text):
    text = text.lower()
    found = set()

    for action, words in ACTION_WORDS.items():
        for word in words:
            pattern = r"\b" + re.escape(word) + r"\b"
            if re.search(pattern, text):
                found.add(action)

    return found

def has_negation(text):
    text = text.lower().replace("’", "'")

    for word in NEGATION_WORDS:
        pattern = r"\b" + re.escape(word) + r"\b"
        if re.search(pattern, text):
            return True

    return False

def check_intent_clarity(text):
    hosts = find_hosts(text)
    actions = find_actions(text)

    if not actions:
        return "Should access be allowed or blocked? Please state the action clearly."

    if has_negation(text):
        return "Your instruction contains a negation (not, except, don't...). Please rephrase it as a direct allow or block."

    if not hosts:
        return "Which hosts are involved? Please name them (student, teacher, portal, exam)."

    if "exam" not in hosts:
        return "Which server is the target? Currently only the examination server is supported."

    if len(hosts) < 2:
        return "Which group does this apply to (student, teacher, portal)?"

    return None

def parse_intent(user_intent):
    question = check_intent_clarity(user_intent)

    if question is not None:
        return {
            "rules": [],
            "needs_clarification": True,
            "clarification_question": question
        }

    # Try the primary DeepSeek model first
    if deepseek_llm is not None:
        try:
            print("[AI] Using DeepSeek V4.1 Flash...")
            response = deepseek_llm.invoke([
                ("system", SYSTEM_PROMPT),
                ("human", user_intent)
            ])
            return json.loads(response.content)

        except Exception as error:
            print("[AI] DeepSeek failed:", error)
            print("[AI] Switching to local Ollama fallback...")

    # Fallback to the local Ollama model
    try:
        print("[AI] Using Ollama llama3.2:3b...")
        response = ollama_llm.invoke([
            ("system", SYSTEM_PROMPT),
            ("human", user_intent)
        ])
        return json.loads(response.content)

    except Exception as error:
        raise RuntimeError(
            "Both DeepSeek and Ollama failed to generate a valid policy."
        ) from error

def main():
    print("=== Intent-Based Networking: AI Intent Parser ===")

    user_intent = input("\nEnter a network instruction: ")

    print("\nAI is interpreting your instruction...")

    try:
        result = parse_intent(user_intent)

        print("\nAI GENERATED POLICY:")
        print(json.dumps(result, indent=4))

    except json.JSONDecodeError:
        print("\nError: The AI did not return valid JSON.")

    except Exception as error:
        print(f"\nAn error occurred: {error}")


if __name__ == "__main__":
    main()
