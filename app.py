import streamlit as st
import pandas as pd
from datetime import date, datetime
from agent import StudyAgent

# --- Page Config ---
st.set_page_config(page_title="Agentic Study Planner", layout="wide")

# --- Custom CSS for "Modern" Look ---
st.markdown("""
<style>
    .stButton>button { width: 100%; border-radius: 8px; font-weight: bold; }
    .task-card { background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin-bottom: 10px; border-left: 5px solid #4CAF50; }
    .task-card.high { border-left-color: #FF5252; }
    .task-card.medium { border-left-color: #FFC107; }
</style>
""", unsafe_allow_html=True)

# --- Session State Management ---
if 'schedule' not in st.session_state:
    st.session_state.schedule = None
if 'analysis' not in st.session_state:
    st.session_state.analysis = None

# --- Initialize Agent ---
try:
    agent = StudyAgent()
    is_agent_ready = True
except ValueError as e:
    is_agent_ready = False
    st.error(f"⚠️ Configuration Error: {e}")
    st.info("Please create a .env file with GEMINI_API_KEY='your_key' or set it in Streamlit Secrets.")

# --- Main Title ---
st.title("📚 Agentic AI Study Planner")
st.markdown("A multi-step reasoning agent that plans, prioritizes, and adapts to your progress.")

if not is_agent_ready:
    st.stop()

# --- Tabs ---
tab1, tab2, tab3 = st.tabs(["📝 Input & Analysis", "📅 Schedule & Tracking", "🔄 Replanner"])

# ================= TAB 1: INPUT =================
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        subjects = st.text_input("Subjects (comma separated)", "Physics, Calculus, History")
        topics = st.text_area("Specific Topics/Chapters", "Thermodynamics, Derivatives, World War II")
        
    with col2:
        exam_date = st.date_input("Exam Date", min_value=date.today())
        daily_hours = st.slider("Daily Study Hours", 1, 12, 4)
        weak_subjects = st.text_input("Weak Subjects (for prioritization)", "Calculus")

    if st.button("🚀 Generate Agentic Plan", type="primary"):
        with st.spinner("Step 1: Analyzing Goals..."):
            inputs = {
                "subjects": subjects, "topics": topics, "exam_date": str(exam_date),
                "daily_hours": daily_hours, "weak_subjects": weak_subjects
            }
            analysis = agent.analyze_goal(inputs)
            if "error" in analysis:
                st.error(f"AI Error: {analysis['error']}")
                st.stop()
            st.session_state.analysis = analysis
            st.session_state.inputs = inputs
        
        # Safe access to analysis keys
        feasibility = analysis.get('feasibility', 'Unknown')
        advice = analysis.get('strategy_advice', 'No advice generated.')
        
        st.success(f"Analysis Complete: {feasibility}")
        st.write(f"**Strategy:** {advice}")
        
        with st.spinner("Step 2: Decomposing & Prioritizing Tasks..."):
            tasks = agent.decompose_topics(inputs)
            prioritized = agent.prioritize_tasks(tasks, weak_subjects)
            
        with st.spinner("Step 3: Generating Schedule..."):
            schedule = agent.generate_schedule(prioritized, inputs, analysis)
            st.session_state.schedule = schedule.get('schedule', [])
            st.rerun()

# ================= TAB 2: SCHEDULE =================
with tab2:
    if st.session_state.schedule:
        st.subheader("Your Adaptive Schedule")
        
        total_tasks_count = 0
        completed_tasks = 0

        # Iterate through days
        for day_idx, day_plan in enumerate(st.session_state.schedule):
            with st.expander(f"Day {day_plan['day']} - {day_plan.get('date', 'Date TBD')} ({day_plan['total_minutes']} mins)", expanded=(day_idx==0)):
                
                # Iterate through tasks in that day
                for task_idx, task in enumerate(day_plan['tasks']):
                    total_tasks_count += 1
                    col_chk, col_det = st.columns([1, 10])
                    
                    # Create a unique key for checkbox state
                    task_key = f"{day_plan['day']}_{task_idx}_{task['id']}"
                    
                    # Default checkbox to False if not in state
                    if task_key not in st.session_state:
                        st.session_state[task_key] = False

                    is_checked = col_chk.checkbox("", key=task_key)
                    if is_checked:
                        completed_tasks += 1

                    # Visual Task Card
                    priority_color = "high" if task.get('difficulty') == 'High' else "medium"
                    col_det.markdown(
                        f"""<div class="task-card {priority_color}">
                        <b>{task['subject']}</b>: {task['task_name']} <br>
                        <small>⏱ {task['estimated_minutes']} mins | Priority: {task.get('difficulty', 'Normal')}</small>
                        </div>""", 
                        unsafe_allow_html=True
                    )
        
        # Progress Bar
        if total_tasks_count > 0:
            progress = completed_tasks / total_tasks_count
            st.progress(progress)
            st.caption(f"Progress: {int(progress*100)}%")

    else:
        st.info("Go to 'Input & Analysis' to generate your plan.")

# ================= TAB 3: REPLANNER =================
with tab3:
    st.header("Adaptive Replanning")
    st.markdown("Life happened? Mark what you missed in the Schedule tab and click below.")
    
    if st.button("⚠️ Reschedule Unfinished Tasks"):
        if not st.session_state.schedule:
            st.error("No schedule to replan.")
        else:
            # 1. Gather unfinished tasks
            pending_tasks = []
            for day_idx, day_plan in enumerate(st.session_state.schedule):
                for task_idx, task in enumerate(day_plan['tasks']):
                    task_key = f"{day_plan['day']}_{task_idx}_{task['id']}"
                    # If checkbox is NOT checked, it is pending
                    if not st.session_state.get(task_key, False):
                        pending_tasks.append(task)
            
            if not pending_tasks:
                st.success("You've completed everything! No replanning needed.")
            else:
                with st.spinner("Agent is re-calculating logistics..."):
                    # Calculate remaining days roughly
                    total_days = st.session_state.analysis.get('days_remaining', 7)
                    
                    new_plan = agent.replan_schedule(
                        pending_tasks, 
                        st.session_state.inputs, 
                        total_days
                    )
                    
                    if 'schedule' in new_plan:
                        st.session_state.schedule = new_plan['schedule']
                        st.success("Schedule Updated! Check the Schedule tab.")
                        st.rerun()
                    else:
                        st.error("Failed to replan.")