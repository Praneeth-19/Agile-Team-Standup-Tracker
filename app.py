import streamlit as st
import pandas as pd
import json
import os
import datetime
from pathlib import Path
import uuid
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import re
import matplotlib.pyplot as plt
import seaborn as sns
import csv

# Download NLTK resources
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

# Initialize session state variables
if 'current_sprint' not in st.session_state:
    st.session_state.current_sprint = "Sprint 1"
if 'team_members' not in st.session_state:
    st.session_state.team_members = []
if 'initialized' not in st.session_state:
    st.session_state.initialized = False

# Create necessary directories
DATA_DIR = Path("data")
SPRINTS_DIR = DATA_DIR / "sprints"
EXPORTS_DIR = DATA_DIR / "exports"

for directory in [DATA_DIR, SPRINTS_DIR, EXPORTS_DIR]:
    directory.mkdir(exist_ok=True)

# Helper functions for data management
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

# Initialize app data
def initialize_app():
    if not st.session_state.initialized:
        sprints = get_all_sprints()
        st.session_state.current_sprint = sprints[-1]  # Set to the latest sprint
        
        # Load team members from the latest sprint
        sprint_data = load_sprint_data(st.session_state.current_sprint)
        team_members = set()
        for entry in sprint_data:
            team_members.add(entry.get('team_member', ''))
        
        st.session_state.team_members = list(filter(None, team_members))
        st.session_state.initialized = True

# Agent functions
def summary_agent(sprint_data):
    """Summarize team updates"""
    if not sprint_data:
        return "No updates available for this sprint."
    
    # Group updates by date
    updates_by_date = {}
    for entry in sprint_data:
        date = entry.get('date', 'Unknown')
        if date not in updates_by_date:
            updates_by_date[date] = []
        updates_by_date[date].append(entry)
    
    summary = []
    for date, entries in sorted(updates_by_date.items()):
        summary.append(f"## Updates for {date}")
        for entry in entries:
            member = entry.get('team_member', 'Unknown')
            yesterday = entry.get('yesterday', 'No update')
            today = entry.get('today', 'No update')
            summary.append(f"### {member}")
            summary.append(f"**Yesterday:** {yesterday}")
            summary.append(f"**Today:** {today}")
            summary.append("")
    
    return "\n".join(summary)

def blocker_detector(sprint_data):
    """Detect blockers from team updates"""
    if not sprint_data:
        return "No blockers detected (no data available)."
    
    blockers = []
    blocker_keywords = ['block', 'blocker', 'stuck', 'waiting', 'depend', 'issue', 'problem', 'delay']
    
    for entry in sprint_data:
        member = entry.get('team_member', 'Unknown')
        date = entry.get('date', 'Unknown')
        blocker_text = entry.get('blockers', '')
        
        # Check explicit blockers field
        if blocker_text and blocker_text.lower() != 'none' and blocker_text.lower() != 'no blockers':
            blockers.append(f"- **{member}** ({date}): {blocker_text}")
            continue
            
        # Check today's tasks for blocker keywords
        today = entry.get('today', '').lower()
        yesterday = entry.get('yesterday', '').lower()
        
        for keyword in blocker_keywords:
            if keyword in today or keyword in yesterday:
                context = today if keyword in today else yesterday
                sentences = re.split(r'[.!?]+', context)
                for sentence in sentences:
                    if keyword in sentence:
                        blockers.append(f"- **{member}** ({date}): {sentence.strip()}")
                        break
                break
    
    if blockers:
        return "## Detected Blockers\n" + "\n".join(blockers)
    else:
        return "No blockers detected in the current sprint data."

def sprint_progress_estimator(sprint_data):
    """Estimate sprint progress"""
    if not sprint_data:
        return "No progress data available for this sprint."
    
    # Count completed vs planned tasks
    completed_tasks = 0
    planned_tasks = 0
    
    completion_keywords = ['complet', 'finish', 'done', 'implement', 'resolv', 'fix']
    planning_keywords = ['plan', 'will', 'going to', 'start', 'begin', 'work on']
    
    for entry in sprint_data:
        yesterday = entry.get('yesterday', '').lower()
        today = entry.get('today', '').lower()
        
        # Count completed tasks from yesterday's update
        for keyword in completion_keywords:
            completed_tasks += len(re.findall(r'\b' + keyword, yesterday))
        
        # Count planned tasks from today's update
        for keyword in planning_keywords:
            planned_tasks += len(re.findall(r'\b' + keyword, today))
    
    # Calculate progress percentage
    total_tasks = completed_tasks + planned_tasks
    progress_percentage = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    # Generate progress report
    report = [
        f"## Sprint Progress Estimate",
        f"- Completed tasks: {completed_tasks}",
        f"- Planned tasks: {planned_tasks}",
        f"- Progress: {progress_percentage:.1f}%"
    ]
    
    # Add sentiment analysis
    if progress_percentage < 30:
        report.append("⚠️ **Warning:** Sprint progress appears to be behind schedule.")
    elif progress_percentage > 70:
        report.append("✅ **Good progress:** Sprint is on track to be completed successfully.")
    else:
        report.append("🔄 **Moderate progress:** Sprint is moving forward but may need attention.")
    
    return "\n".join(report)

