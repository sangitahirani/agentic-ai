import json
import requests
import re

LM_STUDIO_URL = "http://localhost:1234/api/v1/chat"


# ----------------------------------
# Weather Tool (wttr.in)
# ----------------------------------
def getWeather(location: str) -> str:
    url = f"https://wttr.in/{location}?format=j1"
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    data = response.json()
    current = data["current_condition"][0]

    print("current",current)
    return (
        f"Weather in {location}:\n"
        f"Temperature: {current['temp_C']}°C\n"
        f"Condition: {current['weatherDesc'][0]['value']}\n"
        f"Humidity: {current['humidity']}%\n"
        f"Wind Speed: {current['windspeedKmph']} km/h"
    )


# ----------------------------------
# Call LM Studio
# ----------------------------------
def call_llm(user_input: str, system_prompt: str = "") -> str:
    payload = {
        "model": "google/gemma-3-4b",
        "system_prompt": system_prompt,
        "input": user_input,
    }

    response = requests.post(
        LM_STUDIO_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        #  proxies={"http": None, "https": None},
        timeout=120
    )

    response.raise_for_status()
    data = response.json()["output"]

    # 🔑 FIX: handle list OR string
    if isinstance(data, list):
        return data[0]["content"]
    return data



# ----------------------------------
# Main logic (client-side tools)
# ----------------------------------
def main():
    user_query = input("Ask something (e.g. 'Weather in Goa'): ")

    system_prompt = (
        "If the user asks about weather, extract the city name "
        "and respond ONLY with: WEATHER:<city>"
    )

    llm_output = call_llm(user_query, system_prompt)
    print("\n🤖 LLM Output:")
    print(llm_output)
    # Tool routing
    if llm_output.startswith("WEATHER:"):
        city = llm_output.replace("WEATHER:", "").strip()

        weather_result = getWeather(city)

        final_answer = call_llm(
            weather_result,
            system_prompt="Explain the weather to the user clearly."
        )

        print("\n🤖 Assistant:")
        print(final_answer)
    else:
        print("\n🤖 Assistant:")
        print(llm_output)


if __name__ == "__main__":
    main()
