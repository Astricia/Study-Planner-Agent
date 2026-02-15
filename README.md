# 🧠 Agentic AI Study Planner

A Streamlit application that uses **Google Gemini** to create a dynamic, adaptive study schedule. Unlike simple prompt generators, this system acts as an **AI Agent** by performing goal analysis, task decomposition, prioritization, and adaptive replanning based on user feedback.

## 🌟 Why is this "Agentic"?

Standard LLM wrappers take a prompt and give a result. This system:
1.  **Analyst Agent:** Validates if the goal is even mathematically possible given the dates.
2.  **Architect Agent:** Breaks generic topics ("Calculus") into atomic actionable tasks ("Practice Chain Rule - 45 mins").
3.  **Strategist Agent:** Re-orders tasks based on user weaknesses (High Priority) vs strengths.
4.  **Logistics Agent:** Slots tasks into calendar days, respecting hour limits.
5.  **Adaptive Feedback Loop:** If you miss tasks, the **Replanner** collects the "state" (unfinished tasks) and intelligently redistributes them without breaking daily limits.

## 🏗 Architecture

- **`app.py`**: The Frontend. Manages user state (which checkboxes are ticked).
- **`agent.py`**: The Logic Core. Contains modular functions that pass JSON states between each other.
- **`prompts.py`**: Strictly typed prompts forcing Gemini to return JSON for machine parsing.

## 🚀 How to Run

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt"# Study-Planner-Agent" 
