import requests

startup_name = "ConnectGenius"
startup_concept = "An intelligent CRM system that uses AI to analyze customer interactions, predict needs, and automate personalized follow-ups."

# Define the core prompt for the LLMs
# We explicitly ask for HTML code and specify the file name 'index.html'
html_prompt = f"""
You are a helpful AI assistant acting as a front-end web developer.

Your task is to generate the complete HTML code for a simple, clean, and professional-looking landing page (index.html) for a new startup.

Startup Name: {startup_name}
Concept: {startup_concept}

Please generate ONLY the full HTML code, starting with <!DOCTYPE html> and ending with </html>.
Create a modern, visually appealing landing page with the following:

-- Include images in the code. Raw html code with inline css for styling.

1. A sleek header with the startup name in a bold, modern font and a compelling tagline
2. A hero section with a clear value proposition and call-to-action button
3. A features section highlighting 3-4 key benefits with icons or simple visuals
4. A "How it Works" section with numbered steps
5. A testimonials section with fictional customer quotes
6. A pricing section with at least two tiers
7. A professional footer with navigation links and social media icons

Use inline CSS for styling with a modern color palette (primary, secondary, and accent colors). 
Include responsive design elements, subtle animations, and whitespace for readability.
Emphasize AI capabilities, ease of use, and business benefits throughout the copy.
Focus on conversion-optimized marketing messages that highlight pain points and solutions.

Do not include any explanations before or after the code block. Just provide the raw HTML code.
"""


response = requests.post(
    "http://localhost:1234/api/v1/chat",
     headers={"Content-Type": "application/json"},
    json={"model": "google/gemma-3-4b", "input": html_prompt, "temperature": 0.0},
    timeout=120
)

response.raise_for_status()
data = response.json()
print("✅ Response received from model", data)
# Try standard chat format
output = data.get("output")

if isinstance(output, list) and len(output) > 0:
    first_item = output[0]
    
    if isinstance(first_item, dict):
        output = first_item.get("content", "")
    else:
        output = str(first_item)

# Remove markdown ```html ``` if present
if output.startswith("```"):
    output = output.replace("```html", "").replace("```", "").strip()

# Final validation
if not output or not output.startswith("<!DOCTYPE html>"):
    raise ValueError("❌ Model returned invalid HTML")

with open("index.html", "w", encoding="utf-8") as f:
    f.write(output)

print("✅ Landing page generated: index.html")