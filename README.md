# 💬 AI Friend Chat Pro (WebChat Pro)

AI Friend Chat Pro is a fully-featured, highly customizable conversational AI web application built with [Streamlit](https://streamlit.io/) and powered by [Groq's](https://groq.com/) ultra-fast LLM inference. 

Designed to mimic the UI/UX of native messaging apps, it allows users to create custom AI contacts with distinct personalities, chat with them seamlessly, and manage chat data locally using SQLite.

## ✨ Features

* **🎨 Native App UI/UX:** Custom CSS injection provides a polished, WhatsApp-style chat interface with responsive message bubbles, custom scrollbars, and seamless Light/Dark mode adaptation.
* **🧠 Custom AI Personalities:** Add new contacts and define their exact "AI Personality Profile" (system prompt) to tailor how they respond to you.
* **⚡ Ultra-Fast AI:** Integrated with the Groq API (using the `llama-3.1-8b-instant` model by default) for near-instantaneous replies.
* **💾 Persistent Local Storage:** Uses a robust SQLite database (`ai_whatsapp_pro.db`) to locally save users, contacts, and full chat histories.
* **📎 Media Handling:** Supports uploading and attaching media files and images directly into the chat flow.
* **🛠️ Built-in AI Tools:** * **Summarize:** Instantly generate bulleted summaries of long conversations.
    * **Translate:** Translate the last 5 messages into multiple languages (Spanish, French, Japanese, German, Hindi).
* **🔍 Search & Export:** Easily search your chat history by keyword, export conversations to CSV, or clear chat logs with a single click.

## 🛠️ Tech Stack

* **Frontend & Backend:** [Python](https://www.python.org/) + [Streamlit](https://streamlit.io/)
* **Database:** SQLite3 (Standard Python Library)
* **AI Integration:** Groq Python SDK (`groq`)
* **Data Handling:** Pandas (`pandas`)

## 🚀 Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.8+ installed on your machine. You will also need a free API key from [GroqCloud](https://console.groq.com/).

### 2. Clone the Repository
```bash
git clone [https://github.com/yourusername/ai-friend-chat-pro.git](https://github.com/yourusername/ai-friend-chat-pro.git)
cd ai-friend-chat-pro
