import os
import json
from datetime import datetime

HISTORY_FILE = "interview_history.json"
RESUME_PROFILE_FILE = "candidate_resume.json"


def save_candidate_resume(resume_text: str, filename: str = "") -> bool:
    """Persist the candidate's resume text so it survives across sessions."""
    data = {
        "resume_text": resume_text,
        "filename": filename,
        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    try:
        with open(RESUME_PROFILE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving resume: {e}")
        return False


def load_candidate_resume() -> dict:
    """Load the persisted candidate resume. Returns {} if none saved."""
    if not os.path.exists(RESUME_PROFILE_FILE):
        return {}
    try:
        with open(RESUME_PROFILE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading resume: {e}")
        return {}


def clear_candidate_resume() -> bool:
    """Remove the persisted resume so the user can upload a new one."""
    if os.path.exists(RESUME_PROFILE_FILE):
        try:
            os.remove(RESUME_PROFILE_FILE)
            return True
        except Exception as e:
            print(f"Error clearing resume: {e}")
            return False
    return True

def load_all_sessions():
    """Load all saved interview sessions from the JSON file."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading sessions: {e}")
        return []

def save_session(session_data):
    """Save an interview session to the JSON file."""
    sessions = load_all_sessions()
    
    # Check if this session already exists and update it, otherwise append
    session_id = session_data.get("session_id")
    existing_index = -1
    for i, s in enumerate(sessions):
        if s.get("session_id") == session_id:
            existing_index = i
            break
            
    if existing_index != -1:
        sessions[existing_index] = session_data
    else:
        sessions.append(session_data)
        
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(sessions, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving session: {e}")
        return False

def get_session_by_id(session_id):
    """Retrieve a single session by its unique ID."""
    sessions = load_all_sessions()
    for s in sessions:
        if s.get("session_id") == session_id:
            return s
    return None

def delete_session(session_id):
    """Delete a session by its unique ID."""
    sessions = load_all_sessions()
    sessions = [s for s in sessions if s.get("session_id") != session_id]
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(sessions, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error deleting session: {e}")
        return False
