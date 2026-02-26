"""
pages/community.py
------------------
Community & Q&A page:
- Simple forum-like view with farmer questions and expert replies.
- Uses AI to instantly answer new questions.
"""

from __future__ import annotations

import os
import streamlit as st
from database import init_db, add_question, get_questions, delete_question
from utils import render_sidebar_chatbot, apply_custom_styles, get_agri_bot_response

def _translate_label(en: str, kn: str, hi: str) -> str:
    lang = st.session_state.get("language", "en")
    if lang == "kn":
        return kn
    if lang == "hi":
        return hi
    return en

def submit_question():
    """
    Callback to handle question submission.
    1. Gets data from session state.
    2. Calls AI for an answer.
    3. Saves to DB.
    4. Clears inputs.
    """
    # 1. Get Values
    name = st.session_state.get("user_name", "").strip()
    location = st.session_state.get("forum_location", "").strip()
    question = st.session_state.get("user_question", "").strip()
    
    if not (name and location and question):
        st.error("Please fill all fields!")
        return

    # 2. Get AI Answer
    # We use a spinner in the main UI, but since this is a callback, we can't easily render it 
    # unless we manage state carefully. Streamlit callbacks run before rendering.
    # So we'll just do the work. It might pause the UI for a second.
    try:
        context = f"Farmer Name: {name}, Location: {location}. Question: {question}"
        # Fetch AI response (forcing English or current language)
        lang = st.session_state.get("language", "en")
        ai_response = get_agri_bot_response(history=[], user_input=question, context=context, language=lang)
    except Exception as e:
        ai_response = f"Analysis pending. (System Error: {e})"

    # 3. Save to Database
    # Note: 'add_question' in database.py must accept 'answer' argument
    add_question(name, location, question, answer=ai_response)
    
    # 4. Clear Inputs
    # 4. Clear Inputs
    st.session_state["user_name"] = ""
    st.session_state["user_question"] = ""
    # We DO NOT clear shared location preference, but we might check if user manually changed it.
    # For simplicity, we just clear the specific input key, forcing a reload from default on next run if we weren't using state directly.
    # However, st.text_input with key binds 2-way. If we clear it, it clears.
    # Better to leave location filled for next question? Let's clear it to be safe or keep it.
    # User requested: "Location ... should already say 'Tumakuru'" -> This implies it persists or reloads from shared.
    # We can clear it, but maybe we shouldn't. Let's ONLY clear name/question.
    # st.session_state["user_location"] = ""
    
    # Success message will be shown on re-render if we want, or we just rely on the new item appearing.
    st.toast("Question submitted and answered!")

def main() -> None:
    st.set_page_config(page_title="AgriAdvisor – Community", page_icon="👥", layout="wide", initial_sidebar_state="expanded")
    apply_custom_styles()
    render_sidebar_chatbot()
    
    st.markdown("### 👥 " + _translate_label("Community & Q&A", "ಸಮುದಾಯ ಮತ್ತು ಪ್ರಶ್ನೋತ್ತರ", "समुदाय और प्रश्न‑उत्तर"))
    
    # Ensure DB is ready
    init_db()

    # --- Display Existing Questions ---
    # --- Display Existing Questions ---
    
    # Filter: Show questions from the selected district
    shared_district = st.session_state.get('shared_district', 'Unknown Region')
    filter_loc = st.checkbox(f"Show questions from {shared_district}", value=True)
    
    all_threads = get_questions()
    
    # Filter Logic
    if filter_loc and shared_district != 'Unknown Region':
        threads = [t for t in all_threads if shared_district.lower() in t.get('location', '').lower()]
    else:
        threads = all_threads
    
    if not threads:
        st.info("No questions found." if filter_loc else "No questions yet. Be the first to ask!")
    
    for t in threads:
        # Handle cases where keys might be missing if DB is old
        user = t.get('user', 'Anonymous')
        loc = t.get('location', 'Unknown')
        q_text = t.get('question', '')
        ans = t.get('answer', '')
        
        # Layout: Delete button on left, Expander on right
        col_del, col_content = st.columns([1, 15])
        
        with col_del:
            # Small delete button
            if st.button("🗑️", key=f"del_{t['id']}", help="Delete this question"):
                delete_question(t['id'])
                st.toast("Question Deleted!")
                st.rerun()
                
        with col_content:
            label = f"❓ {user} ({loc}): {q_text}"
            
            # Default to closed, open if it looks interesting or is very new could be logic, but standard is closed
            with st.expander(label, expanded=False):
                if ans:
                    st.markdown(f"**💡 AI Expert:** {ans}")
                else:
                    st.warning("Waiting for expert reply...")

    st.markdown("---")
    st.subheader(_translate_label("Ask a new question", "ಹೊಸ ಪ್ರಶ್ನೆ ಕೇಳಿ", "नया प्रश्न पूछें"))
    
    # --- Input Form (Session State Driven) ---
    col1, col2 = st.columns(2)
    with col1:
        st.text_input(
            _translate_label("Your Name", "ನಿಮ್ಮ ಹೆಸರು", "तुम्हारा नाम"), 
            key="user_name"
        )

    with col2:
        # Auto-fill using shared session data
        if "forum_location" not in st.session_state:
             st.session_state.forum_location = st.session_state.get('shared_district', '')
             
        st.text_input(
            _translate_label("Your Location", "ಸ್ಥಳ", "स्थान"), 
            key="forum_location"
        )
        
    st.text_area(
        _translate_label("Your question", "ನಿಮ್ಮ ಪ್ರಶ್ನೆ", "आपका प्रश्न"),
        height=100,
        key="user_question"
    )
    
    # Submit Button with Callback
    st.button(
        _translate_label("Submit & Get Answer", "ಪ್ರಶ್ನೆ ಕಳುಹಿಸಿ", "उत्तर प्राप्त करें"),
        on_click=submit_question,
        type="primary"
    )

if __name__ == "__main__":
    main()
