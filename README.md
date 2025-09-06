# 📘 AI Study Helper  

An **AI-powered study assistant** that helps students learn faster by:  
- Extracting text from images using **OCR (Tesseract)** 🖼️  
- Summarizing content with **OpenAI GPT models** ✨  
- Generating **flashcards & quizzes automatically** for active recall 🎯  
- Storing flashcards in a **SQLite database** for review and practice 📊  

---

## 🚀 Features
- 📷 **Image to Text** → Upload an image (textbook/notes), extract text with OCR.  
- 📝 **Smart Summarization** → Condense long text into key points using GPT.  
- 🎓 **AI Flashcards** → Automatically generate flashcards (Q&A).  
- 🧠 **Interactive Quiz Mode** → Test yourself with saved flashcards.  
- 📂 **Flashcard Review** → Access and reuse saved flashcards anytime.  

---

## 🛠️ Tech Stack
- **Frontend/UI**: [Streamlit](https://streamlit.io/)  
- **AI Models**: [OpenAI GPT](https://platform.openai.com/) (`gpt-4o-mini`)  
- **OCR**: [Tesseract](https://github.com/tesseract-ocr/tesseract) (via `pytesseract`)  
- **Database**: SQLite  
- **Language**: Python 3.10+  

---

## 📂 Project Structure
```bash
ai-study-helper/
│── app.py           # Main Streamlit app
│── requirements.txt # Dependencies
│── README.md        # Project description
│── .env             # API keys (not uploaded to GitHub)
│── flashcards.db    # SQLite database (ignored in git)
│── venv/            # Virtual environment (ignored in git)
