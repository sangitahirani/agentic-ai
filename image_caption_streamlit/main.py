import requests
import base64
from io import BytesIO

class ImageCaptionAgent:
    def __init__(self):
        self.url = "http://localhost:1234/v1/chat/completions"
        self.model = "llava-v1.5-7b-gpt4ocr-hf"

    def encode_image(self, image_input):
        try:
            # ✅ Case 1: URL
            if isinstance(image_input, str):
                response = requests.get(image_input, timeout=10)
                response.raise_for_status()
                return base64.b64encode(response.content).decode("utf-8")

            # ✅ Case 2: PIL Image (Streamlit upload)
            else:
                buffer = BytesIO()
                image_input.save(buffer, format="JPEG")
                return base64.b64encode(buffer.getvalue()).decode("utf-8")

        except Exception as e:
            print("❌ Image encoding failed:", e)
            return None

    def generate_caption(self, image_input):
        base64_image = self.encode_image(image_input)

        if not base64_image:
            return "Image error"

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Generate Instagram caption with emojis and hashtags"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
        }

        response = requests.post(self.url, json=payload)

        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        return f"Error: {response.text}"