import streamlit as st
import os
import pytesseract
from PIL import Image
import sqlite3
import random
import datetime
from openai import OpenAI

# ---------------------------
# 1. Setup OpenAI Client
# ---------------------------
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  # Replace with your key

# ---------------------------
# 2. Helper Functions
# ---------------------------
def generate_summary(text):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful study assistant."},
            {"role": "user", "content": f"Summarize this text in 3-4 sentences:\n\n{text}"}
        ]
    )
    return response.choices[0].message.content

def generate_flashcards(text):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a flashcard generator. Create 3 Q&A pairs from the given text."},
            {"role": "user", "content": text}
        ]
    )
    lines = response.choices[0].message.content.split("\n")
    flashcards = []
    for line in lines:
        if ":" in line:
            q, a = line.split(":", 1)
            flashcards.append((q.strip(), a.strip()))
    return flashcards

def flashcard_component(q, a, idx, dark_mode=False):
    bg = "#d61a1a" if dark_mode else "#ffffff"
    border = "#4CAF50" if not dark_mode else "#27ae60"
    text_color = "#fff" if dark_mode else "#000"
    st.markdown(f"""
    <div style="background-color:{bg};
                border-left: 5px solid {border};
                border-radius:10px;
                padding:15px;
                margin-bottom:12px;
                box-shadow:0 2px 6px rgba(0,0,0,0.2);
                color:{text_color}">
        <b>Flashcard {idx}</b><br>
        <span style="color:#1f77b4;">Q:</span> {q}<br>
        <span style="color:#2ca02c;">A:</span> {a}
    </div>
    """, unsafe_allow_html=True)

def result_card(title, value, color="#4CAF50", dark_mode=False):
    bg = color if not dark_mode else "#34495e"
    text_color = "#fff"
    st.markdown(f"""
    <div style="background:{bg};
                border-radius:12px;
                padding:18px;
                text-align:center;
                color:{text_color};
                font-size:20px;
                font-weight:bold;
                margin-bottom:12px;">
        {title}<br><span style="font-size:28px;">{value}</span>
    </div>
    """, unsafe_allow_html=True)

# ---------------------------
# 3. Database Setup
# ---------------------------
conn = sqlite3.connect("flashcards.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS flashcards (question TEXT, answer TEXT)")
c.execute("""CREATE TABLE IF NOT EXISTS quiz_history 
             (score INTEGER, total INTEGER, accuracy REAL, timestamp TEXT)""")
conn.commit()

# ---------------------------
# 4. Theme Toggle
# ---------------------------
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

st.sidebar.subheader("🎨 Theme")
dark_mode_toggle = st.sidebar.checkbox("Dark Mode", value=st.session_state.dark_mode)
st.session_state.dark_mode = dark_mode_toggle

