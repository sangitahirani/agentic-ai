import requests
import json
import base64

def encode_image_from_url(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        encoded = base64.b64encode(response.content).decode("utf-8")
        return encoded
    except Exception as e:
        print("Failed to download image:", e)
        return None

def main():
    image_url = input("Enter image URL: ")
    user_query = input("Enter your query: ")
    

    base64_image = encode_image_from_url(image_url)

    if not base64_image:
        print("Exiting due to image error.")
        return

    url = "http://localhost:1234/v1/chat/completions"

    payload = {
        "model": "llava-v1.5-7b-gpt4ocr-hf",   # Use exact model name from LM Studio
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_query},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.7
    }

    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 200:
        result = response.json()
        print("\nResponse:")
        print(result["choices"][0]["message"]["content"])
    else:
        print("Error:", response.status_code, response.text)

if __name__ == "__main__":
    main()
