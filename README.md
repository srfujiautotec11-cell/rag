### 📦 Installation

*Prerequisites: Python 3.10+.*

**1. Clone the repo**
```bash
git clone https://github.com/srfujiautotec11-cell/rag.git
cd rag
```

**2. The Fork in the Road: Database Setup**

You need a PostgreSQL database with the `pgvector` extension. Choose your path:

**Option A: The "Cheat Code" (Docker) - RECOMMENDED ⭐️**

This creates a database container instantly. No manual installation required.
*Prerequisite: Docker Desktop installed and running.*

```bash
docker-compose up -d
```
Your Database URL will be: `postgresql://user:password@localhost:5432/ragdb`

**Option B: The "Hard Way" (Manual Setup) 🛠️**

If you cannot use Docker, you must install PostgreSQL locally and manually build the `pgvector` extension.
> **Warning:** This can be difficult on Windows/Mac. Expect to spend time compiling libraries.

Once installed, create a database named `ragdb` and enable the extension: `CREATE EXTENSION vector;`
Your Database URL will be: `postgresql://[user]:[password]@localhost:5432/ragdb`

**Option C: Existing Database**

If you already have a Postgres instance with `pgvector` hosted elsewhere (e.g., Supabase, Neon, AWS), just have your connection string ready.

**3. Configure Environment**

Now that you have your Database URL, create a `.env` file in the root directory.

*Example `.env` content:*
```ini
# Database (Use the URL from Step 2)
DATABASE_URL="postgresql://user:password@localhost:5432/ragdb"

# Brain Selection (Choose ONE)
# --- Option 1: Hybrid (Gemini) ---
LLM_SOURCE="gemini"
GEMINI_API_KEY="your_key_here"

# --- Option 2: Local (Ollama) ---
# LLM_SOURCE="ollama"
# OLLAMA_BASE_URL="http://localhost:11434"
# OLLAMA_MODEL="llama3"

# --- User Data & Storage ---
# This path will store your Profiles, Chat Logs, and Ingestion Output.
# It is automatically ignored by Git to protect your privacy.
FILE_SAVE_PATH="output"
```

**4. Install Dependencies**
```bash
pip install -r requirements.txt
```

**5. Initialize the Knowledge Base**

This script prepares the database tables.
```bash
python scripts/initialize_db.py
```

### 🚀 Usage

**Option 1: The Easy Way (Windows)**
Double-click the `launch_rag.bat` file in the project folder. This will automatically activate the environment and launch the app.

**Option 2: The Manual Way (Terminal)**
```bash
streamlit run app.py
```

**The Launcher:**
On startup, you will be greeted by the **System Launcher**.
- **Mix & Match:** Create and save multiple profiles for different LLMs (Gemini, OpenAI, Local) and Databases.
- **Connect:** Select your desired "Brain" and "Memory" combination and click "Connect & Launch."

**The Main App:**
- **Upload:** Use the sidebar to ingest new PDFs or Text files.
- **Chat:** Ask questions like "What are the key risks mentioned in the roadmap?"
    - *Toggle Chat Logging:* Use the sidebar switch to enable/disable saving your conversation history to the `logs/` folder.
- **Ingest:** Use the "Automated Document Ingestion" tab to batch-process folders of documents.
    - *Drag & Drop:* Simply drop your files to process them.
- **Manage:** Use the "Knowledge Base Manager" tab to wipe and replace your entire database with a new set of documents ("Swappable Cartridges").

### 🗺️ Project Structure

We use a modular architecture to prevent "Spaghetti Code":

- `app.py`: The main application entry point and UI logic.
- `launcher.py`: The startup configuration interface.
- `launch_rag.bat`: One-click launch script for Windows.
- `/services`: The core logic (Document processing, Embeddings, Generation, Profile Management).
- `/infra`: Database connections and lower-level configurations.
- `/data`: Storage for your raw documents (sample.pdf, etc.).
- `/scripts`: Utilities for database setup and maintenance.
- `/docs`: Detailed framework documentation and guides.

### 🔮 Current Limitations:

- Currently optimized for English text.
- PDF tables are parsed as raw text (OCR not yet implemented).

*Created by BartOS.Dev.Jasper. Licensed under MIT.*
