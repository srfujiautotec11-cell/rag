import streamlit as st
import os
import io
import glob
from docx import Document
from config import config
from services.document_processor import document_processor
from services.embeddings import embedding_service
from services.generator import generator_service
from services.vector_store import vector_store
from datetime import datetime
from launcher import render_launcher

# --- Helper function to get a list of directories ---
def get_folder_list(root_path='.'):
    """Scans for directories and returns a list of their paths."""
    folders = []
    try:
        for entry in os.scandir(root_path):
            if entry.is_dir():
                if not entry.name.startswith('.'):
                    folders.append(entry.path)
    except Exception:
        pass
    return folders

# --- Helper Functions for Checkbox Toggling ---
def toggle_all_docs(doc_ids):
    select_all_status = st.session_state.get('select_all_docs', False)
    for doc_id in doc_ids:
        st.session_state[f'doc_select_{doc_id}'] = select_all_status

def toggle_all_output_files(file_paths):
    select_all_status = st.session_state.get('select_all_output', False)
    for file_path in file_paths:
        st.session_state[f'del_{file_path}'] = select_all_status

def main_app():
    """The main RAG application interface."""
    st.title("📚 Personal Knowledge Base RAG System")
    
    # --- Sidebar ---
    llm_profile = st.session_state.get("current_llm", "Unknown")
    db_profile = st.session_state.get("current_db", "Unknown")
    
    with st.sidebar:
        st.success(f"🧠 Brain: **{llm_profile}**")
        st.info(f"💾 Memory: **{db_profile}**")
        if st.button("🔄 Switch Profile / Logout", key="logout_button"):
            st.session_state["is_initialized"] = False
            st.rerun()
        
        st.divider()
        st.toggle("Enable Chat Logging", key="chat_logging_enabled", value=True)

    # --- Chat Logging Functionality ---
    LOGS_DIR = os.path.join(config.FILE_SAVE_PATH, "logs")
    if not os.path.exists(LOGS_DIR):
        os.makedirs(LOGS_DIR)

    if 'log_filename' not in st.session_state:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        st.session_state.log_filename = os.path.join(LOGS_DIR, f"chat_history_{timestamp}.txt")

    def save_message_to_file(role, message):
        if st.session_state.get("chat_logging_enabled", False):
            with open(st.session_state.log_filename, "a", encoding="utf-8") as f:
                f.write(f"[{role.upper()}]: {message}\n\n")

    # --- Main Application Tabs ---
    tab1, tab2, tab3, tab4 = st.tabs(["📄 Documents", "💬 Ask Questions", "📥 Document Ingestion", "🔀 Knowledge Base Manager"])

    # --- TAB 1: DOCUMENTS ---
    with tab1:
        st.header("Upload Documents to Knowledge Base")
        col1, col2 = st.columns([2, 1])
        with col1:
            uploaded_files = st.file_uploader(
                "Choose files to add to Memory", 
                type=config.ALLOWED_FILE_TYPES, 
                accept_multiple_files=True,
                key="uploader_tab1"
            )
        with col2:
            category = st.text_input("Category", placeholder="e.g., Python, Family, Personal", key="doc_category")
        
        if st.button("Upload & Process", type="primary"):
            if not uploaded_files:
                st.error("Please select at least one file to upload.")
            else:
                total_files = len(uploaded_files)
                progress_bar = st.progress(0, text="Starting upload...")
                error_occurred = False
                for i, uploaded_file in enumerate(uploaded_files):
                    progress_text = f"Processing file {i + 1}/{total_files}: {uploaded_file.name}"
                    progress_bar.progress((i) / total_files, text=progress_text)
                    try:
                        file_bytes = uploaded_file.getvalue()
                        file_type = uploaded_file.name.split('.')[-1].lower()
                        file_hash = document_processor.compute_file_hash(file_bytes)
                        file_stream = io.BytesIO(file_bytes)
                        text = document_processor.extract_text(file_stream, file_type)
                        chunks = document_processor.chunk_text(text)
                        embeddings = embedding_service.generate_embeddings_batch(chunks)
                        document_id = vector_store.store_document(
                            filename=uploaded_file.name,
                            file_type=file_type,
                            category=st.session_state.doc_category or "Uncategorized",
                            file_hash=file_hash
                        )
                        vector_store.store_chunks(document_id, chunks, embeddings)
                        st.success(f"✅ Successfully processed '{uploaded_file.name}'")
                    except Exception as e:
                        st.error(f"Error processing '{uploaded_file.name}': {str(e)}")
                        error_occurred = True
                progress_bar.progress(1.0, text="All files processed!")
                if not error_occurred:
                    st.rerun()
        
        st.divider()
        st.header("Your Documents")
        documents = vector_store.get_all_documents()
        if not documents:
            st.info("No documents uploaded yet. Upload your first document above!")
        else:
            doc_ids = [doc['id'] for doc in documents]
            st.checkbox("Select All / Deselect All", key="select_all_docs", on_change=toggle_all_docs, args=(doc_ids,))
            with st.form("delete_documents_form"):
                for doc in documents:
                    with st.expander(f"📄 {doc['filename']} ({doc['category']})"):
                        col1, col2, col3, col4 = st.columns([3, 2, 3, 1])
                        with col1:
                            st.write(f"**Type:** {doc['file_type']}")
                        with col2:
                            st.write(f"**Chunks:** {doc['total_chunks']}")
                        with col3:
                            st.write(f"**Uploaded:** {doc['upload_date'].strftime('%Y-%m-%d %H:%M')}")
                        with col4:
                            st.checkbox("Select", key=f"doc_select_{doc['id']}")
                submitted = st.form_submit_button("Delete Selected Documents")
                if submitted:
                    ids_to_delete = [doc['id'] for doc in documents if st.session_state.get(f"doc_select_{doc['id']}")]
                    if not ids_to_delete:
                        st.warning("No documents selected for deletion.")
                    else:
                        deleted_count = 0
                        for doc_id in ids_to_delete:
                            try:
                                vector_store.delete_document(doc_id)
                                deleted_count += 1
                            except Exception as e:
                                st.error(f"Failed to delete document with ID {doc_id}: {e}")
                        if deleted_count > 0:
                            st.success(f"Successfully deleted {deleted_count} document(s).")
                        st.rerun()

    # --- TAB 2: ASK QUESTIONS ---
    with tab2:
        st.header("Ask Questions")
        documents = vector_store.get_all_documents()
        if not documents:
            st.warning("⚠️ No documents in your knowledge base yet. Please upload some documents first!")
        else:
            st.info(f"📚 Knowledge base contains {len(documents)} document(s)")
            if 'messages' not in st.session_state:
                st.session_state.messages = []
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    if "sources" in message:
                        with st.expander("📑 Sources"):
                            for source in message["sources"]:
                                st.write(f"- {source['filename']} (similarity: {source['similarity']:.2%})")
            if prompt := st.chat_input("Ask a question about your documents..."):
                st.session_state.messages.append({"role": "user", "content": prompt})
                save_message_to_file("user", prompt)
                with st.chat_message("user"):
                    st.markdown(prompt)
                if prompt.strip() == "?":
                    response = "James Leroy Pearson Jr. Foward we go as the flames grow!!"
                    with st.chat_message("assistant"):
                        st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    save_message_to_file("assistant", response)
                else:
                    with st.chat_message("assistant"):
                        with st.spinner("Searching knowledge base..."):
                            query_embedding = embedding_service.generate_query_embedding(prompt)
                            context_chunks = vector_store.search_similar(query_embedding, top_k=config.TOP_K_RESULTS)
                            if not context_chunks:
                                response = "I couldn't find any relevant information in your knowledge base to answer this question."
                            else:
                                response = generator_service.generate_response(prompt, context_chunks)
                            st.markdown(response)
                            if context_chunks:
                                with st.expander("📑 Sources"):
                                    for chunk in context_chunks:
                                        st.write(f"- {chunk['filename']} (similarity: {chunk['similarity']:.2%})")
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response,
                        "sources": [{"filename": c["filename"], "similarity": c["similarity"]} for c in context_chunks] if context_chunks else []
                    })
                    save_message_to_file("assistant", response)

    # --- TAB 3: DOCUMENT INGESTION ---
    with tab3:
        st.header("Automated Document Ingestion")
        st.markdown("Process raw files into chunked Word documents.")
        
        uploaded_ingest_files = st.file_uploader(
            "Drop files to process (PDF, DOCX, TXT)", 
            type=['pdf', 'docx', 'txt'], 
            accept_multiple_files=True,
            key="uploader_tab3"
        )

        folder_options = get_folder_list()
        folder_options.insert(0, "Type path manually...")

        output_path_selection = st.selectbox(
            "Select Output Folder",
            folder_options,
            key="output_path_select",
            index=folder_options.index(config.FILE_SAVE_PATH) if config.FILE_SAVE_PATH in folder_options else 0
        )
        if output_path_selection == "Type path manually...":
            output_path = st.text_input("Enter Output Folder Path", value=config.FILE_SAVE_PATH, key="output_path_manual")
        else:
            output_path = output_path_selection

        if st.button("Start Processing", type="primary", key="auto_ingestion_process"):
            if not uploaded_ingest_files:
                st.error("Please drag and drop at least one file to process.")
            elif not output_path:
                st.error("Please select or enter an output folder path.")
            else:
                if not os.path.exists(output_path):
                    os.makedirs(output_path)
                
                total_files = len(uploaded_ingest_files)
                st.info(f"Starting processing for {total_files} files...")
                progress_bar = st.progress(0, text=f"Found {total_files} files to process.")
                
                for i, uploaded_file in enumerate(uploaded_ingest_files):
                    file_name = uploaded_file.name
                    progress_text = f"Processing file {i + 1}/{total_files}: {file_name}"
                    progress_bar.progress((i) / total_files, text=progress_text)
                    try:
                        file_type = file_name.split('.')[-1].lower()
                        file_stream = io.BytesIO(uploaded_file.getvalue())
                        
                        text = document_processor.extract_text(file_stream, file_type)
                        chunks = [text[j:j+2000] for j in range(0, len(text), 2000)]
                        
                        for chunk_index, chunk in enumerate(chunks):
                            doc = Document()
                            header = f"Source: {file_name}"
                            doc.add_paragraph(header)
                            doc.add_paragraph(chunk)
                            output_filename_base = os.path.splitext(file_name)[0]
                            output_filename = f"{output_filename_base}{chunk_index+1}.docx"
                            output_file_path = os.path.join(output_path, output_filename)
                            doc.save(output_file_path)
                        st.success(f"✅ Successfully processed and saved '{file_name}'")
                    except Exception as e:
                        st.error(f"Error processing '{file_name}': {str(e)}")
                
                progress_bar.progress(1.0, text="All files processed!")
                st.info(f"All processed files have been saved to '{output_path}'")
                st.rerun()

        st.divider()
        st.header("Manage Output Files")
        if not output_path or not os.path.isdir(output_path):
            st.info("Enter a valid output path above to see and manage processed files.")
        else:
            processed_files = glob.glob(os.path.join(output_path, "*.docx"))
            if not processed_files:
                st.info("No processed files found in the output directory.")
            else:
                st.checkbox(
                    "Select All / Deselect All", 
                    key="select_all_output",
                    on_change=toggle_all_output_files,
                    args=(processed_files,)
                )
                with st.form("delete_output_form"):
                    for file_path in processed_files:
                        st.checkbox(os.path.basename(file_path), key=f"del_{file_path}")
                    submitted = st.form_submit_button("Delete Selected Files")
                    if submitted:
                        files_to_delete = [f for f in processed_files if st.session_state.get(f"del_{f}")]
                        if not files_to_delete:
                            st.warning("No files selected for deletion.")
                        else:
                            deleted_count = 0
                            for f_path in files_to_delete:
                                try:
                                    os.remove(f_path)
                                    deleted_count += 1
                                except Exception as e:
                                    st.error(f"Failed to delete {os.path.basename(f_path)}: {e}")
                            if deleted_count > 0:
                                st.success(f"Successfully deleted {deleted_count} file(s).")
                            st.rerun()

    # --- TAB 4: KNOWLEDGE BASE MANAGER (Wipe & Inject) ---
    with tab4:
        st.header("🔀 Knowledge Base Manager")
        st.markdown("""
        **Danger Zone:** This tool allows you to completely wipe the current database and inject a new set of documents.
        Use this to swap between different knowledge bases (e.g., 'Financials' vs 'Research').
        """)
        
        st.divider()
        
        st.subheader("1. Select Source Knowledge Base")
        # Standardize to file_uploader for consistency
        files_to_inject = st.file_uploader(
            "Drop processed .docx files to inject",
            type=['docx'],
            accept_multiple_files=True,
            key="uploader_tab4"
        )

        st.subheader("2. Wipe & Inject")
        
        confirm_wipe = st.checkbox("I understand that this will DELETE ALL current documents from the database.", key="confirm_wipe")
        
        if st.button("🚨 Wipe Database & Inject New Knowledge", type="primary", key="wipe_inject_btn"):
            if not confirm_wipe:
                st.error("You must check the confirmation box to proceed.")
            elif not files_to_inject:
                st.error("Please upload at least one .docx file to inject.")
            else:
                # A. Wipe Data
                try:
                    with st.spinner("Wiping database..."):
                        vector_store.wipe_all_data()
                    st.success("✅ Database wiped successfully.")
                except Exception as e:
                    st.error(f"Failed to wipe database: {e}")
                    st.stop()

                # B. Inject New Data
                total_files = len(files_to_inject)
                progress_bar = st.progress(0, text=f"Injecting {total_files} documents...")
                
                success_count = 0
                for i, file_to_inject in enumerate(files_to_inject):
                    file_name = file_to_inject.name
                    progress_bar.progress((i) / total_files, text=f"Injecting: {file_name}")
                    
                    try:
                        file_bytes = file_to_inject.getvalue()
                        file_stream = io.BytesIO(file_bytes)
                        
                        file_hash = document_processor.compute_file_hash(file_bytes)
                        text = document_processor.extract_text(file_stream, "docx")
                        chunks = document_processor.chunk_text(text)
                        embeddings = embedding_service.generate_embeddings_batch(chunks)
                        
                        document_id = vector_store.store_document(
                            filename=file_name,
                            file_type="docx",
                            category="Imported Knowledge Base",
                            file_hash=file_hash
                        )
                        vector_store.store_chunks(document_id, chunks, embeddings)
                        success_count += 1
                        
                    except Exception as e:
                        st.error(f"Failed to inject {file_name}: {e}")
                
                progress_bar.progress(1.0, text="Injection Complete!")
                st.success(f"🎉 Successfully injected {success_count} documents into the Knowledge Base.")
                st.balloons()

if __name__ == "__main__":
    st.set_page_config(page_title="RAG Knowledge Base", page_icon="🧠", layout="wide")
    st.session_state["is_initialized"] = True
    st.session_state["current_llm"] = config.OLLAMA_MODEL if config.LLM_SOURCE == "ollama" else config.GENERATION_MODEL
    st.session_state["current_db"] = "PostgreSQL"
    main_app()
