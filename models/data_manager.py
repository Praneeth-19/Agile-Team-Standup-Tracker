import json
import os
import datetime
from pathlib import Path

# Create necessary directories
DATA_DIR = Path("data")
SPRINTS_DIR = DATA_DIR / "sprints"
EXPORTS_DIR = DATA_DIR / "exports"

for directory in [DATA_DIR, SPRINTS_DIR, EXPORTS_DIR]:
    directory.mkdir(exist_ok=True)

def save_sprint_data(sprint_name, data):
    """Save sprint data to JSON file"""
    file_path = SPRINTS_DIR / f"{sprint_name.replace(' ', '_')}.json"
    
    # Load existing data if file exists
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
        # Append new data
        existing_data.append(data)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, indent=2)
    else:
        # Create new file with data in a list
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump([data], f, indent=2)

def load_sprint_data(sprint_name):
    """Load sprint data from JSON file"""
    file_path = SPRINTS_DIR / f"{sprint_name.replace(' ', '_')}.json"
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def get_all_sprints():
    """Get list of all sprints"""
    sprints = []
    for file in SPRINTS_DIR.glob("*.json"):
        sprint_name = file.stem.replace('_', ' ')
        sprints.append(sprint_name)
    return sprints if sprints else ["Sprint 1"]