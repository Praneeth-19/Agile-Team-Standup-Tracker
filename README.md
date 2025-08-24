# Agile Team Standup Tracker

An AI-powered asynchronous standup system for software development teams built with Streamlit.

## Features

- **Daily Standup Updates**: Team members can submit their daily updates including:
  - Yesterday's accomplishments
  - Today's planned tasks
  - Current blockers or impediments

- **AI-Powered Agents**:
  - **Summary Agent**: Automatically summarizes team updates
  - **Blocker Detector**: Identifies potential blockers from team updates
  - **Sprint Progress Estimator**: Analyzes sprint progress and provides insights

- **Sprint Management**:
  - Create and manage multiple sprints
  - Track team member participation
  - View sprint statistics

- **Data Export**:
  - Daily digest exports (Markdown)
  - Weekly digest exports (Markdown)
  - CSV exports for further analysis

## Installation

1. Clone this repository:
   ```
   git clone https://github.com/yourusername/agile-team-standup-tracker.git
   ```
2. Navigate to the project directory:
   ```
   cd agile-team-standup-tracker
   ```
3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Run the Streamlit app:
   ```
   streamlit run app.py
   ```

## Project Structure

```
agile-team-standup-tracker/
├── app.py
├── agents/
│   ├── __init__.py
│   ├── blocker_detector.py
│   ├── progress_estimator.py
│   ├── summary_agent.py
├── data/
│   ├── __init__.py
│   ├── daily_digest.md
│   ├── weekly_digest.md
│   ├── standup_data.csv
├── utils/
│   ├── __init__.py
│   ├── data_exporter.py
│   ├── data_loader.py
├── requirements.txt
├── README.md


## Usage

### Submitting Updates

1. Navigate to the "Submit Update" page
2. Select your name from the team members list (or add yourself if not present)
3. Fill in your daily standup information:
   - What you accomplished yesterday
   - What you're working on today
   - Any blockers you're facing
4. Submit your update

### Viewing Team Dashboard

The Team Dashboard provides:
- A list of all team member updates
- AI-generated summary of team activities
- Detected blockers across the team
- Sprint progress estimation
- Visualizations of team participation

### Managing Sprints

- Create new sprints
- View statistics for each sprint
- Track team member participation across sprints

### Exporting Data

- Generate daily digests for specific dates
- Create weekly sprint summaries
- Export all data to CSV for further analysis

## AI Agents

### Summary Agent

The Summary Agent aggregates all team updates and provides a concise summary of:
- What the team accomplished
- What the team is currently working on
- Overall team progress

### Blocker Detector

The Blocker Detector:
- Identifies explicit blockers mentioned in updates
- Uses natural language processing to detect implicit blockers
- Highlights potential impediments that might need attention

### Sprint Progress Estimator

The Sprint Progress Estimator:
- Analyzes completed vs. planned tasks
- Estimates overall sprint progress
- Provides insights on sprint trajectory

## License

[MIT License](LICENSE)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
