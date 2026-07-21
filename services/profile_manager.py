import json
import os
from config import config

# Use the configured save path for the profiles file
# This ensures it lives in 'output/' (or whatever is in .env) instead of the root
DATA_DIR = config.FILE_SAVE_PATH
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

PROFILE_FILE = os.path.join(DATA_DIR, "profiles.json")

DEFAULT_PROFILE_STRUCTURE = {
    "llm_profiles": [
        {
            "name": "Default Gemini",
            "provider": "Gemini",
            "api_key": "",
            "model_name": "gemini-1.5-flash"
        }
    ],
    "db_profiles": []
}

def load_profiles():
    """Loads profiles from JSON. Creates file with defaults if missing."""
    # Ensure the directory exists (in case it was deleted)
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    if not os.path.exists(PROFILE_FILE):
        save_profiles(DEFAULT_PROFILE_STRUCTURE)
        return DEFAULT_PROFILE_STRUCTURE
    
    try:
        with open(PROFILE_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return DEFAULT_PROFILE_STRUCTURE

def save_profiles(data):
    """Saves the profile dictionary to JSON."""
    with open(PROFILE_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def add_or_update_profile(section, profile_data):
    """
    Updates a profile if the name exists, or appends a new one.
    section: 'llm_profiles' or 'db_profiles'
    """
    data = load_profiles()
    profiles = data.get(section, [])
    
    # Check if profile with this name exists
    existing_index = next((index for (index, d) in enumerate(profiles) if d["name"] == profile_data["name"]), None)
    
    if existing_index is not None:
        profiles[existing_index] = profile_data
    else:
        profiles.append(profile_data)
    
    data[section] = profiles
    save_profiles(data)
