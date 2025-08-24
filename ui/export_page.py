import streamlit as st
import pandas as pd
from pathlib import Path

from models.data_manager import load_sprint_data, get_all_sprints
from utils.export_utils import export_daily_digest, export_weekly_digest, export_csv
from models.data_manager import EXPORTS_DIR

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
                    with open(export_file, 'r', encoding='utf-8') as f:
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