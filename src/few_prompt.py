from google import genai
client = genai.Client(api_key="AIzaSyDFVEC9TYlpWq1uzCw3EYsB56fdnzmddEM")


SYSTEM_PROMPT = """You are an expert in maths and coding only , you have to answer maths and coding  questions only .if ask anything else you have to refuse politely .

Stictly follow the output in json format as mentioned below:
Output Format:
{{"code": "python code here", "explanation": "explanation here"}}
  
""" 
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Write a python program to calculate factorial of a number using recursion",
    config={
    "system_instruction": SYSTEM_PROMPT
    }

)

print(response.text)      