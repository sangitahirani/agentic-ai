import os
import json
import requests
import pyttsx3
import speech_recognition as sr
from dotenv import load_dotenv
load_dotenv()

# -----------------------------
# Local LLM (LM Studio)
# -----------------------------
LM_STUDIO_URL = "http://localhost:1234/api/v1/chat"
MODEL_NAME = "google/gemma-3-4b"

SYSTEM_PROMPT = """You are an expert voice agent. Keep responses short, natural and conversational.
Do not invent personal details. Speak as if talking to the user directly.
"""

# -----------------------------
# Local Text-to-Speech (pyttsx3)
# -----------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 185)     # speed
engine.setProperty("volume", 0.9)   # volume

def speak(text: str):
    if not text:
        return
    engine.say(text)
    engine.runAndWait()

# -----------------------------
# LLM Caller with history
# -----------------------------
def call_llm_with_history(history, system_prompt: str) -> str:
    """
    history: list of dicts like [{"role":"user","content":"..."},{"role":"assistant","content":"..."}]
    We’ll convert to a single prompt string since LM Studio’s simple API expects 'input' + 'system_prompt'.
    """
    # You can also change LM Studio to an OpenAI-compatible endpoint and send messages directly.
    conversation = []
    for turn in history:
        role = turn.get("role", "user")
        content = turn.get("content", "")
        conversation.append(f"{role.upper()}: {content}")
    prompt = "\n".join(conversation[-12:])  # last N turns to keep within context

    payload = {
        "model": MODEL_NAME,
        "system_prompt": system_prompt,
        "input": prompt,
        "temperature": 0.2,
    }

    resp = requests.post(
        LM_STUDIO_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=120
    )
    resp.raise_for_status()
    output = resp.json().get("output")
    if isinstance(output, list) and output:
        return output[0].get("content", "").strip()
    return (output or "").strip()

def transcribe_google(audio) -> str:
    r = sr.Recognizer()
    try:
        text = r.recognize_google(audio)
        return text.strip()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print("Speech Recognition error:", e)
        return ""

def main():
    r = sr.Recognizer()
    history = []  # rolling chat memory

    print("🎤 Conversational AI ready. Press Enter to record a turn (say 'exit' to quit).")
    while True:
        _ = input("\nPress Enter to talk (or type 'exit' to quit): ").strip()
        if _.lower() in ("exit", "quit"):
            break

        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.4)
            print("🔴 Listening...")
            audio = r.listen(source)
            print("🧠 Transcribing...")
        user_text = transcribe_google(audio)
        if not user_text:
            print("Didn’t catch that—please try again.")
            speak("Sorry, I didn't catch that.")
            continue

        print("You:", user_text)
        history.append({"role": "user", "content": user_text})

        try:
            assistant_text = call_llm_with_history(history, SYSTEM_PROMPT)
        except requests.exceptions.RequestException as e:
            print("LLM error:", e)
            speak("I encountered an error calling the model.")
            continue

        print("Assistant:", assistant_text)
        speak(assistant_text)
        history.append({"role": "assistant", "content": assistant_text})

if __name__ == "__main__":
    main()