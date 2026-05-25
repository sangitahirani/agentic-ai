
import json
from google import genai

client = genai.Client(api_key="AIzaSyCB7Jle43f2bwzGqvsA5ASS8hjp75frpso")

SYSTEM_PROMPT = """
You are an autonomous AI agent.

Follow this loop strictly:
START → PLAN → ACT → REFLECT

Rules:
- Respond ONLY in valid JSON
- Execute ONE step at a time
- Do NOT reveal internal chain-of-thought
- ACT must produce the final solution
- REFLECT must validate correctness or suggest improvements

Output format:
{
  "step": "START | PLAN | ACT | REFLECT",
  "content": "text here"
}
"""

def run_agent(user_task):
    # Initial conversation seed
    conversation = (
        f"Task: {user_task}\n"
        "Begin with the START step."
    )

    while True:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=conversation,
            config={
                "system_instruction": SYSTEM_PROMPT,
                    "response_mime_type": "application/json"
            }
        )

        parsed = json.loads(response.text)
        step = parsed["step"]
        content = parsed["content"]

        emoji = {
            "START": "🟢",
            "PLAN": "🧠",
            "ACT": "⚙️",
            "REFLECT": "🔍"
        }.get(step, "➡️")

        print(f"{emoji} {step}")
        print(content, "\n")

        # ✅ Stop only when REFLECT is reached
        if step == "REFLECT":
            print("✅ Agent completed successfully.")
            break

        # Feed context back to the model
        conversation = (
            f"Previous step: {step}\n"
            f"Previous output: {content}\n"
            f"Proceed to the next step ONLY."
        )

if __name__ == "__main__":
    task = input("📝 Enter your task: ")
    run_agent(task)
