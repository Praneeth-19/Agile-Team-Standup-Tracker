import streamlit as st
import datetime
import uuid

from models.data_manager import save_sprint_data

def submit_update_page():
    st.header("Submit Daily Standup Update")
    
    # Form for submitting updates
    update_submitted = False
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    with st.form("standup_form"):
        date = st.date_input("Date", datetime.datetime.now()).strftime("%Y-%m-%d")
        
        # Team member selection
        if st.session_state.team_members:
            team_member = st.selectbox("Team Member", st.session_state.team_members)
        else:
            team_member = st.text_input("Team Member")
            st.info("Tip: Add team members in the sidebar to enable selection.")
        
        yesterday = st.text_area("What did you accomplish yesterday?")
        today = st.text_area("What are you working on today?")
        blockers = st.text_area("Any blockers or impediments?")
        
        submitted = st.form_submit_button("Submit Update")
        
        if submitted:
            if not team_member:
                st.error("Please enter a team member name.")
            else:
                # Save the update
                update_data = {
                    "id": str(uuid.uuid4()),
                    "date": date,
                    "team_member": team_member,
                    "yesterday": yesterday,
                    "today": today,
                    "blockers": blockers,
                    "timestamp": datetime.datetime.now().isoformat()
                }
                
                save_sprint_data(st.session_state.current_sprint, update_data)
                
                # Add team member to the list if not already there
                if team_member not in st.session_state.team_members:
                    st.session_state.team_members.append(team_member)
                
                st.success("Update submitted successfully!")
                update_submitted = True
                st.session_state.last_update_date = date
    
    # Offer to generate daily digest - MOVED OUTSIDE THE FORM
    if update_submitted or 'last_update_date' in st.session_state:
        if st.button("Generate Daily Digest"):
            from utils.export_utils import export_daily_digest
            digest_date = st.session_state.get('last_update_date', current_date)
            digest_path = export_daily_digest(st.session_state.current_sprint, digest_date)
            st.success(f"Daily digest created: {digest_path}")