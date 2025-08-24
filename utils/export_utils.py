import datetime
import csv
from pathlib import Path

from models.data_manager import load_sprint_data, EXPORTS_DIR
from agents.summary_agent import summary_agent
from agents.blocker_detector import blocker_detector
from agents.progress_estimator import sprint_progress_estimator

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
    
    # Save digest to file
    file_path = EXPORTS_DIR / f"daily_digest_{sprint_name.replace(' ', '_')}_{date}.md"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(digest))
    
    return file_path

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
    
    # Save digest to file
    file_path = EXPORTS_DIR / f"weekly_digest_{sprint_name.replace(' ', '_')}.md"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(digest))
    
    return file_path

def export_csv(sprint_name):
    """Export sprint data to CSV file"""
    sprint_data = load_sprint_data(sprint_name)
    
    if not sprint_data:
        return f"No data available for {sprint_name}"
    
    # Define CSV fields
    fields = ['date', 'team_member', 'yesterday', 'today', 'blockers']
    
    # Save to CSV file
    file_path = EXPORTS_DIR / f"export_{sprint_name.replace(' ', '_')}.csv"
    with open(file_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for entry in sprint_data:
            # Filter only the fields we want
            row = {field: entry.get(field, '') for field in fields}
            writer.writerow(row)
    
    return file_path