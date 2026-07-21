import streamlit as st
import os
from services.profile_manager import load_profiles, add_or_update_profile

def render_launcher():
    st.title("🚀 RAG System Launcher")
    st.markdown("### Configure your Brain (LLM) and Memory (Database)")
    
    profiles = load_profiles()
    
    # --- Layout ---
    col1, col2 = st.columns(2)
    
    # --- COLUMN 1: THE BRAIN (LLM) ---
    with col1:
        st.header("🧠 The Brain (LLM)")
        
        llm_options = ["Create New..."] + [p["name"] for p in profiles["llm_profiles"]]
        selected_llm_name = st.selectbox("Select LLM Profile", llm_options)
        
        llm_defaults = {"name": "", "provider": "Gemini", "api_key": "", "model_name": "gemini-1.5-flash"}
        if selected_llm_name != "Create New...":
            llm_defaults = next((p for p in profiles["llm_profiles"] if p["name"] == selected_llm_name), llm_defaults)

        with st.form("llm_form"):
            llm_name = st.text_input("Profile Name", value=llm_defaults["name"])
            llm_provider = st.selectbox("Provider", ["Gemini", "OpenAI", "Local (Ollama)"], index=0)
            llm_api_key = st.text_input("API Key", value=llm_defaults["api_key"], type="password")
            llm_model = st.text_input("Model Name", value=llm_defaults["model_name"])
            
            if st.form_submit_button("💾 Save LLM Profile"):
                if llm_name:
                    new_profile = {
                        "name": llm_name,
                        "provider": llm_provider,
                        "api_key": llm_api_key,
                        "model_name": llm_model
                    }
                    add_or_update_profile("llm_profiles", new_profile)
                    st.success(f"Saved LLM Profile: {llm_name}")
                    st.rerun()
                else:
                    st.error("Profile name is required.")

    # --- COLUMN 2: THE MEMORY (DB) ---
    with col2:
        st.header("💾 The Memory (SQL)")
        
        db_options = ["Create New..."] + [p["name"] for p in profiles["db_profiles"]]
        selected_db_name = st.selectbox("Select DB Profile", db_options)
        
        db_defaults = {"name": "", "url": "localhost", "db": "rag_db", "user": "user", "password": ""}
        if selected_db_name != "Create New...":
            db_defaults = next((p for p in profiles["db_profiles"] if p["name"] == selected_db_name), db_defaults)

        with st.form("db_form"):
            db_name = st.text_input("Profile Name", value=db_defaults["name"])
            db_url = st.text_input("Host URL (e.g., localhost)", value=db_defaults.get("url", ""))
            db_database = st.text_input("Database Name", value=db_defaults.get("db", ""))
            db_user = st.text_input("Username", value=db_defaults.get("user", ""))
            db_pass = st.text_input("Password", value=db_defaults.get("password", ""), type="password")
            
            if st.form_submit_button("💾 Save DB Profile"):
                if db_name:
                    new_profile = {
                        "name": db_name,
                        "url": db_url,
                        "db": db_database,
                        "user": db_user,
                        "password": db_pass
                    }
                    add_or_update_profile("db_profiles", new_profile)
                    st.success(f"Saved DB Profile: {db_name}")
                    st.rerun()
                else:
                    st.error("Profile name is required.")

    st.divider()

    # --- LAUNCH ACTION ---
    if st.button("🚀 Connect & Launch System", type="primary", use_container_width=True):
        if not llm_api_key:
            st.error("⚠️ LLM API Key is missing!")
            return
        if not db_pass:
            st.warning("⚠️ DB Password is empty (proceeding, but check if this is intended).")

        # Set Environment Variables for the entire application
        os.environ["GEMINI_API_KEY"] = llm_api_key
        os.environ["GENERATION_MODEL"] = llm_model  # <-- This is the crucial addition
        os.environ["POSTGRES_USER"] = db_user
        os.environ["POSTGRES_PASSWORD"] = db_pass
        os.environ["POSTGRES_DB"] = db_database
        full_db_url = f"postgresql://{db_user}:{db_pass}@{db_url}:5432/{db_database}"
        os.environ["DATABASE_URL"] = full_db_url
        
        # Update Session State
        st.session_state["is_initialized"] = True
        st.session_state["current_llm"] = llm_name
        st.session_state["current_db"] = db_name
        
        st.rerun()
