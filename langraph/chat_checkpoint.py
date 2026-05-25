from dotenv import load_dotenv
load_dotenv()

from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.mongodb import MongoDBSaver
from pymongo import MongoClient
llm = init_chat_model(
    model="google/gemma-3-4b",
    model_provider="openai",
    base_url="http://localhost:1234/v1"
)

class State(TypedDict):
    messages: Annotated[list, add_messages]

def chatbot(state: State):
    print("Chatbot node executed!")
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

# ✅ Create checkpointer OUTSIDE context manager
DB_URI = "mongodb://admin:admin@localhost:27017"
client = MongoClient(DB_URI)
checkpointer = MongoDBSaver(
    client=client,
    db_name="langraph",
    collection_name="chat_checkpoints"
)

graph = graph_builder.compile(checkpointer=checkpointer)

config = {
    "configurable": {
        "thread_id": "john_doe",
    }
}

updated_state = graph.invoke(
    {"messages": [{"role": "user", "content": "you know who I am?"}]},
    config=config
)

print("Updated state after graph execution:")

print("\n==============================")
print("🤖 Assistant Response:")
print("==============================")
print(updated_state["messages"][-1].content)
print("==============================\n")
