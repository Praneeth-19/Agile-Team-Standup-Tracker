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