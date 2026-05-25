from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("GEMINI_API_KEY"),base_url="https://api.generativeai.google/v1beta2/")

# Make a chat completion request
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "user", "content": "Explain how AI works in simple terms."}
    ]
)
# Print the response
print(response.choices[0].message['content'])