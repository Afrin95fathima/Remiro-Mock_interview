import streamlit as st
import time
import os
import uuid
import io
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# Import helper files
from styles import inject_premium_styles, render_phase_tracker
from interviewer import MockInterviewer
import database as db


def extract_text_from_file(uploaded_file) -> str:
    """Extract plain text from a PDF, DOCX, or TXT uploaded file."""
    name = uploaded_file.name.lower()
    raw = uploaded_file.read()

    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except Exception as e:
            st.error(f"Could not parse PDF: {e}")
            return ""

    if name.endswith(".docx"):
        try:
            from docx import Document
            doc = Document(io.BytesIO(raw))
            return "\n".join(p.text for p in doc.paragraphs).strip()
        except Exception as e:
            st.error(f"Could not parse DOCX: {e}")
            return ""

    # Plain text / markdown fallback
    try:
        return raw.decode("utf-8").strip()
    except UnicodeDecodeError:
        return raw.decode("latin-1").strip()

# Page Config
st.set_page_config(
    page_title="AI Mock Interviewer Pro",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load styles
inject_premium_styles()

# Initialize Session States
if "step" not in st.session_state:
    st.session_state.step = "setup"  # setup, interview, feedback, history_view
if "provider" not in st.session_state:
    st.session_state.provider = "gemini"
if "api_key" not in st.session_state:
    st.session_state.api_key = "AIzaSyB9EahZaw7XOrKog2XA9tuqwOWfdigBlds"
if "duration" not in st.session_state:
    st.session_state.duration = 30  # default 30 mins
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "jd_text" not in st.session_state:
    st.session_state.jd_text = ""
if "candidate_info" not in st.session_state:
    st.session_state.candidate_info = {}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "metrics_history" not in st.session_state:
    st.session_state.metrics_history = []
if "current_phase" not in st.session_state:
    st.session_state.current_phase = 1
if "question_count_in_phase" not in st.session_state:
    st.session_state.question_count_in_phase = 0
if "start_time" not in st.session_state:
    st.session_state.start_time = None
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "final_feedback" not in st.session_state:
    st.session_state.final_feedback = {}
if "last_response_eval" not in st.session_state:
    st.session_state.last_response_eval = None
if "view_session_data" not in st.session_state:
    st.session_state.view_session_data = None
if "change_resume" not in st.session_state:
    st.session_state.change_resume = False

# Sidebar Configuration
with st.sidebar:
    st.markdown('<div class="main-header" style="font-size: 1.8rem;">MockIntel AI</div>', unsafe_allow_html=True)
    st.markdown("<p style='color:#94a3b8; font-size:0.9rem;'>Premium Technical Interview Simulator</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Navigation Tabs (Simulated with buttons or selection)
    nav_selection = st.radio("Navigation", ["Take Interview", "Saved Interviews History"])
    
    st.markdown("---")
    st.markdown("<div style='font-size: 0.8rem; color:#64748b;'>MockIntel AI Interviewer v1.0.0<br>© 2026 Google DeepMind Team</div>", unsafe_allow_html=True)

# Main Controller
if nav_selection == "Saved Interviews History":
    st.session_state.step = "history"

# Navigation Logic
if st.session_state.step == "setup":
    # ------------------ SETUP STEP ------------------
    st.markdown('<div class="main-header">Technical Mock Interview</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Prepare yourself with real-time feedback, behavioral analysis, and industry-grade engineering probing.</div>', unsafe_allow_html=True)

    # ---- Resolve active resume (DB-persisted or freshly uploaded) ----
    saved_resume = db.load_candidate_resume()
    has_saved_resume = bool(saved_resume.get("resume_text", "").strip())

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("<h3 style='color:#f8fafc;'>1. Candidate Profile</h3>", unsafe_allow_html=True)

        if has_saved_resume and not st.session_state.change_resume:
            # ---------- Show the persisted resume ----------
            saved_at = saved_resume.get("saved_at", "")
            filename = saved_resume.get("filename", "pasted text")
            preview = saved_resume["resume_text"][:300].replace("\n", " ")

            st.markdown(
                f"""
                <div style="
                    background: rgba(99,102,241,0.08);
                    border: 1px solid rgba(99,102,241,0.35);
                    border-radius: 12px;
                    padding: 1.1rem 1.25rem;
                    margin-bottom: 0.75rem;
                ">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                        <span style="font-weight:700; color:#818cf8; font-size:0.95rem;">Saved Resume</span>
                        <span style="font-size:0.75rem; color:#64748b;">Saved {saved_at}</span>
                    </div>
                    <div style="font-size:0.8rem; color:#64748b; margin-bottom:0.4rem;">Source: <b style="color:#94a3b8;">{filename}</b></div>
                    <div style="font-size:0.85rem; color:#cbd5e1; line-height:1.5; max-height:90px; overflow:hidden;">
                        {preview}…
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button("Change Resume", use_container_width=True):
                db.clear_candidate_resume()
                st.session_state.change_resume = True
                st.session_state.resume_text = ""
                st.rerun()

            resume_input = saved_resume["resume_text"]

        else:
            # ---------- Upload / paste a new resume ----------
            uploaded_file = st.file_uploader(
                "Upload Resume (PDF, DOCX, or TXT)",
                type=["pdf", "docx", "txt"],
                help="Upload your resume file — it will be saved and reused for future interviews.",
            )

            resume_input = ""
            if uploaded_file is not None:
                with st.spinner("Extracting text from resume…"):
                    extracted = extract_text_from_file(uploaded_file)
                if extracted:
                    db.save_candidate_resume(extracted, filename=uploaded_file.name)
                    st.session_state.change_resume = False
                    st.success(f"Resume saved from **{uploaded_file.name}**")
                    resume_input = extracted
                else:
                    st.error("Could not extract text from the file. Try a different format.")
            else:
                resume_input = st.text_area(
                    "Or paste Resume Text",
                    placeholder="Paste candidate resume/experience content here…",
                    height=210,
                )
                if resume_input.strip():
                    db.save_candidate_resume(resume_input.strip(), filename="pasted text")
                    st.session_state.change_resume = False

        duration_select = st.selectbox(
            "Interview Session Duration",
            [15, 30, 45],
            format_func=lambda x: f"{x} Minutes",
            index=1,
        )
        st.session_state.duration = duration_select

    with col2:
        st.markdown("<h3 style='color:#f8fafc;'>2. Job Description (JD)</h3>", unsafe_allow_html=True)
        jd_input = st.text_area(
            "Paste Job Description Text",
            placeholder="Paste target job description and skill requirements here…",
            height=280,
        )

    st.markdown("---")

    start_disabled = not resume_input.strip() or not jd_input.strip()

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        start_btn = st.button("Start Mock Interview", disabled=start_disabled, type="primary", use_container_width=True)
    with col_info:
        if start_disabled:
            st.info("💡 Please paste both a Resume and Job Description to begin.")

    if start_btn:
        with st.spinner("Extracting candidate profile and preparing session..."):
            try:
                # Instantiate interviewer
                interviewer = MockInterviewer(
                    provider=st.session_state.provider,
                    api_key=st.session_state.api_key
                )
                
                # Silent Extraction & Greet
                init_data = interviewer.extract_and_greet(resume_input, jd_input)
                
                # Save details in state
                st.session_state.resume_text = resume_input
                st.session_state.jd_text = jd_input
                st.session_state.candidate_info = init_data
                st.session_state.chat_history = [
                    {"role": "assistant", "content": init_data.get("greeting_message")}
                ]
                st.session_state.metrics_history = []
                st.session_state.current_phase = 1
                st.session_state.question_count_in_phase = 1
                st.session_state.start_time = time.time()
                st.session_state.session_id = str(uuid.uuid4())
                st.session_state.step = "interview"
                st.session_state.last_response_eval = None
                
                st.rerun()
            except Exception as e:
                st.error(f"Failed to initialize interview: {e}")

elif st.session_state.step == "interview":
    # ------------------ INTERVIEW STEP ------------------
    # Calculate timings
    elapsed_secs = time.time() - st.session_state.start_time
    duration_secs = st.session_state.duration * 60
    remaining_secs = max(0, duration_secs - elapsed_secs)
    remaining_mins = remaining_secs / 60.0
    
    # Auto wrap-up if time is completely up (or close to it)
    time_limit_hit = remaining_secs <= 0
    
    # 2 Column layout: Sidebar status & Chat
    col_left, col_right = st.columns([1, 3], gap="medium")
    
    with col_left:
        # Show Countdown Timer using client-side JS
        import streamlit.components.v1 as components
        
        js_timer_code = f"""
        <div id="countdown-timer" style="
            background: linear-gradient(135deg, #1e1b4b 0%, #311042 100%);
            border: 1px solid rgba(168, 85, 247, 0.3);
            border-radius: 12px;
            padding: 1rem;
            text-align: center;
            box-shadow: 0 4px 20px rgba(168, 85, 247, 0.1);
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
            margin-bottom: 1rem;
        ">
            <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; color: #c084fc; font-weight: 700; margin-bottom: 0.25rem;">Time Remaining</div>
            <div id="timer-display" style="font-family: monospace; font-size: 2.25rem; font-weight: 700; color: #f8fafc;">00:00</div>
        </div>
        <script>
            var remaining = {int(remaining_secs)};
            var display = document.getElementById('timer-display');
            
            function updateTimer() {{
                var minutes = Math.floor(remaining / 60);
                var seconds = remaining % 60;
                
                minutes = minutes < 10 ? "0" + minutes : minutes;
                seconds = seconds < 10 ? "0" + seconds : seconds;
                
                display.textContent = minutes + ":" + seconds;
                
                if (remaining <= 120) {{
                    display.style.color = "#f43f5e";
                    display.style.animation = "pulse 1s infinite alternate";
                }}
                
                if (remaining > 0) {{
                    remaining--;
                    setTimeout(updateTimer, 1000);
                }} else {{
                    display.textContent = "Time's Up!";
                    display.style.color = "#f43f5e";
                }}
            }}
            
            // Add CSS animation keyframe
            var style = document.createElement('style');
            style.type = 'text/css';
            style.innerHTML = '@keyframes pulse {{ from {{ opacity: 0.6; }} to {{ opacity: 1; }} }}';
            document.getElementsByTagName('head')[0].appendChild(style);
            
            updateTimer();
        </script>
        """
        components.html(js_timer_code, height=120)
        
        # Profile details
        c_info = st.session_state.candidate_info
        st.markdown(
            f"""
            <div class="glass-card">
                <h4 style='margin-top:0;'>Candidate Profile</h4>
                <p><b>Name:</b> {c_info.get('candidate_name')}</p>
                <p><b>Target Role:</b> {c_info.get('target_role')}</p>
                <p><b>Exp Level:</b> {c_info.get('experience_level')}</p>
                <p><b>Total Exp:</b> {c_info.get('candidate_total_experience')}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Control Buttons
        st.markdown("### Controls")
        if st.button("Restart Interview 🔄", use_container_width=True):
            st.session_state.step = "setup"
            st.session_state.chat_history = []
            st.session_state.metrics_history = []
            st.rerun()
            
        if st.button("Finish & Get Feedback 📊", use_container_width=True):
            with st.spinner("Analyzing chat transcript and scoring final results..."):
                try:
                    interviewer = MockInterviewer(
                        provider=st.session_state.provider,
                        api_key=st.session_state.api_key
                    )
                    feedback_data = interviewer.generate_final_feedback(
                        st.session_state.resume_text,
                        st.session_state.jd_text,
                        st.session_state.candidate_info,
                        st.session_state.chat_history,
                        st.session_state.metrics_history
                    )
                    st.session_state.final_feedback = feedback_data
                    st.session_state.step = "feedback"
                    
                    # Store session locally in database
                    session_record = {
                        "session_id": st.session_state.session_id,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "candidate_name": st.session_state.candidate_info.get("candidate_name"),
                        "role": st.session_state.candidate_info.get("target_role"),
                        "duration": st.session_state.duration,
                        "chat_history": st.session_state.chat_history,
                        "metrics_history": st.session_state.metrics_history,
                        "final_feedback": feedback_data
                    }
                    db.save_session(session_record)
                    
                    st.rerun()
                except Exception as e:
                    st.error(f"Error finalizing interview: {e}")
                    
    with col_right:
        st.markdown(f"### Live Interview: {c_info.get('target_role')}")
        
        # Render visual step-by-step indicator
        render_phase_tracker(st.session_state.current_phase)
        
        # Render Chat history
        chat_container = st.container(height=480)
        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "assistant":
                    st.markdown(
                        f'<div class="interviewer-bubble"><b>Interviewer:</b><br>{message["content"]}</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="candidate-bubble"><b>You:</b><br>{message["content"]}</div>',
                        unsafe_allow_html=True
                    )
                    
        # Candidate Input Area
        if time_limit_hit:
            st.warning("⚠️ Time limit reached! Please click 'Finish & Get Feedback' to compile your final feedback report.")
        else:
            # Setup input
            candidate_response = st.chat_input("Enter your response here...")
            
            if candidate_response:
                # Add to chat history
                st.session_state.chat_history.append({"role": "user", "content": candidate_response})
                
                # Fetch next question
                with st.spinner("Interviewer is evaluating and typing..."):
                    try:
                        interviewer = MockInterviewer(
                            provider=st.session_state.provider,
                            api_key=st.session_state.api_key
                        )
                        
                        next_turn = interviewer.generate_next_turn(
                            st.session_state.resume_text,
                            st.session_state.jd_text,
                            st.session_state.candidate_info,
                            st.session_state.chat_history,
                            st.session_state.current_phase,
                            st.session_state.question_count_in_phase,
                            remaining_mins,
                            st.session_state.duration
                        )
                        
                        # Process metrics and save silently
                        metrics = next_turn.get("internal_metrics", {})
                        if metrics:
                            # Save scores from the response evaluation
                            scores = metrics.get("scores")
                            if scores:
                                st.session_state.metrics_history.append({
                                    "turn_index": len(st.session_state.metrics_history) + 1,
                                    "scores": scores,
                                    "topics": metrics.get("topics_covered", []),
                                    "gaps": metrics.get("gaps_identified", []),
                                    "is_follow_up": metrics.get("is_follow_up", False)
                                })
                            
                            # Update phase and question index
                            st.session_state.current_phase = metrics.get("current_phase", st.session_state.current_phase)
                            
                            # Increment question count
                            if not metrics.get("is_follow_up", False):
                                st.session_state.question_count_in_phase += 1
                            else:
                                # Reset count if we changed phases
                                pass
                                
                        # Save evaluation text
                        st.session_state.last_response_eval = next_turn.get("candidate_response_evaluation")
                        
                        # Add next question to history
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": next_turn.get("next_question_or_response")
                        })
                        
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error fetching interviewer response: {e}")

elif st.session_state.step == "feedback":
    # ------------------ FEEDBACK STEP ------------------
    fb = st.session_state.final_feedback
    c_info = st.session_state.candidate_info
    
    st.markdown('<div class="main-header">Interview Performance Report</div>', unsafe_allow_html=True)
    st.markdown(f"<p style='color:#94a3b8; font-size:1.1rem;'>Candidate: <b>{c_info.get('candidate_name')}</b> | Role: <b>{c_info.get('target_role')}</b></p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # 3-Column Top Stats
    col1, col2, col3 = st.columns([1, 1, 1], gap="medium")
    
    with col1:
        perf = fb.get("overall_performance", "Moderate")
        badge_style = "badge-success" if perf == "Strong" else ("badge-warning" if perf == "Moderate" else "badge-danger")
        st.markdown(
            f"""
            <div class="glass-card" style="text-align: center; height: 180px; display: flex; flex-direction: column; justify-content: center;">
                <h4 style="margin: 0; color: #94a3b8; font-size: 0.9rem; text-transform: uppercase;">Overall Performance</h4>
                <div style="font-size: 2.2rem; font-weight: 800; margin-top: 0.5rem; background: linear-gradient(135deg, #34d399 0%, #059669 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{perf}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col2:
        fit_score = fb.get("jd_fit_score", 0)
        st.markdown(
            f"""
            <div class="glass-card" style="text-align: center; height: 180px; display: flex; flex-direction: column; justify-content: center;">
                <h4 style="margin: 0; color: #94a3b8; font-size: 0.9rem; text-transform: uppercase;">JD Fit Score</h4>
                <div style="font-size: 3rem; font-weight: 800; color: #818cf8; margin-top: 0.2rem;">{fit_score}<span style="font-size: 1.2rem; color: #64748b;">/10</span></div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col3:
        # Average metrics
        relevance_avg, depth_avg, clarity_avg = 0.0, 0.0, 0.0
        metrics_list = st.session_state.metrics_history
        if metrics_list:
            total_turns = len(metrics_list)
            relevance_avg = sum([m["scores"].get("relevance", 0) for m in metrics_list]) / total_turns
            depth_avg = sum([m["scores"].get("depth", 0) for m in metrics_list]) / total_turns
            clarity_avg = sum([m["scores"].get("clarity", 0) for m in metrics_list]) / total_turns
            
        st.markdown(
            f"""
            <div class="glass-card" style="height: 180px; display: flex; flex-direction: column; justify-content: center;">
                <h4 style="margin: 0 0 0.5rem 0; color: #94a3b8; font-size: 0.9rem; text-transform: uppercase; text-align: center;">Skills Dimension (Avg 0-2)</h4>
                <div style="display: flex; justify-content: space-around; text-align: center;">
                    <div><b>Rel</b><br><span style="color: #60a5fa; font-size: 1.5rem; font-weight: 700;">{relevance_avg:.1f}</span></div>
                    <div><b>Dep</b><br><span style="color: #c084fc; font-size: 1.5rem; font-weight: 700;">{depth_avg:.1f}</span></div>
                    <div><b>Cla</b><br><span style="color: #34d399; font-size: 1.5rem; font-weight: 700;">{clarity_avg:.1f}</span></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    # Main feedback columns
    col_details, col_visual = st.columns([3, 2], gap="large")
    
    with col_details:
        st.markdown("<h3 style='color:#f8fafc;'>1. Structured Analysis</h3>", unsafe_allow_html=True)
        
        # Display the custom markdown feedback generated by the LLM
        st.markdown(fb.get("feedback_markdown", "No markdown feedback generated."))
        
        # Add Rationale Card
        st.markdown(
            f"""
            <div class="glass-card">
                <h4 style="margin-top: 0; color:#818cf8;">JD Fit Score Rationale</h4>
                <p>{fb.get('fit_score_rationale', '')}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        if st.button("Take Another Interview 🔄", type="primary"):
            st.session_state.step = "setup"
            st.session_state.chat_history = []
            st.session_state.metrics_history = []
            st.rerun()
            
    with col_visual:
        st.markdown("<h3 style='color:#f8fafc;'>2. Evaluation Trends</h3>", unsafe_allow_html=True)
        
        # Plot evaluation trend
        if metrics_list:
            df = pd.DataFrame([
                {
                    "Question": f"Q{m['turn_index']}",
                    "Relevance": m["scores"].get("relevance", 0),
                    "Depth": m["scores"].get("depth", 0),
                    "Clarity": m["scores"].get("clarity", 0)
                } for m in metrics_list
            ])
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["Question"], y=df["Relevance"], mode='lines+markers', name='Relevance', line=dict(color='#60a5fa', width=3)))
            fig.add_trace(go.Scatter(x=df["Question"], y=df["Depth"], mode='lines+markers', name='Depth', line=dict(color='#c084fc', width=3)))
            fig.add_trace(go.Scatter(x=df["Question"], y=df["Clarity"], mode='lines+markers', name='Clarity', line=dict(color='#34d399', width=3)))
            
            fig.update_layout(
                title="Score Progression by Question",
                xaxis_title="Questions",
                yaxis_title="Scores (0-2)",
                yaxis=dict(tickvals=[0, 1, 2], range=[-0.2, 2.2]),
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=20, r=20, t=40, b=20),
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No score trend charts available (no responses scored).")
            
        # Core Gaps card
        st.markdown(
            f"""
            <div class="glass-card">
                <h4 style="margin-top: 0; color:#f87171;">Key Improvement Areas</h4>
                <ul>
                    {"".join([f"<li>{item}</li>" for item in fb.get("areas_to_improve", [])])}
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Next Steps card
        st.markdown(
            f"""
            <div class="glass-card">
                <h4 style="margin-top: 0; color:#34d399;">Recommended Next Steps</h4>
                <ol>
                    {"".join([f"<li>{item}</li>" for item in fb.get("recommended_next_steps", [])])}
                </ol>
            </div>
            """,
            unsafe_allow_html=True
        )

elif st.session_state.step == "history":
    # ------------------ HISTORY STEP ------------------
    st.markdown('<div class="main-header">Saved Interview Sessions</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Review transcripts, evaluations, and performance analytics from previous sessions.</div>', unsafe_allow_html=True)
    
    sessions = db.load_all_sessions()
    
    if not sessions:
        st.info("No saved interviews found. Start your first session under 'Take Interview'!")
        if st.button("Start Mock Interview 🚀"):
            st.session_state.step = "setup"
            st.rerun()
    else:
        # List of sessions
        col_list, col_view = st.columns([2, 3], gap="large")
        
        with col_list:
            st.subheader("Completed Sessions")
            for s in reversed(sessions):  # newest first
                session_id = s.get("session_id")
                c_name = s.get("candidate_name")
                c_role = s.get("role")
                timestamp = s.get("timestamp")
                fb_data = s.get("final_feedback", {})
                score = fb_data.get("jd_fit_score", "N/A")
                perf = fb_data.get("overall_performance", "N/A")
                
                with st.container():
                    st.markdown(
                        f"""
                        <div class="glass-card" style="margin-bottom: 0.75rem; cursor: pointer;">
                            <div style="display:flex; justify-content:space-between; align-items:center;">
                                <div>
                                    <h5 style="margin:0 0 0.25rem 0; color:#f8fafc;">{c_name}</h5>
                                    <small style="color:#64748b;">{c_role} • {timestamp}</small>
                                </div>
                                <div style="text-align:right;">
                                    <span class="badge badge-primary">{perf}</span><br>
                                    <span style="font-weight:700; color:#818cf8; font-size:1.25rem;">{score}/10</span>
                                </div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    # Buttons to control view/deletion
                    col_b1, col_b2, _ = st.columns([1, 1, 2])
                    with col_b1:
                        if st.button("View Details 👁️", key=f"view_{session_id}"):
                            st.session_state.view_session_data = s
                            st.rerun()
                    with col_b2:
                        if st.button("Delete 🗑️", key=f"del_{session_id}"):
                            db.delete_session(session_id)
                            if st.session_state.view_session_data and st.session_state.view_session_data.get("session_id") == session_id:
                                st.session_state.view_session_data = None
                            st.rerun()
                            
        with col_view:
            st.subheader("Feedback & Transcript Details")
            v_data = st.session_state.view_session_data
            
            if not v_data:
                st.info("Select 'View Details' on any session to review its details here.")
            else:
                fb_val = v_data.get("final_feedback", {})
                
                # Tabbed view: Summary, Transcript, Performance
                tab_summary, tab_transcript = st.tabs(["Performance Summary", "Full Chat Transcript"])
                
                with tab_summary:
                    st.markdown(f"### Overall Performance: **{fb_val.get('overall_performance', 'Moderate')}**")
                    st.markdown(f"JD Fit Score: **{fb_val.get('jd_fit_score', 0)}/10**")
                    st.markdown("---")
                    st.markdown(fb_val.get("feedback_markdown", "No details available."))
                    
                with tab_transcript:
                    st.markdown("### Chat Transcript")
                    transcript_container = st.container(height=400)
                    with transcript_container:
                        for msg in v_data.get("chat_history", []):
                            if msg["role"] == "assistant":
                                st.markdown(
                                    f'<div class="interviewer-bubble"><b>Interviewer:</b><br>{msg["content"]}</div>',
                                    unsafe_allow_html=True
                                )
                            else:
                                st.markdown(
                                    f'<div class="candidate-bubble"><b>You:</b><br>{msg["content"]}</div>',
                                    unsafe_allow_html=True
                                )
