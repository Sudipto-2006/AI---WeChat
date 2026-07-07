import streamlit as st
from datetime import datetime
import sqlite3
import os
import pandas as pd
from groq import Groq

# Configure the Streamlit page
st.set_page_config(
    page_title="AI Friend Chat Pro", 
    page_icon="💬", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 🎨 CUSTOM UI/UX CSS INJECTION
# ==========================================
st.markdown("""
<style>
    /* App Background Pattern */
    .stApp {
        /* Standard subtle chat background pattern */
        background-image: url("https://user-images.githubusercontent.com/15075759/28719144-86dc0f70-73b1-11e7-911d-60d70fcded21.png");
        background-color: #e5ddd5; /* Light mode base color */
        background-blend-mode: multiply;
        background-attachment: fixed;
    }

    /* Hide default Streamlit elements for a native app feel */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Custom thin scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(136, 136, 136, 0.5); border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(85, 85, 85, 0.8); }

    /* Chat bubble layout */
    .msg-row {
        display: flex;
        margin-bottom: 15px;
        width: 100%;
        animation: fadeIn 0.3s ease-in-out;
    }
    .msg-row.user { justify-content: flex-end; }
    .msg-row.friend { justify-content: flex-start; }

    /* General bubble styling */
    .msg-bubble {
        max-width: 75%;
        padding: 12px 18px;
        border-radius: 20px;
        font-size: 15px;
        line-height: 1.5;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        position: relative;
    }
    
    /* User Message Bubble */
    .msg-bubble.user {
        background: linear-gradient(135deg, #007AFF 0%, #0056b3 100%);
        color: white;
        border-bottom-right-radius: 4px;
    }
    
    /* Friend Message Bubble (Light Mode Default) */
    .msg-bubble.friend {
        background: #ffffff;
        color: #202124;
        border: 1px solid #e6e6e6;
        border-bottom-left-radius: 4px;
    }

    /* Meta text (sender name & time) */
    .msg-sender { font-size: 11px; font-weight: 600; margin-bottom: 4px; letter-spacing: 0.5px; }
    .msg-time { font-size: 10px; text-align: right; margin-top: 6px; }
    
    .msg-bubble.user .msg-sender { color: #e0f0ff; }
    .msg-bubble.user .msg-time { color: #cce4ff; }
    
    .msg-bubble.friend .msg-sender { color: #666; }
    .msg-bubble.friend .msg-time { color: #999; }

    /* Media Image Styling */
    .msg-media {
        max-width: 100%;
        border-radius: 12px;
        margin-top: 5px;
    }

    /* Dark Mode Auto-Adaptation */
    @media (prefers-color-scheme: dark) {
        .stApp {
            background-color: #0b141a; /* Dark mode base color */
            background-blend-mode: soft-light;
        }
        .msg-bubble.friend {
            background: #202c33;
            color: #f1f1f1;
            border: 1px solid #111b21;
            box-shadow: 0 2px 5px rgba(0,0,0,0.3);
        }
        .msg-bubble.friend .msg-sender { color: #aaaaaa; }
        .msg-bubble.friend .msg-time { color: #888888; }
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(5px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
""", unsafe_allow_html=True)


# Database File
DB_FILE = "ai_whatsapp_pro.db"
UPLOAD_DIR = "uploads"

# Ensure upload directory exists for Media Sharing
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

def init_db():
    """Initialize advanced SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (phone TEXT PRIMARY KEY, name TEXT NOT NULL, status TEXT DEFAULT 'Available')''')
    c.execute('''CREATE TABLE IF NOT EXISTS friends (id INTEGER PRIMARY KEY AUTOINCREMENT, user_phone TEXT, friend_phone TEXT, friend_name TEXT NOT NULL, personality TEXT NOT NULL, is_pinned BOOLEAN DEFAULT 0, is_archived BOOLEAN DEFAULT 0, FOREIGN KEY(user_phone) REFERENCES users(phone))''')
    c.execute('''CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT NOT NULL, sender TEXT NOT NULL, text TEXT NOT NULL, media_path TEXT, time TEXT NOT NULL, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

init_db()

# Session State Initialization
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'phone_number' not in st.session_state: st.session_state.phone_number = ""
if 'user_name' not in st.session_state: st.session_state.user_name = ""
if 'current_chat_friend_id' not in st.session_state: st.session_state.current_chat_friend_id = None

def get_ai_response(prompt, system_context, api_key, model="llama-3.1-8b-instant"):
    """Generates a response using Groq"""
    if not api_key:
        return "🤖 [System Notice: Provide a Groq API Key in the sidebar.]"
    try:
        client = Groq(api_key=api_key)
        chat_completion = client.chat.completions.create(
            messages=[{"role": "system", "content": system_context}, {"role": "user", "content": prompt}],
            model=model, temperature=0.7, max_tokens=250
        )
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        return f"😅 Error connecting to AI brain: {str(e)}"

# --- SIDEBAR: SETTINGS & SECURITY ---
st.sidebar.markdown("### ⚙️ App Settings")
API_KEY = st.sidebar.text_input("🔑 Groq API Key", type="password")
st.sidebar.caption("Required for AI Chat, Translation, and Summaries.")
st.sidebar.divider()

# --- UI SCREENS ---
if not st.session_state.logged_in:
    # Adding a container with a background color for the login screen to ensure readability against the new background
    with st.container():
        st.markdown("<div style='background-color: rgba(255, 255, 255, 0.1); padding: 40px; border-radius: 15px; margin-top: 50px;'><h1 style='text-align: center;'>💬 WebChat Pro</h1><p style='text-align: center; color: #888;'>Secure Login to your AI clone environment</p></div>", unsafe_allow_html=True)
        st.write("")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            with st.form("login_form"):
                phone_input = st.text_input("Phone Number", placeholder="+1 123 456 7890").strip()
                name_input = st.text_input("Display Name", placeholder="Alex").strip()
                status_input = st.text_input("Status / Mood", placeholder="At work...").strip()
                submitted = st.form_submit_button("Authenticate & Login", use_container_width=True)
                
                if submitted:
                    if not phone_input or not name_input:
                        st.error("❌ Phone and Name are required.")
                    else:
                        conn = sqlite3.connect(DB_FILE)
                        c = conn.cursor()
                        c.execute('INSERT OR REPLACE INTO users (phone, name, status) VALUES (?, ?, ?)', (phone_input, name_input, status_input))
                        conn.commit()
                        conn.close()
                        
                        st.session_state.logged_in = True
                        st.session_state.phone_number = phone_input
                        st.session_state.user_name = name_input
                        st.rerun()

else:
    # --- MAIN INTERFACE (Logged In) ---
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.user_name}")
        st.markdown(f"<p style='color: gray; font-size: 14px;'>📱 {st.session_state.phone_number}</p>", unsafe_allow_html=True)
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()
            
        st.divider()
        
        with st.expander("➕ Add New Contact", expanded=False):
            with st.form("add_friend_form", clear_on_submit=True):
                f_phone = st.text_input("Number").strip()
                f_name = st.text_input("Name").strip()
                f_persona = st.text_area("AI Personality Profile").strip()
                if st.form_submit_button("Save Contact") and f_phone and f_name and f_persona:
                    conn = sqlite3.connect(DB_FILE)
                    c = conn.cursor()
                    c.execute('INSERT INTO friends (user_phone, friend_phone, friend_name, personality) VALUES (?, ?, ?, ?)', (st.session_state.phone_number, f_phone, f_name, f_persona))
                    conn.commit()
                    conn.close()
                    st.success("Contact Added!")
                    st.rerun()

        st.markdown("#### 📌 Contacts")
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute('SELECT id, friend_name, is_pinned FROM friends WHERE user_phone = ? ORDER BY is_pinned DESC, friend_name ASC', (st.session_state.phone_number,))
        user_friends = c.fetchall()
        conn.close()
        
        for f_id, name, pinned in user_friends:
            icon = "📌" if pinned else "💬"
            if st.button(f"{icon} {name}", key=f"f_{f_id}", use_container_width=True):
                st.session_state.current_chat_friend_id = f_id
                st.rerun()

    # --- MAIN DASHBOARD TABS ---
    if st.session_state.current_chat_friend_id:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute('SELECT friend_phone, friend_name, personality, is_pinned FROM friends WHERE id = ?', (st.session_state.current_chat_friend_id,))
        friend_phone, friend_name, friend_personality, is_pinned = c.fetchone()
        chat_id = f"chat_{st.session_state.phone_number}_{friend_phone}"
        
        # Load Messages
        c.execute('SELECT id, sender, text, media_path, time FROM messages WHERE chat_id = ? ORDER BY timestamp ASC', (chat_id,))
        raw_messages = c.fetchall()
        messages = [{'id': r[0], 'sender': r[1], 'text': r[2], 'media': r[3], 'time': r[4]} for r in raw_messages]
        conn.close()

        # Layout Tabs
        tab_chat, tab_search, tab_ai, tab_settings = st.tabs(["💬 Chat", "🔍 Search", "🤖 AI Tools", "⚙️ Contact Settings"])
        
        # TAB 1: CHAT
        with tab_chat:
            st.markdown(f"<h2>{friend_name} <span style='font-size: 14px; color: #28a745;'>● Online (AI)</span></h2>", unsafe_allow_html=True)
            
            chat_box = st.container(height=500, border=False)
            with chat_box:
                if not messages:
                    st.info(f"Send a message to start chatting with {friend_name}.")
                for msg in messages:
                    is_user = msg['sender'] == st.session_state.user_name
                    row_class = "user" if is_user else "friend"
                    
                    # Media Handling inside HTML
                    media_html = ""
                    if msg['media']:
                        if msg['media'].endswith(('.png', '.jpg', '.jpeg', '.gif')):
                            pass 
                        else:
                            media_html = f"<br><br><small>📎 Attached File: {msg['media']}</small>"

                    st.markdown(f"""
                    <div class="msg-row {row_class}">
                        <div class="msg-bubble {row_class}">
                            <div class="msg-sender">{msg['sender']}</div>
                            <div>{msg['text']}{media_html}</div>
                            <div class="msg-time">{msg['time']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # Render image via Streamlit underneath bubble if it exists
                    if msg['media'] and msg['media'].endswith(('.png', '.jpg', '.jpeg', '.gif')):
                        colA, colB = st.columns([1, 1]) if not is_user else st.columns([1, 1])
                        with colB if is_user else colA:
                            st.image(msg['media'], width=250)
                            
                    # Hidden delete button trick
                    if st.button("🗑️", key=f"del_{msg['id']}", help="Delete Message"):
                        conn = sqlite3.connect(DB_FILE)
                        c = conn.cursor()
                        c.execute('DELETE FROM messages WHERE id = ?', (msg['id'],))
                        conn.commit()
                        conn.close()
                        st.rerun()

            # ==========================================
            # 🚀 FIXED CHAT INPUT AREA
            # ==========================================
            with st.form("send_msg_form", clear_on_submit=True):
                # Move the file uploader above the text input to prevent UI squishing
                uploaded_file = st.file_uploader("Attach Image/File (Optional)", label_visibility="collapsed")
                
                # Use a cleaner two-column layout for just the text and the send button
                col1, col2 = st.columns([0.85, 0.15])
                with col1:
                    user_input = st.text_input("Message", label_visibility="collapsed", placeholder="Type a message...")
                with col2:
                    submit = st.form_submit_button("Send 🚀", use_container_width=True)

                if submit:
                    if user_input.strip() or uploaded_file:
                        media_path = None
                        if uploaded_file:
                            media_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
                            with open(media_path, "wb") as f:
                                f.write(uploaded_file.getbuffer())

                        current_time = datetime.now().strftime("%I:%M %p")
                        conn = sqlite3.connect(DB_FILE)
                        c = conn.cursor()
                        
                        # Save User Message
                        c.execute('INSERT INTO messages (chat_id, sender, text, media_path, time) VALUES (?, ?, ?, ?, ?)', 
                                  (chat_id, st.session_state.user_name, user_input, media_path, current_time))
                        
                        # AI Context & Reply
                        history = "\n".join([f"{m['sender']}: {m['text']}" for m in messages[-10:]])
                        sys_prompt = f"You are {friend_name}. Personality: {friend_personality}. Reply naturally to the user's latest text. Format with markdown if needed. History:\n{history}"
                        
                        # Show typing indicator
                        with st.spinner(f"{friend_name} is typing..."):
                            ai_reply = get_ai_response(user_input, sys_prompt, API_KEY)
                        
                        c.execute('INSERT INTO messages (chat_id, sender, text, media_path, time) VALUES (?, ?, ?, ?, ?)', 
                                  (chat_id, friend_name, ai_reply, None, current_time))
                        
                        conn.commit()
                        conn.close()
                        st.rerun()

        # TAB 2: SEARCH
        with tab_search:
            st.subheader("🔍 Search Chat History")
            search_query = st.text_input("Enter keyword to search messages...")
            if search_query:
                results = [m for m in messages if search_query.lower() in m['text'].lower()]
                if results:
                    for r in results:
                        st.info(f"**{r['sender']}** ({r['time']}): {r['text']}")
                else:
                    st.warning("No messages found matching that keyword.")

        # TAB 3: AI TOOLS
        with tab_ai:
            st.subheader("🤖 AI Productivity")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📝 Summarize Conversation", use_container_width=True):
                    history = "\n".join([f"{m['sender']}: {m['text']}" for m in messages])
                    summary = get_ai_response(history, "Summarize the key points of this conversation in bullet points.", API_KEY)
                    st.success(summary)
            with col2:
                target_lang = st.selectbox("Translate chat to:", ["Spanish", "French", "Japanese", "German", "Hindi"])
                if st.button("🌐 Translate Last 5 Messages", use_container_width=True):
                    history = "\n".join([f"{m['sender']}: {m['text']}" for m in messages[-5:]])
                    translation = get_ai_response(history, f"Translate the following chat log to {target_lang}. Keep formatting.", API_KEY)
                    st.info(translation)

        # TAB 4: SETTINGS & EXPORT
        with tab_settings:
            st.subheader("⚙️ Manage Contact & Data")
            
            new_pin_status = not is_pinned
            pin_text = "Unpin Contact" if is_pinned else "Pin Contact 📌"
            if st.button(pin_text):
                conn = sqlite3.connect(DB_FILE)
                c = conn.cursor()
                c.execute('UPDATE friends SET is_pinned = ? WHERE id = ?', (new_pin_status, st.session_state.current_chat_friend_id))
                conn.commit()
                conn.close()
                st.rerun()
                
            st.divider()
            if messages:
                df = pd.DataFrame(messages)
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(label="📥 Export Chat to CSV", data=csv, file_name=f"chat_export_{friend_name}.csv", mime='text/csv')

            st.divider()
            if st.button("🗑️ Clear Entire Chat History", type="primary"):
                conn = sqlite3.connect(DB_FILE)
                c = conn.cursor()
                c.execute('DELETE FROM messages WHERE chat_id = ?', (chat_id,))
                conn.commit()
                conn.close()
                st.success("Chat history cleared.")
                st.rerun()

    else:
        st.markdown("""
            <div style="display: flex; justify-content: center; align-items: center; height: 50vh; color: #888; background-color: rgba(255,255,255,0.1); border-radius: 15px; margin: 20px;">
                <h2>👈 Select a contact from the sidebar to start messaging</h2>
            </div>
        """, unsafe_allow_html=True)