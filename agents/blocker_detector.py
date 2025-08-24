import re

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