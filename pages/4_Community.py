"""pages/community.py - Community Forum with fixed layout"""
import streamlit as st
import json
import os
from datetime import datetime
import sys
from pathlib import Path

root_path = str(Path(__file__).resolve().parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from utils import render_sidebar_chatbot, apply_custom_styles, render_hero_banner

USER_FILE = "community_users.json"
POSTS_FILE = "community_posts.json"

if not os.path.exists(USER_FILE):
    with open(USER_FILE, "w") as f: json.dump({}, f)
if not os.path.exists(POSTS_FILE):
    with open(POSTS_FILE, "w") as f: json.dump([], f)

def load_data(file):
    with open(file, "r") as f: return json.load(f)

def save_data(file, data):
    with open(file, "w") as f: json.dump(data, f)

def main():
    st.set_page_config(page_title="Community Forum", layout="wide", initial_sidebar_state="expanded")
    apply_custom_styles()
    render_hero_banner(
        " Community Forum",
        "Share knowledge and get AI-powered insights",
        height="160px"
    )
    render_sidebar_chatbot()

    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            st.subheader("Login")
            l_user = st.text_input("Username", key="login_user")
            l_pass = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login", type="primary"):
                users = load_data(USER_FILE)
                if l_user in users and users[l_user]["password"] == l_pass:
                    st.session_state.logged_in = True
                    st.session_state.current_user = l_user
                    st.session_state.current_community = users[l_user]["community"]
                    st.success("Logged in!")
                    st.rerun()
                else:
                    st.error("Invalid credentials.")
                    
        with tab2:
            st.subheader("Register")
            r_user = st.text_input("Username", key="reg_user")
            r_pass = st.text_input("Password", type="password", key="reg_pass")
            r_comm = st.selectbox("Community", [f"Community {i}" for i in range(1, 6)], key="reg_comm")
            if st.button("Register", type="primary"):
                users = load_data(USER_FILE)
                if r_user in users:
                    st.error("Username exists!")
                elif not r_user or not r_pass:
                    st.error("Fill all fields.")
                else:
                    users[r_user] = {"password": r_pass, "community": r_comm}
                    save_data(USER_FILE, users)
                    st.success("Registration successful! Please login.")
    else:
        st.write(f"### Welcome {st.session_state.current_user}! ({st.session_state.current_community})")
        
        with st.sidebar:
            if st.button("Logout"):
                st.session_state.logged_in = False
                st.session_state.current_user = None
                st.session_state.current_community = None
                st.rerun()

        # Post new question
        st.markdown("<div class='dashboard-card'>", unsafe_allow_html=True)
        st.subheader(" Ask a Question")
        new_q = st.text_area("What's on your mind?", key="new_q_input", height=100)
        if st.button("Post Question", type="primary"):
            if new_q.strip():
                posts = load_data(POSTS_FILE)
                max_id = max([p.get('id', 0) for p in posts]) if posts else 0
                new_post = {
                    "id": max_id + 1,
                    "author": st.session_state.current_user,
                    "community": st.session_state.current_community,
                    "question": new_q.strip(),
                    "timestamp": str(datetime.now()),
                    "replies": []
                }
                posts.insert(0, new_post)
                save_data(POSTS_FILE, posts)
                st.success("Question posted!")
                st.rerun()
            else:
                st.error("Question cannot be empty.")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Feed
        st.markdown("###  Community Feed")
        posts = load_data(POSTS_FILE)
        
        if not posts:
            st.info("No questions yet. Be the first to ask!")
            
        for post in posts:
            with st.container():
                st.markdown("<div class='dashboard-card' style='position: relative;'>", unsafe_allow_html=True)
                
                # Header with Author and Delete button row
                c_header, c_delete = st.columns([0.85, 0.15])
                with c_header:
                    st.markdown(f"**{post['author']}** from **{post['community']}**")
                with c_delete:
                    if st.button("Delete", key=f"del_{post['id']}", use_container_width=True):
                        current_posts = load_data(POSTS_FILE)
                        current_posts = [p for p in current_posts if p['id'] != post['id']]
                        save_data(POSTS_FILE, current_posts)
                        st.rerun()

                st.markdown(f"<div class='insight-tip' style='margin: 0.5rem 0;'>{post['question']}</div>", unsafe_allow_html=True)
                
                with st.expander(f" Replies ({len(post['replies'])})"):
                    for reply in post['replies']:
                        st.markdown(f"> **{reply['author']}**: {reply['text']}")
                    
                    reply_text = st.text_input("Add a reply...", key=f"reply_input_{post['id']}")
                    if st.button("Reply", key=f"reply_btn_{post['id']}"):
                        if reply_text.strip():
                            current_posts = load_data(POSTS_FILE)
                            for p in current_posts:
                                if p['id'] == post['id']:
                                    p['replies'].append({
                                        "author": st.session_state.current_user,
                                        "community": st.session_state.current_community,
                                        "text": reply_text.strip(),
                                        "timestamp": str(datetime.now())
                                    })
                                    break
                            save_data(POSTS_FILE, current_posts)
                            st.success("Reply added!")
                            st.rerun()
                        else:
                            st.error("Reply cannot be empty.")
                
                st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()