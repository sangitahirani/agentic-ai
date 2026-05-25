import requests

class FactCheckerAgent:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/chat"
        self.model = "gemma:2b"

    def ask_llm(self, prompt):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False  # 👈 IMPORTANT
        }

        res = requests.post(self.ollama_url, json=payload)
        try:
            data = res.json()
        except Exception:
            return f"Invalid response: {res.text}"

        # ✅ Handle error case
        if "error" in data:
            return f"Ollama error: {data['error']}"

        # ✅ Safe access
        return data.get("message", {}).get("content", "No response from model")
    
    def search_wikipedia(self, query):
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + query.replace(" ", "_")
        try:
            res = requests.get(url)
            if res.status_code == 200:
                return res.json().get("extract", "")
        except:
            pass
        return "No reliable data found"

    def fact_check(self, claim):
        # Step 1: extract keywords
        keywords = self.ask_llm(f"Extract main topic from: {claim}")

        # Step 2: get reference info
        wiki_data = self.search_wikipedia(keywords)

        # Step 3: verify
        verdict_prompt = f"""
        Claim: {claim}

        Reference:
        {wiki_data}

        Is the claim true, false, or uncertain?
        Give short explanation.
        """

        verdict = self.ask_llm(verdict_prompt)
        return verdict


# Usage
agent = FactCheckerAgent()
print(agent.fact_check("Jaipur is the capital of Rajasthan."))