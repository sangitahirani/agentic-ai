# calorie_tracker_local.py

import requests
import base64
import os

# -------------------------------
# LM Studio Config
# -------------------------------
LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"
MODEL_NAME = "llava-v1.5-7b-gpt4ocr-hf"  # your working model

# -------------------------------
# Encode Local Image
# -------------------------------
def encode_image(image_path):
    try:
        with open(image_path, "rb") as img:
            return base64.b64encode(img.read()).decode("utf-8")
    except Exception as e:
        print("❌ Error reading image:", e)
        return None

# -------------------------------
# Analyze Food Image
# -------------------------------
def analyze_food_image(image_path):
    print(f"\n📸 Analyzing image: {image_path}")

    base64_image = encode_image(image_path)

    if not base64_image:
        return "Image encoding failed."

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "You are a nutrition expert. Identify food items and estimate calories accurately."
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """
                        Analyze this food image and provide:
                        1. Food items detected
                        2. Estimated total calories
                        3. Macronutrients (protein, carbs, fats)
                        4. Portion size assumption
                        """
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }

    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(LM_STUDIO_URL, headers=headers, json=payload)

    if response.status_code != 200:
        raise Exception(f"LM Studio error: {response.text}")

    data = response.json()
    return data["choices"][0]["message"]["content"]

# -------------------------------
# CLI
# -------------------------------
def main():
    print("\n🍽️ Local AI Calorie Tracker (LM Studio + Vision)")
    print("--------------------------------------------------")

    while True:
        image_path = input("\nEnter image path (or 'exit'): ").strip()

        if image_path.lower() == "exit":
            print("👋 Exiting...")
            break

        if not os.path.exists(image_path):
            print("❌ File not found. Try again.")
            continue

        try:
            result = analyze_food_image(image_path)
            print("\n📊 Calorie Analysis:\n")
            print(result)

        except Exception as e:
            print(f"❌ Error: {str(e)}")

# -------------------------------
# Run
# -------------------------------
if __name__ == "__main__":
    main()