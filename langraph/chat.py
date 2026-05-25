from dotenv import load_dotenv
load_dotenv()
from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START,END
from langchain.chat_models import init_chat_model

llm = init_chat_model(model="google/gemma-3-4b", model_provider="openai", base_url="http://localhost:1234/v1")

class State(TypedDict):
    """State of the chat."""
    messages: Annotated[list,add_messages]
    
def chatbot(state: State):
    print("Chatbot node executed!")
    response = llm.invoke(state.get("messages"))
    return {"messages": [response]}
    
def samplenode(state: State):
    print("Sample node executed!")
    return {"messages": ["Sample messages appended!"]}
    
graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("samplenode", samplenode)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", "samplenode")
graph_builder.add_edge("samplenode", END)

graph = graph_builder.compile()

updated_state = graph.invoke(State(messages=["Hello, chatbot!"]))
print("Updated state after graph execution:")
print(updated_state)