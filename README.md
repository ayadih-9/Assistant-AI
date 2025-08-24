# mAIstro

mAIstro is an advanced AI-powered personal assistant and memory agent designed to help users manage their tasks, profile information, and preferences with long-term and short-term memory capabilities. Built with [LangChain](https://langchain.dev/), [Trustcall](https://github.com/langchain-ai/trustcall), and [Gradio](https://gradio.app/), mAIstro provides a conversational interface for seamless interaction and intelligent memory management.

---

## Features

- **Conversational Chatbot Interface:**  
  Interact with mAIstro through a user-friendly chat interface powered by Gradio.

- **Personalized Memory Management:**  
  mAIstro maintains three types of long-term memory:
  - **User Profile:** Stores general information about the user (name, location, job, connections, interests).
  - **ToDo List:** Tracks tasks, deadlines, solutions, and status.
  - **Instructions:** Remembers user preferences for how tasks should be managed.

- **Automatic Memory Updates:**  
  The agent intelligently decides when to update profile, ToDo, or instructions based on the conversation, using Trustcall’s tool extraction and LangChain’s graph-based workflow.

- **Long-Term and Short-Term Memory:**  
  - **Long-Term Memory:** Uses `InMemoryStore` to persist user data across sessions and threads.
  - **Short-Term Memory:** Uses `MemorySaver` for session-specific context, enabling multi-turn conversations.

- **Parallel Tool Calling:**  
  Trustcall enables parallel updates to different memory types, ensuring efficient and accurate memory management.

- **Task Reasoning:**  
  The agent reasons about your messages, updates memories as needed, and responds naturally, confirming ToDo updates when appropriate.

---


## Getting Started

1. **Install Dependencies:**
   ```bash
   uv sync
   ```

2. **Set Environment Variables:**  
   Add your API keys to the `.env` file (OpenAI, LangSmith, etc.).

3. **Run the Gradio App:**
   ```bash
   uv run gradio_app.py
   ```

4. **Interact:**  
   Open the provided link in your browser and start chatting!

---

## Example Use Cases

- Track and update your daily tasks and deadlines.
- Store and retrieve personal information and preferences.
- Get personalized suggestions based on your profile and ToDo list.
- Update instructions for how you want tasks managed.

---

## Memory Management Details

- **Long-Term Memory:**  
  All user data (profile, tasks, instructions) is stored in a persistent memory store, allowing mAIstro to remember you across sessions.

- **Short-Term Memory:**  
  Session-specific context is managed with a checkpointer, enabling multi-turn reasoning and updates within a conversation thread.

- **Automatic Updates:**  
  The agent uses Trustcall to extract relevant information and update memories without explicit user commands.

---

**mAIstro: Your AI-powered memory companion for life and productivity.**