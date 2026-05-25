import requests
import json

def main():
    user_query = input("Please enter your query: ")

    url = "http://localhost:1234/api/v1/chat"

    payload = {
        "model": "google/gemma-3-4b",
        "system_prompt": "You answer only in rhymes.",
        "input": user_query,
    }

    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(url, headers=headers, data=json.dumps(payload))

    if response.status_code == 200:
        result = response.json()
        print(result.get("output", result))
    else:
        print("Error:", response.status_code, response.text)


if __name__ == "__main__":
    main()