# Export functions
# Update the export_daily_digest function
def export_daily_digest(sprint_name, date=None):
    """Export daily digest to markdown file"""
    if date is None:
        date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    sprint_data = load_sprint_data(sprint_name)
    
    # Filter data for the specified date
    daily_data = [entry for entry in sprint_data if entry.get('date') == date]
    
    if not daily_data:
        return f"No data available for {date} in {sprint_name}"
    
    # Generate digest content
    digest = [
        f"# Daily Standup Digest - {sprint_name}",
        f"## Date: {date}",
        "\n## Team Updates\n"
    ]
    
    for entry in daily_data:
        member = entry.get('team_member', 'Unknown')
        digest.append(f"### {member}")
        digest.append(f"**Yesterday:** {entry.get('yesterday', 'No update')}")
        digest.append(f"**Today:** {entry.get('today', 'No update')}")
        digest.append(f"**Blockers:** {entry.get('blockers', 'None')}")
        digest.append("")
    
    # Add agent insights
    digest.append("## Blocker Analysis")
    digest.append(blocker_detector(daily_data))
    digest.append("\n## Progress Estimate")
    digest.append(sprint_progress_estimator(daily_data))
    
    # Save digest to file - UPDATED WITH UTF-8 ENCODING
    file_path = EXPORTS_DIR / f"daily_digest_{sprint_name.replace(' ', '_')}_{date}.md"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(digest))
    
    return file_path

# Update the export_weekly_digest function
def export_weekly_digest(sprint_name):
    """Export weekly digest to markdown file"""
    sprint_data = load_sprint_data(sprint_name)
    
    if not sprint_data:
        return f"No data available for {sprint_name}"
    
    # Get date range
    dates = sorted(set(entry.get('date') for entry in sprint_data))
    start_date = dates[0] if dates else "Unknown"
    end_date = dates[-1] if dates else "Unknown"
    
    # Generate digest content
    digest = [
        f"# Weekly Standup Digest - {sprint_name}",
        f"## Period: {start_date} to {end_date}",
        "\n## Sprint Summary\n"
    ]
    
    # Add summary agent insights
    digest.append(summary_agent(sprint_data))
    
    # Add blocker analysis
    digest.append("\n## Blocker Analysis")
    digest.append(blocker_detector(sprint_data))
    
    # Add progress estimate
    digest.append("\n## Sprint Progress")
    digest.append(sprint_progress_estimator(sprint_data))
    
    # Add team member activity
    team_activity = {}
    for entry in sprint_data:
        member = entry.get('team_member', 'Unknown')
        if member not in team_activity:
            team_activity[member] = 0
        team_activity[member] += 1
    
    digest.append("\n## Team Member Activity")
    for member, count in team_activity.items():
        digest.append(f"- **{member}**: {count} updates")
    
    # Save digest to file - UPDATED WITH UTF-8 ENCODING
    file_path = EXPORTS_DIR / f"weekly_digest_{sprint_name.replace(' ', '_')}.md"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(digest))
    
    return file_path

# Also update the save_sprint_data function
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

# Update the load_sprint_data function
def load_sprint_data(sprint_name):
    """Load sprint data from JSON file"""
    file_path = SPRINTS_DIR / f"{sprint_name.replace(' ', '_')}.json"
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

