import gradio as gr
import requests

# -------------------------------
# LM Studio Config
# -------------------------------
LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"
MODEL_NAME = "phi-3.1-mini-4k-instruct"  # or any text model you loaded

# -------------------------------
# Emergency Check
# -------------------------------
def emergency_check(symptoms):
    red_flags = ["chest pain", "difficulty breathing", "unconscious", "severe bleeding"]
    for flag in red_flags:
        if flag in symptoms.lower():
            return "🚨 Emergency: Seek immediate medical attention!"
    return None

# -------------------------------
# Health Assistant (Local LLM)
# -------------------------------
def health_assistant(age, gender, duration, symptoms):

    # 🚨 Step 1: Emergency filter
    alert = emergency_check(symptoms)
    if alert:
        return alert

    prompt = f"""
You are a helpful medical assistant (NOT a doctor).

Patient Details:
- Age: {age}
- Gender: {gender}
- Symptoms: {symptoms}
- Duration: {duration}

Tasks:
1. List possible conditions (not diagnosis)
2. Give general care advice (no prescription medicines)
3. Mention warning signs
4. Suggest when to see a doctor
5. prescribe medicines

Rules:
- prescribe medicines
- Keep response simple
"""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": "You are a safe and helpful health assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.4,
        "max_tokens": 400
    }

    headers = {
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(LM_STUDIO_URL, headers=headers, json=payload)

        if response.status_code != 200:
            return f"❌ Error: {response.text}"

        data = response.json()
        return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"❌ Connection error: {str(e)}"


# -------------------------------
# Gradio UI
# -------------------------------
app = gr.Interface(
    fn=health_assistant,
    inputs=[
        gr.Number(label="Age"),
        gr.Radio(["Male", "Female", "Other"], label="Gender"),
        gr.Textbox(label="Duration (e.g., 2 days)"),
        gr.Textbox(label="Describe your symptoms")
    ],
    outputs="text",
    title="🩺 Local AI Health Assistant",
    description="Runs fully on local LLM (LM Studio). No external APIs. Not medical advice."
)

app.launch(share=True)