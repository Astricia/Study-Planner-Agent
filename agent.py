import os
import json
import google.generativeai as genai
import streamlit as st
from dotenv import load_dotenv
from datetime import datetime
import prompts

# Load environment variables
load_dotenv()

class StudyAgent:
    def __init__(self):
        self.api_key = None
        
        # 1. Try fetching from Streamlit Cloud Secrets
        try:
            # Accessing st.secrets with a key that doesn't exist returns None if using .get()
            # But we access directly to trigger the lookup logic
            if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
                self.api_key = st.secrets["GEMINI_API_KEY"]
        except (FileNotFoundError, Exception):
            pass

        # 2. If not found, try local environment variable
        if not self.api_key:
            self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise ValueError("API Key not found. Please set GEMINI_API_KEY in .env or secrets.toml")

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def _clean_json(self, text):
        """Helper to remove markdown code blocks if the model adds them."""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()

    def _call_gemini(self, prompt):
        """Helper to call Gemini and ensure JSON output."""
        try:
            response = self.model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            cleaned_text = self._clean_json(response.text)
            return json.loads(cleaned_text)
        except Exception as e:
            # Return a structured error so the UI can handle it
            return {"error": str(e), "days_remaining": 0, "feasibility": "Error"}

    def analyze_goal(self, inputs):
        """Step 1: Feasibility Check."""
        current_date = datetime.now().strftime("%Y-%m-%d")
        prompt = prompts.ANALYSIS_PROMPT.format(
            subjects=inputs['subjects'],
            topics=inputs['topics'],
            exam_date=inputs['exam_date'],
            current_date=current_date,
            daily_hours=inputs['daily_hours'],
            weak_subjects=inputs['weak_subjects']
        )
        result = self._call_gemini(prompt)
        
        # Fallback if key is missing
        if "days_remaining" not in result:
             # Try to calculate manually if AI failed
             try:
                 exam = datetime.strptime(inputs['exam_date'], "%Y-%m-%d")
                 now = datetime.strptime(current_date, "%Y-%m-%d")
                 delta = (exam - now).days
                 result["days_remaining"] = max(0, delta)
             except:
                 result["days_remaining"] = 0
                 
        return result

    def decompose_topics(self, inputs):
        prompt = prompts.DECOMPOSITION_PROMPT.format(
            subjects=inputs['subjects'],
            topics=inputs['topics']
        )
        return self._call_gemini(prompt)

    def prioritize_tasks(self, tasks, weak_subjects):
        prompt = prompts.PRIORITIZATION_PROMPT.format(
            tasks=json.dumps(tasks),
            weak_subjects=weak_subjects
        )
        return self._call_gemini(prompt)

    def generate_schedule(self, prioritized_tasks, inputs, analysis):
        # Safety check: Ensure days_remaining exists
        days = analysis.get('days_remaining', 0)
        
        prompt = prompts.SCHEDULING_PROMPT.format(
            days_remaining=days,
            daily_hours=inputs['daily_hours'],
            prioritized_tasks=json.dumps(prioritized_tasks)
        )
        return self._call_gemini(prompt)

    def replan_schedule(self, pending_tasks, inputs, days_remaining):
        current_date = datetime.now().strftime("%Y-%m-%d")
        prompt = prompts.REPLAN_PROMPT.format(
            current_date=current_date,
            days_remaining=days_remaining,
            daily_hours=inputs['daily_hours'],
            pending_tasks=json.dumps(pending_tasks)
        )
        return self._call_gemini(prompt)