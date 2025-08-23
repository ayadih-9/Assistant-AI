import gradio as gr
from langchain_core.messages import HumanMessage
from langgraph.store.memory import InMemoryStore
from langchain_core.runnables import RunnableConfig
import getpass
import uuid

# Import main functions and model from AiDo.py
from AiDo import (
    MessagesState,
    task_mAIstro,
    update_todos,
    update_profile,
    update_instructions,
    route_message

)
from langgraph.graph import StateGraph, MessagesState, END, START
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from langgraph.checkpoint.memory import MemorySaver


builder = StateGraph(MessagesState)

# Define the flow of the memory extraction process
builder.add_node(task_mAIstro)
builder.add_node(update_todos)
builder.add_node(update_profile)
builder.add_node(update_instructions)
builder.add_edge(START, "task_mAIstro")
builder.add_conditional_edges("task_mAIstro", route_message)
builder.add_edge("update_todos", "task_mAIstro")
builder.add_edge("update_profile", "task_mAIstro")
builder.add_edge("update_instructions", "task_mAIstro")

# Store for long-term (across-thread) memory
across_thread_memory = InMemoryStore()

# Checkpointer for short-term (within-thread) memory
within_thread_memory = MemorySaver()

# We compile the graph with the checkpointer and store
graph = builder.compile(checkpointer=within_thread_memory, store=across_thread_memory)

# Initialize memory store and user_id
store = InMemoryStore()
user_id = getpass.getuser() + "_" + str(uuid.uuid4())
thread_id = user_id  # Use user_id as thread_id for simplicity

# Session state for chat
chat_history = []

def chat_interface(user_input, chat_history_state):
    # Add user message to history
    chat_history_state.append({"role": "user", "content": user_input})

    # Prepare state and config for the graph
    state = {
        "messages": [
            HumanMessage(content=msg["content"])
            for msg in chat_history_state
            if msg["role"] == "user" or msg["role"] == "ai"
        ]
    }
    config = RunnableConfig(configurable={"user_id": user_id, "thread_id": thread_id})

    # Run the graph for the conversation
    graph_result = graph.invoke(state, config)
    new_messages = graph_result["messages"]

    # Only add AI messages (not tool messages) to history
    for msg in new_messages[len([m for m in chat_history_state if m["role"] == "user"]):]:
        # Accept only AIMessage or dicts with role "assistant"
        if hasattr(msg, "type") and msg.type == "ai":
            chat_history_state.append({"role": "ai", "content": msg.content})
        elif hasattr(msg, "role") and msg.role == "assistant":
            chat_history_state.append({"role": "ai", "content": msg.content})
        elif isinstance(msg, dict) and msg.get("role") == "assistant":
            chat_history_state.append({"role": "ai", "content": msg["content"]})
        # Ignore tool messages and others

    # Prepare chat display for Gradio Chatbot: (user, ai) pairs
    formatted_chat = []
    user_buffer = None
    for entry in chat_history_state:
        if entry["role"] == "user":
            user_buffer = entry["content"]
        elif entry["role"] == "ai":
            formatted_chat.append([user_buffer if user_buffer else "", entry["content"]])
            user_buffer = None
    # If last message is user and no AI response, show it alone
    if user_buffer is not None:
        formatted_chat.append([user_buffer, ""])

    return formatted_chat, chat_history_state

with gr.Blocks() as demo:
    gr.Markdown("# mAIstro Chatbot")
    with gr.Row():
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(label="Chat", height=400)
            user_input = gr.Textbox(label="Type your message", scale=1)
            send_btn = gr.Button("Send")

    # State variable
    chat_history_state = gr.State([])

    def update_ui(user_input, chat_history_state):
        formatted_chat, new_chat_history = chat_interface(
            user_input, chat_history_state
        )
        return formatted_chat, new_chat_history

    send_btn.click(
        update_ui,
        inputs=[user_input, chat_history_state],
        outputs=[chatbot, chat_history_state],
    )

if __name__ == "__main__":
        demo.launch()
