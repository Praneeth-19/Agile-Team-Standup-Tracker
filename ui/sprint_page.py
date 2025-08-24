import streamlit as st
import pandas as pd
import json
from pathlib import Path

from models.data_manager import get_all_sprints, load_sprint_data, SPRINTS_DIR

def sprint_management_page():
    st.header("Sprint Management")
    
    # Create new sprint
    st.subheader("Create New Sprint")
    with st.form("new_sprint_form"):
        new_sprint_name = st.text_input("Sprint Name")
        create_sprint = st.form_submit_button("Create Sprint")
        
        if create_sprint and new_sprint_name:
            # Check if sprint already exists
            if new_sprint_name in get_all_sprints():
                st.error(f"Sprint '{new_sprint_name}' already exists.")
            else:
                # Create empty sprint file
                file_path = SPRINTS_DIR / f"{new_sprint_name.replace(' ', '_')}.json"
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump([], f)
                
                st.success(f"Sprint '{new_sprint_name}' created successfully!")
                st.session_state.current_sprint = new_sprint_name
                st.experimental_rerun()
    
    # View sprint statistics
    st.subheader("Sprint Statistics")
    sprints = get_all_sprints()
    
    sprint_stats = []
    for sprint in sprints:
        sprint_data = load_sprint_data(sprint)
        team_members = set(entry.get('team_member', '') for entry in sprint_data)
        team_members = list(filter(None, team_members))
        
        dates = set(entry.get('date', '') for entry in sprint_data)
        dates = list(filter(None, dates))
        
        sprint_stats.append({
            "Sprint": sprint,
            "Updates": len(sprint_data),
            "Team Members": len(team_members),
            "Days": len(dates)
        })
    
    if sprint_stats:
        st.table(pd.DataFrame(sprint_stats))
    else:
        st.info("No sprints available.")