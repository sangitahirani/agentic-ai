from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
import requests
import re

# ----------------------------
# LLM Setup (LM Studio)
# ----------------------------
llm = ChatOpenAI(
    model="google/gemma-3-4b",
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

# ----------------------------
# Weather API Key
# ----------------------------
WEATHER_API_KEY = "YOUR_OPENWEATHER_API_KEY"

# ----------------------------
# State Definition
# ----------------------------
class State(TypedDict):
    messages: Annotated[list, add_messages]


# ----------------------------
# Chatbot Node
# ----------------------------
def chatbot(state: State):
    print("Chatbot node executed")
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


# ----------------------------
# Router Function (Check USER message, not LLM)
# ----------------------------
def route_decision(state: State):
    print("Routing decision executed")

    user_message = state["messages"][0].content.lower()

    if "weather" in user_message or "temperature" in user_message:
        return "weather"
    elif "math" in user_message or "calculate" in user_message:
        return "math"
    else:
        return "general"


# ----------------------------
# Extract City Function
# ----------------------------
def extract_city(text):
    match = re.search(r"in ([a-zA-Z\s]+)", text.lower())
    if match:
        return match.group(1).strip()
    return None


# ----------------------------
# Weather Node (REAL API CALL)
# ----------------------------
def weather_node(state: State):
    print("Weather node executed")

    user_message = state["messages"][0].content
    city = extract_city(user_message)

    if not city:
        return {
            "messages": [
                AIMessage(content="Please specify the city. Example: weather in London")
            ]
        }

    url = f"https://wttr.in/{city}?format=j1"

    response = requests.get(url)
    data = response.json()

    if data.get("cod") != 200:
        return {
            "messages": [
                AIMessage(content=f"Could not fetch weather for {city}. Please check city name.")
            ]
        }

    temp = data["main"]["temp"]
    description = data["weather"][0]["description"]
    humidity = data["main"]["humidity"]

    return {
        "messages": [
            AIMessage(
                content=f"🌤 Weather in {city.title()}:\n"
                        f"Temperature: {temp}°C\n"
                        f"Condition: {description}\n"
                        f"Humidity: {humidity}%"
            )
        ]
    }


# ----------------------------
# Math Node
# ----------------------------
def math_node(state: State):
    print("Math node executed")
    return {
        "messages": [
            AIMessage(content="🧮 Math feature activated!")
        ]
    }


# ----------------------------
# General Node
# ----------------------------
def general_node(state: State):
    print("General node executed")
    return {
        "messages": [
            AIMessage(content="💬 General conversation flow.")
        ]
    }


# ----------------------------
# Build Graph
# ----------------------------
graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("weather_node", weather_node)
graph_builder.add_node("math_node", math_node)
graph_builder.add_node("general_node", general_node)

graph_builder.add_edge(START, "chatbot")

graph_builder.add_conditional_edges(
    "chatbot",
    route_decision,
    {
        "weather": "weather_node",
        "math": "math_node",
        "general": "general_node",
    }
)

graph_builder.add_edge("weather_node", END)
graph_builder.add_edge("math_node", END)
graph_builder.add_edge("general_node", END)

graph = graph_builder.compile()

# ----------------------------
# Ask User for Input
# ----------------------------
user_query = input("\nAsk something: ")

result = graph.invoke(
    {
        "messages": [HumanMessage(content=user_query)]
    }
)

print("\nFinal Conversation:\n")

for msg in result["messages"]:
    print(f"{msg.type.upper()}: {msg.content}")
