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

# Session state for chat and logs
chat_history = []
todo_logs = []
config = {"configurable": {"thread_id": "1", "user_id": "Rayen"}}

def chat_interface(user_input, chat_history_state, todo_logs_state):
    # Prepare state and config
    state = {"messages": chat_history_state + [HumanMessage(content=user_input)]}
    config = RunnableConfig(configurable={"user_id": user_id, "thread_id": thread_id})

    # Run the graph for the conversation
    graph_result = graph.invoke(state, config)
    # Extract messages from the graph result
    new_messages = graph_result["messages"]

    # Find ToDo update logs in the graph result
    for msg in new_messages[len(chat_history_state):]:
        if isinstance(msg, dict) and msg.get("role") == "tool" and "todo" in msg.get("content", "").lower():
            todo_logs_state.append(msg["content"])

    # Update chat history
    chat_history_state.extend(new_messages[len(chat_history_state):])

    # Prepare chat display
    chat_display = []
    for msg in chat_history_state:
        if hasattr(msg, "content"):
            chat_display.append(("AI", msg.content))
        elif isinstance(msg, dict) and "content" in msg:
            chat_display.append(("Tool", msg["content"]))
        else:
            chat_display.append(("User", str(msg)))

    return chat_display, todo_logs_state, chat_history_state, todo_logs_state

with gr.Blocks() as demo:
    gr.Markdown("# mAIstro Chatbot")
    with gr.Row():
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(label="Chat", height=400)
            user_input = gr.Textbox(label="Type your message", scale=1)
            send_btn = gr.Button("Send")
        with gr.Column(scale=1):
            todo_log_panel = gr.Markdown("### ToDo Update Logs")
            todo_logs_box = gr.Textbox(label="ToDo Logs", lines=15, interactive=False)

    # State variables
    chat_history_state = gr.State([])
    todo_logs_state = gr.State([])

    def update_ui(user_input, chat_history_state, todo_logs_state):
        chat_display, todo_logs, new_chat_history, new_todo_logs = chat_interface(
            user_input, chat_history_state, todo_logs_state
        )
        # Format chat for gr.Chatbot
        formatted_chat = [[role, content] for role, content in chat_display]
        formatted_logs = "\n\n".join(todo_logs)
        return formatted_chat, formatted_logs, new_chat_history, new_todo_logs

    send_btn.click(
        update_ui,
        inputs=[user_input, chat_history_state, todo_logs_state],
        outputs=[chatbot, todo_logs_box, chat_history_state, todo_logs_state],
    )

if __name__ == "__main__":
        demo.launch()
