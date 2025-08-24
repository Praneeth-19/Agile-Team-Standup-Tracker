import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

from models.data_manager import load_sprint_data
from agents.summary_agent import summary_agent
from agents.blocker_detector import blocker_detector
from agents.progress_estimator import sprint_progress_estimator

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