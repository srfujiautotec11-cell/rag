# RAG System Development Roadmap

This document outlines the strategic roadmap for evolving the RAG system from its current state into a production-grade, professional knowledge management platform.

---

## **Phase 1: Completed Milestones (The Foundation)**

*   **✅ Core Engine:** Built a robust RAG pipeline using PostgreSQL (`pgvector`) and Google Gemini.
*   **✅ Dynamic Launcher:** Implemented a startup configuration screen allowing users to "Mix & Match" LLM and Database profiles.
*   **✅ Swappable Knowledge Bases:** Created the "Knowledge Base Manager" to allow instant wiping and injection of distinct datasets ("Cartridges").
*   **✅ Modern UX:** Standardized all file interactions with Drag-and-Drop uploaders and smart folder selectors.
*   **✅ Backend Modernization:** Migrated to the official `google-genai` SDK, unlocking access to the latest models (Gemini 2.5 Flash).

---

## **Phase 2: Enhancing Intelligence & Flexibility**

**Objective:** Expand the system's reasoning capabilities and support for more diverse data sources.

*   **Task 1: Multi-Provider Support (Ollama Integration)**
    *   **Goal:** Fully implement the "Local" option in the Launcher.
    *   **Action:** Wire up the `ChatOllama` integration in `generator.py` to support completely offline inference using models like Llama 3 or Mistral.
    *   **Benefit:** Privacy-first operation and zero API costs.

*   **Task 2: Advanced Document Parsing (OCR)**
    *   **Goal:** Unlock data trapped in scanned PDFs and images.
    *   **Action:** Integrate an OCR library (like Tesseract or a vision-capable LLM) into the `DocumentProcessor`.
    *   **Benefit:** Allows the system to "read" scanned contracts, receipts, and handwritten notes.

*   **Task 3: Chat History Management**
    *   **Goal:** Allow users to browse and resume past conversations.
    *   **Action:** Build a "History" tab that reads from the `logs/` directory and displays past chat sessions in a readable format.
    *   **Benefit:** Turns the system into a long-term research companion.

---

## **Phase 3: The "Showcase" & Public Release**

**Objective:** Polish the project for open-source contribution and professional presentation.

*   **Task 1: The "Whitepaper" Case Study**
    *   **Action:** Write a formal document titled "A Hybrid-Cloud RAG Architecture for Secure Knowledge Management."
    *   **Benefit:** Serves as a professional portfolio piece demonstrating architectural expertise.

*   **Task 2: Containerization (Docker)**
    *   **Action:** Create a `Dockerfile` for the Streamlit app itself, not just the database.
    *   **Benefit:** Allows users to launch the *entire* stack (App + DB) with a single `docker-compose up` command.

*   **Task 3: Community Documentation**
    *   **Action:** Create a `CONTRIBUTING.md` guide for other developers.
    *   **Benefit:** Encourages open-source collaboration and improvements.