# Update the export_csv function
def export_csv(sprint_name):
    """Export sprint data to CSV file"""
    sprint_data = load_sprint_data(sprint_name)
    
    if not sprint_data:
        return f"No data available for {sprint_name}"
    
    # Define CSV fields
    fields = ['date', 'team_member', 'yesterday', 'today', 'blockers']
    
    # Save to CSV file - UPDATED WITH UTF-8 ENCODING
    file_path = EXPORTS_DIR / f"export_{sprint_name.replace(' ', '_')}.csv"
    with open(file_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for entry in sprint_data:
            # Filter only the fields we want
            row = {field: entry.get(field, '') for field in fields}
            writer.writerow(row)
    
    return file_path

# Main application UI
def main():
    st.title("Agile Team Standup Tracker")
    
    # Initialize app data
    initialize_app()
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Submit Update", "Team Dashboard", "Sprint Management", "Export Data"])
    
    # Sprint selection in sidebar
    sprints = get_all_sprints()
    selected_sprint = st.sidebar.selectbox("Select Sprint", sprints, index=sprints.index(st.session_state.current_sprint))
    st.session_state.current_sprint = selected_sprint
    
    # Team member management
    with st.sidebar.expander("Team Members"):
        new_member = st.text_input("Add team member")
        if st.button("Add Member") and new_member:
            if new_member not in st.session_state.team_members:
                st.session_state.team_members.append(new_member)
                st.success(f"Added {new_member} to the team!")
        
        # Display and allow removal of team members
        for i, member in enumerate(st.session_state.team_members):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(member)
            with col2:
                if st.button("Remove", key=f"remove_{i}"):
                    st.session_state.team_members.remove(member)
                    st.experimental_rerun()
    
    # Page content
    if page == "Submit Update":
        submit_update_page()
    elif page == "Team Dashboard":
        team_dashboard_page()
    elif page == "Sprint Management":
        sprint_management_page()
    elif page == "Export Data":
        export_data_page()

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
            digest_date = st.session_state.get('last_update_date', current_date)
            digest_path = export_daily_digest(st.session_state.current_sprint, digest_date)
            st.success(f"Daily digest created: {digest_path}")

def team_dashboard_page():
    st.header("Team Dashboard")
    
    # Load sprint data
    sprint_data = load_sprint_data(st.session_state.current_sprint)
    
    if not sprint_data:
        st.info(f"No data available for {st.session_state.current_sprint}. Submit updates to see them here.")
        return
    
    # Date filter
    dates = sorted(set(entry.get('date') for entry in sprint_data))
    selected_date = st.selectbox("Select Date", ["All Dates"] + dates)
    
    # Filter data by date if needed
    if selected_date != "All Dates":
        filtered_data = [entry for entry in sprint_data if entry.get('date') == selected_date]
    else:
        filtered_data = sprint_data
    
    # Display team updates
    st.subheader("Team Updates")
    
    for entry in filtered_data:
        with st.expander(f"{entry.get('team_member')} - {entry.get('date')}"):
            st.write(f"**Yesterday:** {entry.get('yesterday', 'No update')}")
            st.write(f"**Today:** {entry.get('today', 'No update')}")
            st.write(f"**Blockers:** {entry.get('blockers', 'None')}")
    
    # Agent insights
    st.subheader("AI Agent Insights")
    
    tab1, tab2, tab3 = st.tabs(["Summary", "Blockers", "Progress"])
    
    with tab1:
        st.markdown(summary_agent(filtered_data))
    
    with tab2:
        st.markdown(blocker_detector(filtered_data))
    
    with tab3:
        st.markdown(sprint_progress_estimator(filtered_data))
        
        # Add a simple visualization
        if filtered_data:
            # Count updates by team member
            member_counts = {}
            for entry in filtered_data:
                member = entry.get('team_member', 'Unknown')
                if member not in member_counts:
                    member_counts[member] = 0
                member_counts[member] += 1
            
            # Create a bar chart
            fig, ax = plt.subplots()
            members = list(member_counts.keys())
            counts = list(member_counts.values())
            
            sns.barplot(x=members, y=counts, ax=ax)
            ax.set_title('Updates by Team Member')
            ax.set_xlabel('Team Member')
            ax.set_ylabel('Number of Updates')
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            st.pyplot(fig)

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
                with open(file_path, 'w') as f:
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

def export_data_page():
    st.header("Export Data")
    
    # Select sprint to export
    sprints = get_all_sprints()
    export_sprint = st.selectbox("Select Sprint to Export", sprints)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Export Daily Digest"):
            # Select date for daily digest
            sprint_data = load_sprint_data(export_sprint)
            dates = sorted(set(entry.get('date') for entry in sprint_data))
            
            if not dates:
                st.error(f"No data available for {export_sprint}")
            else:
                selected_date = st.selectbox("Select Date", dates)
                if st.button("Generate", key="gen_daily"):
                    digest_path = export_daily_digest(export_sprint, selected_date)
                    st.success(f"Daily digest created: {digest_path}")
    
    with col2:
        if st.button("Export Weekly Digest"):
            digest_path = export_weekly_digest(export_sprint)
            st.success(f"Weekly digest created: {digest_path}")
    
    with col3:
        if st.button("Export to CSV"):
            csv_path = export_csv(export_sprint)
            st.success(f"CSV export created: {csv_path}")
    
    # View exports
    st.subheader("Available Exports")
    exports = list(EXPORTS_DIR.glob("*.*"))
    
    if exports:
        for export_file in exports:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(export_file.name)
            with col2:
                if st.button("View", key=f"view_{export_file.name}"):
                    with open(export_file, 'r') as f:
                        content = f.read()
                    st.download_button(
                        label="Download",
                        data=content,
                        file_name=export_file.name,
                        mime="text/plain"
                    )
                    
                    # Display content based on file type
                    if export_file.suffix == '.md':
                        st.markdown(content)
                    elif export_file.suffix == '.csv':
                        df = pd.read_csv(export_file)
                        st.dataframe(df)
    else:
        st.info("No exports available. Generate exports using the buttons above.")

if __name__ == "__main__":
    main()