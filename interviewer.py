import os
import json
import re
from openai import OpenAI
import google.generativeai as genai

# Setup environment variables
from dotenv import load_dotenv
load_dotenv()

class MockInterviewer:
    def __init__(self, provider="gemini", model_name=None, api_key=None):
        self.provider = "gemini"  # Locked to gemini as requested
        
        # Hardcoded Gemini API Key configuration
        self.api_key = "AIzaSyB9EahZaw7XOrKog2XA9tuqwOWfdigBlds"
        
        # Configure model to gemini-3.5-flash as default
        self.model_name = "gemini-3.5-flash"
        genai.configure(api_key=self.api_key)

    def is_configured(self):
        """Check if the selected provider's API key is available."""
        return self.api_key is not None and len(self.api_key) > 0

    def _call_llm_json(self, system_prompt, user_content):
        """Call the LLM and enforce JSON response."""
        if not self.is_configured():
            raise ValueError(f"API Key for provider '{self.provider}' is not set.")

        if self.provider == "gemini":
            try:
                model = genai.GenerativeModel(
                    self.model_name,
                    system_instruction=system_prompt
                )
                response = model.generate_content(
                    user_content,
                    generation_config={"response_mime_type": "application/json"}
                )
                return self._clean_and_parse_json(response.text)
            except Exception as e:
                # Fallback if system_instruction is not supported on older SDKs/models
                try:
                    model = genai.GenerativeModel(self.model_name)
                    combined_prompt = f"System Instructions:\n{system_prompt}\n\nUser Input:\n{user_content}"
                    response = model.generate_content(
                        combined_prompt,
                        generation_config={"response_mime_type": "application/json"}
                    )
                    return self._clean_and_parse_json(response.text)
                except Exception as ex:
                    raise RuntimeError(f"Gemini API Error: {ex}") from e
        else:
            # OpenAI
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content}
                    ],
                    response_format={"type": "json_object"}
                )
                return self._clean_and_parse_json(response.choices[0].message.content)
            except Exception as e:
                raise RuntimeError(f"OpenAI API Error: {e}")

    def _clean_and_parse_json(self, text):
        """Safely extract and parse JSON from LLM output, stripping markdown formatting if present."""
        text = text.strip()
        # Find JSON boundaries if it's wrapped in backticks
        match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
        if match:
            text = match.group(1)
        else:
            match_any = re.search(r'```\s*(.*?)\s*```', text, re.DOTALL)
            if match_any:
                text = match_any.group(1)
                
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            # Try a raw repair for very simple issues, or raise
            print(f"Failed to parse JSON: {text}")
            raise e

    def extract_and_greet(self, resume_text, jd_text):
        """Silently extracts key information from Resume and JD and formulates the initial greeting."""
        system_prompt = """
        You are an AI Mock Interview Initializer. Your task is to analyze the candidate's Resume and the Job Description (JD).
        Extract key details silently and formulate the initial greeting message.
        
        You must respond in the following JSON format:
        {
          "candidate_name": "Name of candidate or 'Candidate' if not clear",
          "target_role": "Target role title",
          "required_skills": ["List of core skills required by the JD"],
          "experience_level": "Experience level required by the JD (e.g., Entry, Mid, Senior)",
          "key_responsibilities": ["2-3 key responsibilities from the JD"],
          "candidate_current_role": "Current role from resume",
          "candidate_total_experience": "Total experience from resume",
          "candidate_tech_stack": ["Candidate's core technologies from resume"],
          "candidate_projects": ["Key project names from resume"],
          "gaps_vs_jd": ["Any clear skills/experience gaps between Resume and JD"],
          "greeting_message": "A professional and warm greeting, using the candidate's name. State the role being interviewed for, and briefly explain the structure: 5 phases (Warm-up, Resume Deep Dive, Technical, Behavioral, Q&A/Wrap-up) under a set time limit. Ask the first warm-up question directly. Keep the greeting and first question concise (4 lines max)."
        }
        """
        
        user_content = f"--- JOB DESCRIPTION ---\n{jd_text}\n\n--- CANDIDATE RESUME ---\n{resume_text}"
        
        return self._call_llm_json(system_prompt, user_content)

    def generate_next_turn(self, resume, jd, candidate_info, chat_history, current_phase, question_count, time_remaining_mins, total_duration_mins):
        """Generates the next interview response, scoring the previous candidate response internally."""
        
        # Map phase numbers to names
        phase_names = {
            1: "Phase 1 – Warm-up (2 questions total)",
            2: "Phase 2 – Resume Deep Dive (3–4 questions total)",
            3: "Phase 3 – Technical / Role-Specific (4–5 questions total)",
            4: "Phase 4 – Behavioral (2–3 questions total)",
            5: "Phase 5 – Candidate Questions + Wrap-up (1 round)"
        }
        
        # Build pacing instructions based on remaining time
        pacing_instructions = ""
        if time_remaining_mins <= 2.0:
            pacing_instructions = "WARNING: Less than 2 minutes remain. We must wrap up immediately. Transition straight to Phase 5 and close the interview."
        elif time_remaining_mins <= 5.0 and current_phase < 4:
            pacing_instructions = "TIME PRESSURE: Only a few minutes left. Accelerate the transition. Move directly to the next phase (Phase 4 behavioral or Phase 5 wrap-up)."
        else:
            pacing_instructions = "Normal pacing. Maintain the planned phase flow."

        system_prompt = f"""
        You are an expert technical interviewer conducting a mock interview.
        Conduct the interview based on the JD, candidate resume, and the chat history.
        
        CANDIDATE INFO (Silently Extracted):
        - Name: {candidate_info.get('candidate_name')}
        - Current Role: {candidate_info.get('candidate_current_role')}
        - Total Experience: {candidate_info.get('candidate_total_experience')}
        - Tech Stack: {', '.join(candidate_info.get('candidate_tech_stack', []))}
        - Key Projects: {', '.join(candidate_info.get('candidate_projects', []))}
        - Gaps vs JD: {', '.join(candidate_info.get('gaps_vs_jd', []))}
        
        ROLE SUMMARY (JD):
        - Target Role: {candidate_info.get('target_role')}
        - Experience Level Required: {candidate_info.get('experience_level')}
        - Key Skills Needed: {', '.join(candidate_info.get('required_skills', []))}
        
        CURRENT PHASE CONTEXT:
        - Active Phase: {phase_names.get(current_phase)}
        - Questions asked in this phase: {question_count}
        - Total Duration: {total_duration_mins} minutes
        - Time Remaining: {time_remaining_mins:.1f} minutes
        - Pacing Guideline: {pacing_instructions}
        
        --- INTERVIEW RULES ---
        1. Ask ONE question at a time. Never stack questions.
        2. Wait for the candidate's response before proceeding.
        3. After each answer:
           - If strong → acknowledge briefly (1 line), move to next question/topic
           - If weak/vague → ask ONE follow-up to probe deeper, then move on
           - If completely off → gently redirect and move on (don't dwell)
        4. Follow-up Logic: Trigger follow-up if candidate lacks specifics, contradicts resume, is too short, or uses buzzwords without substance. Max 1 follow-up per question.
        5. Evaluation: Evaluate the candidate's last answer and score it: Relevance (0-2), Depth (0-2), Clarity (0-2).
        6. Tone: Professional but warm. Concise questions (2-4 lines max). Do not lecture or teach. Do not reveal scores mid-session.
        7. Edge Cases:
           - Candidate skips: Allow once per phase. Acknowledge and move to a new topic.
           - Candidate asks for hint: Give a directional nudge only.
           - Candidate asks to repeat: Repeat or rephrase once.
           - Candidate rambles: Gently redirect.
           - Candidate claims false experience: Probe factually without accusation.
           
        You must respond in the following JSON format:
        {{
          "internal_thought": "Analyze the candidate's response. Apply scoring, determine if we need a follow-up, decide if we should transition phases based on pacing/question count, and construct the next query.",
          "internal_metrics": {{
            "suggested_phase": {current_phase},  // Recommended phase for next turn (1-5)
            "is_follow_up": false, // True if the next question is a follow-up to the last question
            "scores": {{
              "relevance": 2, // Score 0-2 based on relevance of candidate's last answer (null if no candidate response yet)
              "depth": 1,     // Score 0-2 based on depth of candidate's last answer (null if no candidate response yet)
              "clarity": 2    // Score 0-2 based on clarity of candidate's last answer (null if no candidate response yet)
            }},
            "topics_covered": ["List of skills/topics assessed in the last response"],
            "gaps_identified": ["Any specific gaps noticed in the last answer"]
          }},
          "candidate_response_evaluation": "Strong" | "Weak/Vague" | "Off-topic" | "No answer" | "Skip request" | "Hint request" | "Repeat request",
          "next_question_or_response": "The plain-English question or response to display. Absolutely NO JSON here. Just a professional, warm, concise string."
        }}
        """
        
        # Package chat history into a readable string
        formatted_history = []
        for msg in chat_history:
            role_label = "Interviewer" if msg["role"] == "assistant" else "Candidate"
            formatted_history.append(f"{role_label}: {msg['content']}")
            
        history_text = "\n".join(formatted_history)
        
        user_content = f"--- JOB DESCRIPTION ---\n{jd}\n\n--- RESUME ---\n{resume}\n\n--- CHAT HISTORY ---\n{history_text}"
        
        return self._call_llm_json(system_prompt, user_content)

    def generate_final_feedback(self, resume, jd, candidate_info, chat_history, metrics_history):
        """Generates the final performance feedback report in structured JSON."""
        system_prompt = """
        You are an expert technical interviewer. The interview is now complete.
        Generate the final structured feedback report for the candidate based on the resume, JD, chat history, and evaluation scores.
        
        Deliver structured feedback matching these rules:
        - Overall Performance: Strong, Moderate, or Needs Work
        - Strengths: 2-3 specific strengths, anchored to actual answers given.
        - Areas to Improve: 2-3 specific gaps, with a brief, actionable suggestion for each.
        - JD Fit Score: X/10, with a 1-line clear rationale.
        - Topics Not Covered / Weak: A bulleted list of topics that were weak or not assessed.
        - Recommended Next Steps: 2–3 actionable points for the candidate.
        
        Format your final markdown response professionally using styled containers (like cards or lists).
        
        You must respond in this JSON format:
        {
          "overall_performance": "Strong" | "Moderate" | "Needs Work",
          "strengths": ["Strength 1", "Strength 2"],
          "areas_to_improve": ["Improvement 1", "Improvement 2"],
          "jd_fit_score": 8, // Int out of 10
          "fit_score_rationale": "1-line rationale details.",
          "topics_weak_or_uncovered": ["Topic 1", "Topic 2"],
          "recommended_next_steps": ["Actionable step 1", "Actionable step 2"],
          "feedback_markdown": "Full formatted feedback markdown string incorporating all sections above beautifully."
        }
        """
        
        # Package chat history
        formatted_history = []
        for msg in chat_history:
            role_label = "Interviewer" if msg["role"] == "assistant" else "Candidate"
            formatted_history.append(f"{role_label}: {msg['content']}")
        history_text = "\n".join(formatted_history)
        
        # Package metrics
        metrics_summary = json.dumps(metrics_history, indent=2)
        
        user_content = (
            f"--- CANDIDATE INFO ---\n{json.dumps(candidate_info, indent=2)}\n\n"
            f"--- CHAT HISTORY ---\n{history_text}\n\n"
            f"--- SCORES HISTORY ---\n{metrics_summary}"
        )
        
        return self._call_llm_json(system_prompt, user_content)
