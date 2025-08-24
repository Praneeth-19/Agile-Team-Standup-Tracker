import re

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