bg_color = "#121212" if dark_mode_toggle else "#f8f9fa"
text_color = "#fff" if dark_mode_toggle else "#000"
st.markdown(f"""
<style>
    .block-container {{background-color:{bg_color}; color:{text_color}; padding-top:2rem; padding-bottom:2rem; max-width:1000px;}}
    h1 {{text-align:center; color:{text_color};}}
    .sidebar .sidebar-content {{background:#2c2c2c if dark_mode_toggle else #f8f9fa;}}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# 5. Page Title
# ---------------------------
st.title("📚 AI Study Helper with amazing flashcards")

# ---------------------------
# 6. Sidebar Navigation
# ---------------------------
st.sidebar.header("⚙️ Navigation")
mode = st.sidebar.radio("", ["📖 Study Mode", "📝 Quiz Mode", "🏆 Leaderboard"])

uploaded_file = st.sidebar.file_uploader("📂 Upload textbook page", type=["png", "jpg", "jpeg"])

# ---------------------------
# 7. Study Mode
# ---------------------------
if mode == "📖 Study Mode":
    st.markdown("### ✨ Upload a page, extract text, and generate study material")

    st.sidebar.subheader("📂 Saved Flashcards")
    c.execute("SELECT rowid, question, answer FROM flashcards")
    rows = c.fetchall()
    if rows:
        for row in rows:
            with st.sidebar.expander(f"Flashcard {row[0]}"):
                st.write(f"**Q:** {row[1]}")
                st.write(f"**A:** {row[2]}")
    else:
        st.sidebar.write("No flashcards saved yet.")

    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="📖 Uploaded Page", use_column_width=True)

        with st.spinner("🔍 Extracting text..."):
            extracted_text = pytesseract.image_to_string(image)

        col1, col2 = st.columns([1, 1])

        with col1:
            with st.expander("📖 Extracted Text", expanded=True):
                st.text_area("Raw OCR Output", extracted_text, height=400)

        with col2:
            if extracted_text.strip():
                with st.spinner("✨ Generating summary..."):
                    summary = generate_summary(extracted_text)

                result_card("✍️ Summary", summary, "#3498db", dark_mode_toggle)

                with st.spinner("📝 Generating flashcards..."):
                    flashcards = generate_flashcards(extracted_text)

                st.subheader("📝 Flashcards")
                for idx, (q, a) in enumerate(flashcards, start=1):
                    flashcard_component(q, a, idx, dark_mode_toggle)
                    c.execute("INSERT INTO flashcards (question, answer) VALUES (?, ?)", (q, a))
                    conn.commit()

# ---------------------------
# 8. Quiz Mode
# ---------------------------
elif mode == "📝 Quiz Mode":
    st.markdown("### 📝 Test yourself with flashcards as quiz questions")

    c.execute("SELECT rowid, question, answer FROM flashcards")
    rows = c.fetchall()

    if not rows:
        st.warning("⚠️ No flashcards saved yet. Generate some in Study Mode first.")
    else:
        if "quiz_score" not in st.session_state:
            st.session_state.quiz_score = 0
            st.session_state.total_questions = 0

        flashcard = random.choice(rows)
        q_id, question, correct_answer = flashcard

        other_answers = [row[2] for row in rows if row[0] != q_id]
        wrong_answers = random.sample(other_answers, min(3, len(other_answers)))
        options = wrong_answers + [correct_answer]
        random.shuffle(options)

        st.subheader(f"❓ {question}")
        user_answer = st.radio("Choose your answer:", options, index=None, key=f"quiz_{q_id}_{st.session_state.total_questions}")

        if user_answer:
            st.session_state.total_questions += 1
            if user_answer == correct_answer:
                st.success("✅ Correct!")
                st.session_state.quiz_score += 1
            else:
                st.error(f"❌ Wrong. Correct Answer: {correct_answer}")

            accuracy = (st.session_state.quiz_score / st.session_state.total_questions) * 100
            col1, col2, col3 = st.columns(3)
            with col1: result_card("✅ Correct", st.session_state.quiz_score, "#27ae60", dark_mode_toggle)
            with col2: result_card("❓ Attempted", st.session_state.total_questions, "#f39c12", dark_mode_toggle)
            with col3: result_card("📊 Accuracy", f"{accuracy:.1f}%", "#2980b9", dark_mode_toggle)

            if st.button("➡️ Next Question"):
                st.experimental_rerun()

        if st.button("🔄 Save & Reset Quiz"):
            if st.session_state.total_questions > 0:
                accuracy = (st.session_state.quiz_score / st.session_state.total_questions) * 100
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                c.execute("INSERT INTO quiz_history (score, total, accuracy, timestamp) VALUES (?, ?, ?, ?)",
                          (st.session_state.quiz_score, st.session_state.total_questions, accuracy, timestamp))
                conn.commit()
            st.session_state.quiz_score = 0
            st.session_state.total_questions = 0
            st.experimental_rerun()

# ---------------------------
# 9. Leaderboard
# ---------------------------
elif mode == "🏆 Leaderboard":
    st.markdown("### 🏆 Quiz History & Leaderboard")

    c.execute("SELECT score, total, accuracy, timestamp FROM quiz_history ORDER BY timestamp DESC")
    history = c.fetchall()

    if not history:
        st.info("📭 No quiz history yet. Take some quizzes first!")
    else:
        st.subheader("🔥 Top 5 Scores")
        best = sorted(history, key=lambda x: x[2], reverse=True)[:5]
        for i, entry in enumerate(best, start=1):
            score, total, accuracy, timestamp = entry
            color = "#2ecc71" if not dark_mode_toggle else "#27ae60"
            st.markdown(f"""
            <div style="background:{color};
                        border-radius:10px;
                        padding:12px;
                        margin-bottom:8px;
                        color:white;
                        font-weight:bold;">
                #{i} — {accuracy:.1f}% ({score}/{total}) on {timestamp}
            </div>
            """, unsafe_allow_html=True)

        st.subheader("📅 Full Quiz History")
        st.table(history)
