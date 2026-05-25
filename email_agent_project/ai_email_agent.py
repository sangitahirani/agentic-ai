import streamlit as st
import requests
import json

# 🔧 Config
MODEL = "google/gemma-3-4b"
URL = "http://localhost:1234/api/v1/chat"

st.set_page_config(page_title="Email Bot", layout="centered")

st.title("📧 AI Email Generator")

# Input
subject = st.text_input("Enter your request", placeholder="e.g. request leave for 2 days")

# Button
if st.button("Generate Email"):
    if not subject:
        st.warning("Please enter a request")
    else:
        prompt = f"""
        You are an expert professional email writer.

        Write a complete email for:
        "{subject}"

        Include:
        - Subject
        - Greeting
        - Body
        - Closing

        Return only the final email.
        """

        try:
            response = requests.post(
                URL,
                headers={"Content-Type": "application/json"},
                json={
                    "model": MODEL,
                    "input": prompt,
                    "stream": True
                },
                stream=True,
                timeout=120
            )

            if response.status_code != 200:
                st.error("API Error")
            else:
                output_box = st.empty()
                output_box.markdown("⏳ Generating email...")
                full_text = ""

                for line in response.iter_lines():
                    if not line:
                        continue

                    decoded = line.decode("utf-8").strip()

                    if decoded.startswith("data:"):
                        decoded = decoded.replace("data:", "").strip()

                    if not decoded:
                        continue

                    try:
                        data = json.loads(decoded)

                        if "output" in data:
                            content = data["output"][0].get("content", "")

                            # Only append new text
                            new_text = content[len(full_text):]
                            full_text = content
                            print("Received chunk:", new_text)
                            output_box.markdown(f"```\n{full_text}\n```")

                    except json.JSONDecodeError:
                        continue

        except Exception as e:
            st.error(f"Error: {e}")