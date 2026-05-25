import json
import os
import re
import requests
from typing import Dict

# -----------------------------
# LM Studio Config
# -----------------------------
LM_STUDIO_URL = "http://localhost:1234/api/v1/chat"
MODEL_NAME = "google/gemma-3-4b"


# -----------------------------
# Call LM Studio
# -----------------------------
def call_llm(prompt: str, system_prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "system_prompt": system_prompt,
        "input": prompt,
        "temperature": 0.0  # IMPORTANT for JSON stability
    }

    response = requests.post(
        LM_STUDIO_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=120
    )

    response.raise_for_status()
    output = response.json()["output"]

    if isinstance(output, list):
        return output[0]["content"]

    return output


# -----------------------------
# Extract JSON safely
# -----------------------------
def extract_json(text: str) -> str:
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("No JSON object found")
    return match.group(0)


# -----------------------------
# Generate project with retry
# -----------------------------
def generate_project(prompt: str) -> Dict[str, str]:
    for attempt in range(2):
        llm_output = call_llm(prompt, SYSTEM_PROMPT)

        try:
            clean_json = extract_json(llm_output)
            return json.loads(clean_json)
        except Exception as e:
            print(f"⚠️ JSON parse failed (attempt {attempt + 1})")

    raise RuntimeError("❌ LLM failed to return valid JSON")


# -----------------------------
# Create files on disk
# -----------------------------
def create_project(folder_name: str, files: Dict[str, str]):
    os.makedirs(folder_name, exist_ok=True)

    for filename, content in files.items():
        path = os.path.join(folder_name, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    print(f"\n✅ Project created at ./{folder_name}")
    print("👉 Open index.html in browser\n")


# -----------------------------
# SYSTEM PROMPT (CRITICAL)
# -----------------------------
SYSTEM_PROMPT = """
You are a professional frontend developer AI agent.

STRICT RULES:
- Respond with ONLY valid raw JSON
- No explanations
- No markdown
- No backticks
- No comments outside code
- Response MUST start with { and end with }

Create a COMPLETE working TODO app using:
- HTML
- CSS  use Tailwind CSS framework
- Vanilla JavaScript


JSON FORMAT:
{
  "index.html": "<full html>",
  "style.css": "<full css>",
  "script.js": "<full js>"
}
"""


# -----------------------------
# MAIN
# -----------------------------
def main():
    print("\n🤖 Local Code Agent Ready")
    user_input = input("\nWhat do you want to build? → ")

    print("\n🧠 Generating project...\n")

    try:
        files = generate_project(user_input)
    except Exception as e:
        print(str(e))
        return

    create_project("todo-app", files)


if __name__ == "__main__":
    main()
