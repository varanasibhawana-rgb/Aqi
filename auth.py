import json
import os
import streamlit as st

def init_auth_session():
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "username" not in st.session_state:
        st.session_state["username"] = None

def login(username, password):
    if username == "admin" and password == "password123":
        st.session_state["logged_in"] = True
        st.session_state["username"] = "admin"
        return True, "Welcome back, admin!"
    return False, "Invalid username or password."

def logout():
    st.session_state["logged_in"] = False
    st.session_state["username"] = None
    st.rerun()
