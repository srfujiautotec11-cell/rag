import subprocess
import sys
import time
import os
import signal

def main():
    """The main entrypoint for the application with a more aggressive shutdown."""
    
    command = ["streamlit", "run", "app.py", "--server.port", "5000", "--server.address", "0.0.0.0"]
    
    print("🚀 Starting RAG System on port 5000...")
    
    # Use Popen to have more control over the process
    process = subprocess.Popen(command)
    
    try:
        # Wait for the process to complete. 
        # This script will block here until the subprocess is terminated.
        process.wait()
                
    except KeyboardInterrupt:
        # This block is triggered when you press Ctrl+C in the terminal
        # or when PyCharm sends the stop signal.
        print("\n🛑 KeyboardInterrupt received. Forcibly terminating subprocess...")
        process.kill()  # Use kill() for a more forceful shutdown
        print("✅ Subprocess terminated.")
    finally:
        # A final check to make sure nothing is left running
        if process.poll() is None:
            print("Final cleanup: Forcibly killing lingering process.")
            process.kill()
        print("Shutdown complete.")

if __name__ == "__main__":
    main()
