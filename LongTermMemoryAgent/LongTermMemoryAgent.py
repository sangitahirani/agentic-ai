import json
import os

class LongTermMemoryAgent:
    def __init__(self, memory_file="memory.json"):
        self.memory_file = memory_file
        self.memory = self.load_memory()

    def load_memory(self):
        if os.path.exists(self.memory_file):
            with open(self.memory_file, "r") as f:
                return json.load(f)
        return {}

    def save_memory(self):
        with open(self.memory_file, "w") as f:
            json.dump(self.memory, f)

    def respond(self, user_input):
        user_input_lower = user_input.lower()

        # Store user name
        if "my name is" in user_input_lower:
            name = user_input.split("is")[-1].strip()
            self.memory["name"] = name
            self.save_memory()
            return f"Got it, I’ll remember your name: {name}"

        # Use stored memory
        if "email" in user_input_lower:
            name = self.memory.get("name", "User")
            return f"""Dear Sir/Madam,

I am {name}. I would like to request leave.

Regards,
{name}"""

        return "How can I help you?"


# -------- Interactive Loop --------
agent = LongTermMemoryAgent()

print("🤖 AI Agent (type 'exit' to quit)\n")

while True:
    user_input = input("You: ")

    if user_input.lower() in ["exit", "quit"]:
        print("👋 Goodbye!")
        break

    response = agent.respond(user_input)
    print("Agent:", response)