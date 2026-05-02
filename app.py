import streamlit as st
import google.generativeai as genai
import json
import os
from datetime import datetime

# -----------------
# App Configuration
# -----------------
st.set_page_config(page_title="AI Smart Study Buddy", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")

# -----------------
# Database Logic (Persistence)
# -----------------
DB_FILE = "users_db.json"

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return {}

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_or_create_user(email):
    db = load_db()
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    if email not in db:
        db[email] = {
            "streak": 1, 
            "last_login": today_str, 
            "xp": 0, 
            "level": 1,
            "chat_history": []
        }
    else:
        user = db[email]
        last_login_date = datetime.strptime(user["last_login"], "%Y-%m-%d")
        today_date = datetime.now()
        delta = (today_date.date() - last_login_date.date()).days
        
        # Streak logic
        if delta == 1:
            user["streak"] += 1
        elif delta > 1:
            user["streak"] = 1 # Reset if they missed a day
            
        user["last_login"] = today_str
        
        if "chat_history" not in user:
            user["chat_history"] = []
            
    save_db(db)
    return db[email]

def update_chat_history(email, messages):
    db = load_db()
    if email in db:
        db[email]["chat_history"] = messages
        save_db(db)
        st.session_state.user_data = db[email]

def award_xp(email, amount=20):
    """Gives the user XP for studying. Levels up if XP hits 100"""
    db = load_db()
    if email in db:
        db[email]["xp"] += amount
        if db[email]["xp"] >= 100:
            db[email]["level"] += 1
            db[email]["xp"] -= 100
        save_db(db)
        # Immediately reflect in current session state
        st.session_state.user_data = db[email]

# -----------------
# Session State Init
# -----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "user_data" not in st.session_state:
    st.session_state.user_data = {}
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------
# Aggressive HTML/CSS Styling
# -----------------
# Stripped any hardcoded black/white font colors to guarantee full browser Dark/Light mode support.
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Extreme Streamlit Hiding */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .stApp {
        background-color: #f8fafc;
    }
    
    .block-container {
        padding-top: 3rem !important;
        padding-bottom: 3rem !important;
        max-width: 1200px !important;
    }

    /* Refined Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #e2e8f0 !important;
        box-shadow: 2px 0 10px rgba(0,0,0,0.02);
    }
    
    /* Metrics */
    div[data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: #1e40af !important;
        letter-spacing: -0.5px;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 1rem !important;
        font-weight: 600 !important;
        color: #64748b !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Headers & Typography */
    .gradient-text {
        background: linear-gradient(135deg, #0f172a, #1e3a8a, #3b82f6);
        background-size: 200% 200%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3.5rem !important;
        letter-spacing: -0.03em;
        margin-bottom: 0px;
    }

    /* Cards */
    .glass-header {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 24px 32px;
        border-left: 6px solid #3b82f6;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        margin-bottom: 28px;
    }
    
    .glass-header h2 {
        color: #0f172a !important;
        font-weight: 700 !important;
        margin-bottom: 8px !important;
        font-size: 1.8rem !important;
    }
    
    .glass-header p {
        color: #64748b !important;
        font-size: 1.1rem !important;
    }

    /* Professional Buttons */
    div.stButton > button {
        background-color: #2563eb !important;
        color: white !important;
        border-radius: 8px !important;
        border: none !important;
        font-weight: 600 !important;
        letter-spacing: 0.2px;
        padding: 0.6em 1.8em !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.2) !important;
    }
    
    div.stButton > button:hover {
        background-color: #1d4ed8 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 8px -1px rgba(59, 130, 246, 0.3) !important;
    }
    
    /* Clean Inputs */
    .stTextInput input, .stTextArea textarea, .stNumberInput input, .stSelectbox select {
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
        background-color: #ffffff !important;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.03) !important;
        transition: all 0.2s ease !important;
        font-size: 14.5px !important;
        padding: 0.5rem 0.75rem !important;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus, .stNumberInput input:focus, .stSelectbox select:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15) !important;
    }

    /* Subdued text highlight */
    .highlight-name {
        color: #1d4ed8;
        font-weight: 700;
    }
    
    /* Chat bubbles styling */
    div[data-testid="stChatMessage"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 15px;
    }
    
    /* Dark Mode Media Query overrides */
    @media (prefers-color-scheme: dark) {
        .stApp { background-color: #0b0f19; }
        section[data-testid="stSidebar"] { background-color: #111827 !important; border-right: 1px solid #1f2937 !important; }
        .gradient-text { background: linear-gradient(135deg, #60a5fa, #a78bfa, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .glass-header { background: #1f2937; border-color: #374151; }
        .glass-header h2 { color: #f8fafc !important; }
        .glass-header p { color: #94a3b8 !important; }
        div[data-testid="stMetricValue"] { color: #60a5fa !important; }
        div[data-testid="stChatMessage"] { background-color: #1f2937; border-color: #374151; }
        .stTextInput input, .stTextArea textarea, .stNumberInput input, .stSelectbox select { background-color: #111827 !important; border-color: #374151 !important; color: white !important;}
        .highlight-name { color: #60a5fa; }
    }
</style>
""", unsafe_allow_html=True)

# -----------------
# Main Header
# -----------------
col1, col2 = st.columns([1, 11])
with col1:
    st.markdown("<h1 style='text-align: center; font-size: 3.5rem; margin-top: -10px;'>🎓</h1>", unsafe_allow_html=True)
with col2:
    st.markdown("<h1 class='gradient-text'>Smart Study Buddy</h1>", unsafe_allow_html=True)
    if st.session_state.logged_in:
        st.markdown(f"<p style='font-size:1.1rem; color: #64748b; font-weight: 500; margin-top: -5px;'>Welcome back, <span class='highlight-name'>{st.session_state.user_email.split('@')[0].capitalize()}</span></p>", unsafe_allow_html=True)
    else:
        st.markdown("<p style='font-size:1.1rem; color: #64748b; font-weight: 500; margin-top: -5px;'>Your elite AI tutoring dashboard.</p>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# -----------------
# Auth Wall
# -----------------
if not st.session_state.logged_in:
    with st.sidebar:
        st.markdown("<h2 style='text-align: center; margin-top: 10px;'>🔒 Access Portal</h2>", unsafe_allow_html=True)
        login_email = st.text_input("✉️ Email Address:", placeholder="student@university.edu")
        
        if st.button("Secure Login", type="primary", use_container_width=True):
            if login_email and "@" in login_email:
                clean_email = login_email.strip().lower()
                st.session_state.logged_in = True
                st.session_state.user_email = clean_email
                st.session_state.user_data = get_or_create_user(clean_email)
                st.session_state.messages = st.session_state.user_data.get("chat_history", [])
                st.rerun()
            else:
                st.error("Please enter a valid email address.")
                
        st.divider()
        st.info("ℹ️ Login is required to securely access your personal Study Buddy features.")
        
    with st.container(border=True):
        st.markdown("## 🔒 Authentication Required")
        st.markdown("Please use the sidebar to securely login with your email address to access the dashboard. Your Streaks and Levels will be tracked!")
    st.stop()

# -----------------
# Sidebar UI (Authenticated)
# -----------------
with st.sidebar:
    seed = st.session_state.user_email
    avatar_url = f"https://api.dicebear.com/9.x/avataaars/svg?seed={seed}&backgroundColor=transparent"
    display_name = st.session_state.user_email.split("@")[0].replace(".", " ").title()

    st.markdown(f"""
    <div style='text-align: center; margin-bottom: 24px; margin-top: -10px;'>
        <img src='{avatar_url}' width='100' height='100' style='background: #f1f5f9; border-radius: 50%; object-fit: cover; border: 2px solid #e2e8f0; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);'>
        <h3 style='margin-top: 12px; margin-bottom: 2px; font-weight: 600;'>{display_name}</h3>
        <p style='color: #64748b; font-size: 12px; font-weight: 500; letter-spacing: 0.5px;'>VERIFIED SCHOLAR</p>
    </div>
    """, unsafe_allow_html=True)
    
    streak = st.session_state.user_data["streak"]
    level = st.session_state.user_data["level"]
    xp = st.session_state.user_data["xp"]
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("📈 Streak", f"{streak} Days")
    with col2:
        st.metric("🏅 Rank", f"Lvl {level}", f"XP: {xp}/100")

    if st.button("🔓 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user_email = ""
        st.session_state.user_data = {}
        st.session_state.messages = []
        st.rerun()

    st.divider()
    
    api_key = st.text_input("🔐 Gemini API Key", type="password", help="Enter your Google Gemini API key")
    st.markdown("<div style='margin-top: -10px; margin-bottom: 20px; font-size: 14px; text-align: left;'><a href='https://aistudio.google.com/app/apikey' target='_blank' style='color: #38ef7d; text-decoration: underline; font-weight: bold;'>🔗 Click here to generate a FREE Key</a></div>", unsafe_allow_html=True)
    
    st.markdown("### ⚙️ Configuration")
    subject = st.selectbox(
        "Choose Your Universe", 
        ["Computer Science", "DBMS", "Operating Systems", "Java", "Data Structures", "Python", "Mathematics", "Physics"]
    )
    
    tutor_persona = st.selectbox(
        "🧠 AI Brain Persona",
        [
            "Strict Academic Professor", 
            "Friendly & Supportive Mentor", 
            "Socratic (Asks guiding questions)", 
            "Explain it like I am 5 years old"
        ]
    )
    
    st.markdown("### 📋 Operations")
    feature = st.radio(
        "Launch Protocol", 
        [
            "💬 Concept Chat", 
            "📝 AI Quiz Generator", 
            "📅 Smart Study Planner", 
            "🎓 Exam Accelerator",
            "🗄️ Chat Archives"
        ],
        label_visibility="collapsed"
    )

# -----------------
# Main Logic (Authenticated)
# -----------------
SYSTEM_PROMPT = f"""You are an elite AI tutor and a supportive friend specializing in {subject}.
Your assigned personality/teaching style is: {tutor_persona}.
Strict Rules:
1. Explain concepts beautifully. Use markdown, bolding, and emojis sparingly but effectively.
2. If the user says hello or engages in casual chat, reply warmly like a supportive friend. For all other queries, focus on academic/study-related topics.
3. Be highly structured when explaining concepts. Use analogies where possible.
4. Directly adopt the tone and personality of the selected '{tutor_persona}' persona.
"""

def get_ai_response(prompt_text, include_history=False):
    if not api_key:
        st.error("🔑 **Authentication Required**: Please enter your Gemini API key in the sidebar.")
        st.stop()
    
    genai.configure(api_key=api_key)
    generation_config = {"temperature": 0.5, "top_p": 0.9}
    
    try:
        best_model = "gemini-pro"
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                if 'flash' in m.name.lower():
                    best_model = m.name
                    break 
                elif 'pro' in m.name.lower() and best_model == "gemini-pro":
                    best_model = m.name
                    
        model = genai.GenerativeModel(
            model_name=best_model,
            generation_config=generation_config,
            system_instruction=SYSTEM_PROMPT
        )
        
        if include_history and len(st.session_state.messages) > 0:
            gemini_history = []
            for msg in st.session_state.messages:
                role = "model" if msg["role"] == "assistant" else "user"
                gemini_history.append({"role": role, "parts": [msg["content"]]})
                
            chat = model.start_chat(history=gemini_history)
            response = chat.send_message(prompt_text)
            award_xp(st.session_state.user_email, 20) 
            return response.text
        else:
            response = model.generate_content(prompt_text)
            award_xp(st.session_state.user_email, 20) 
            return response.text
            
    except Exception as e:
        st.error(f"⚠️ **API Error**: {e}")
        return None

# -----------------
# Feature Handlers
# -----------------

if feature == "💬 Concept Chat":
    st.markdown("<div class='glass-header'><h2>💬 Interactive Concept Deep-Dive</h2><p style='margin:0;'>Chat live with the smartest logical AI tutor available.</p></div>", unsafe_allow_html=True)
    
    chat_container = st.container(height=400, border=False)
    
    with chat_container:
        if len(st.session_state.messages) == 0:
            st.markdown(f"<br><p style='text-align:center;'>No messages yet. Ask a question below to start chatting with the <b>{tutor_persona}</b>!</p>", unsafe_allow_html=True)
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    if prompt := st.chat_input(f"Ask your doubt about {subject}..."):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        st.session_state.messages.append({"role": "user", "content": prompt, "timestamp": timestamp})
        update_chat_history(st.session_state.user_email, st.session_state.messages)
        
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Analyzing parameters..."):
                    answer = get_ai_response(prompt, include_history=True)
                    if answer:
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer, "timestamp": timestamp})
                        update_chat_history(st.session_state.user_email, st.session_state.messages)
                        
    col1, col2, col3 = st.columns([1,1,1])
    with col3:
        if st.button("🔄 Wipe Memory Engine"):
            st.session_state.messages = []
            update_chat_history(st.session_state.user_email, [])
            st.rerun()

elif feature == "📝 AI Quiz Generator":
    st.markdown("<div class='glass-header'><h2>🎯 Advanced AI Quiz Generator</h2><p style='margin:0;'>Generate impossible (or easy) quizzes using AI to test your boundaries.</p></div>", unsafe_allow_html=True)
    
    with st.form("quiz_form", border=False):
        topic = st.text_input("📍 Target Topic:", placeholder="E.g., B-Trees, Quantum Mechanics, Machine Learning")
        col1, col2 = st.columns(2)
        with col1:
            difficulty = st.selectbox("📊 Difficulty Level", ["Easy", "Medium", "Hard", "Nightmare"])
        with col2:
            question_count = st.slider("🔢 Question Count", min_value=3, max_value=15, value=5)
            
        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("▶️ Initialize Quiz Generation", type="primary", use_container_width=True)
        
    if submitted:
        if topic:
            query = f"Generate a highly professional {difficulty} level quiz with {question_count} conceptual questions on the topic: '{topic}' in {subject}. Break it into a visually pleasing format. Provide the absolute correct answers hidden at the very bottom with solid reasoning."
            with st.spinner("Compiling neural pathways..."):
                quiz_content = get_ai_response(query)
                if quiz_content:
                    st.success("✅ Assessment compiled successfully. (+20 XP)")
                    with st.container(border=True):
                        st.markdown(quiz_content)
        else:
            st.warning("A Target Topic is required.")

elif feature == "📅 Smart Study Planner":
    st.markdown("<div class='glass-header'><h2>📅 AI Study Workflow Architect</h2><p style='margin:0;'>Calculate an optimized, day-by-day roadmap tailored exactly to your timeline.</p></div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        duration = st.number_input("⏳ Days Remaining", min_value=1, max_value=60, value=14)
    with col2:
        time_per_day = st.number_input("⏰ Hours Per Day Available", min_value=1, max_value=16, value=4)
        
    focus_areas = st.text_area("🎯 High-Priority Concepts (Optional):", placeholder="E.g., Focus mainly on Matrix Multiplication and Vectors...")
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("⚙️ Synthesize Roadmap", type="primary", use_container_width=True):
        query = f"Act as an elite productivity architect. Create a highly structured {duration}-day study plan for {subject}, assuming {time_per_day} hours of study per day."
        if focus_areas:
            query += f" Ensure heavy emphasis on these specific areas: {focus_areas}."
        query += " Break down the tasks day-by-day, include specific subtopics, allocate time for practice and revision, and format it using beautiful markdown tables and emojis."
        
        with st.spinner("Processing timeframe..."):
            plan_content = get_ai_response(query)
            if plan_content:
                st.balloons()
                st.success("✅ Custom Roadmap Deployed. (+20 XP)")
                with st.container(border=True):
                    st.markdown(plan_content)

elif feature == "🎓 Exam Accelerator":
    st.markdown("<div class='glass-header'><h2>📈 High-Yield Exam Accelerator</h2><p style='margin:0;'>Extract maximum value. Paste your syllabus and get instant core notes and predicted questions.</p></div>", unsafe_allow_html=True)
    
    exam_topic = st.text_area("📝 Paste syllabus snippet here:", placeholder="Unit 1, Unit 2...", height=150)
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔍 Extract Knowledge", type="primary", use_container_width=True):
        if exam_topic:
            query = f"Act as a strict exam grader. Provide highly concise, bulleted revision notes and a list of 5 deeply conceptual/important exam questions that are highly likely to appear for the following syllabus/topics in {subject}: {exam_topic}"
            with st.spinner("Extracting critical vectors..."):
                material_content = get_ai_response(query)
                if material_content:
                    st.success("✅ Extraction Complete. (+20 XP)")
                    with st.container(border=True):
                        st.markdown(material_content)
        else:
            st.warning("Syllabus required for extraction.")

elif feature == "🗄️ Chat Archives":
    st.markdown("<div class='glass-header'><h2>🗄️ Master Chat Archives</h2><p style='margin:0;'>Review all your past conversations, notes, and interactions across all sessions.</p></div>", unsafe_allow_html=True)
    
    if len(st.session_state.messages) == 0:
        st.info("No chat history found. Start talking in the Concept Chat!")
    else:
        for i, msg in enumerate(st.session_state.messages):
            with st.chat_message(msg["role"]):
                if "timestamp" in msg:
                    st.markdown(f"<small style='color:#64748b; font-weight: 600;'>{msg['timestamp']}</small>", unsafe_allow_html=True)
                st.markdown(msg["content"])

