@echo off
echo ========================================================
echo      Starting Personal Knowledge Base RAG System
echo ========================================================
echo.

:: Check if the virtual environment exists
if not exist ".venv" (
    echo [ERROR] Virtual environment not found!
    echo Please run 'python -m venv .venv' and 'pip install -r requirements.txt' first.
    pause
    exit /b
)

:: Activate the virtual environment
call .venv\Scripts\activate

:: Run the Streamlit application
echo Launching Streamlit...
streamlit run app.py --server.port 5000

:: Deactivate when done (though closing the window usually handles this)
deactivate

pause
