import streamlit as st

def inject_premium_styles():
    """Inject custom CSS to customize the Streamlit interface and force a dark slate theme."""
    st.markdown(
        """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
        
        <style>
            /* Force Global Dark Theme Colors */
            .stApp {
                background-color: #0b0f19 !important;
                color: #f8fafc !important;
                font-family: 'Plus Jakarta Sans', sans-serif;
            }
            
            /* Sidebar Styling */
            [data-testid="stSidebar"] {
                background-color: #0f172a !important;
                border-right: 1px solid #1e293b !important;
            }
            
            /* Sidebar Widget Labels and Markdown Text */
            [data-testid="stSidebar"] label[data-testid="stWidgetLabel"] p,
            [data-testid="stSidebar"] div[data-testid="stWidgetLabel"] p,
            [data-testid="stSidebar"] div[data-testid="stRadio"] label p,
            [data-testid="stSidebar"] .stMarkdown p,
            [data-testid="stSidebar"] p {
                color: #cbd5e1 !important;
                font-size: 0.95rem !important;
            }
            
            [data-testid="stSidebar"] h1, 
            [data-testid="stSidebar"] h2, 
            [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] h4 {
                color: #f8fafc !important;
                font-weight: 700;
            }
            
            /* Main Content Widget Labels and Headings */
            label[data-testid="stWidgetLabel"] p,
            div[data-testid="stWidgetLabel"] p {
                color: #94a3b8 !important;
                font-weight: 600 !important;
                font-size: 0.95rem !important;
            }
            
            h1, h2, h3, h4, h5, h6 {
                color: #f8fafc !important;
                font-weight: 700;
            }
            
            /* File Uploader - dropzone area */
            [data-testid="stFileUploader"] {
                color: #f8fafc !important;
            }
            [data-testid="stFileUploaderDropzone"] {
                background-color: #151d30 !important;
                border: 2px dashed #334155 !important;
                border-radius: 10px !important;
            }
            /* "Drag and drop file here" and limit text */
            [data-testid="stFileUploaderDropzone"] span,
            [data-testid="stFileUploaderDropzone"] p,
            [data-testid="stFileUploaderDropzone"] small,
            [data-testid="stFileUploaderDropzone"] div {
                color: #cbd5e1 !important;
            }
            /* "Browse files" button inside uploader */
            [data-testid="stFileUploaderDropzoneInstructions"] {
                color: #cbd5e1 !important;
            }
            [data-testid="stFileUploadDropzone"] button,
            [data-testid="stFileUploaderDropzone"] button {
                background-color: #1e293b !important;
                color: #f8fafc !important;
                border: 1px solid #334155 !important;
                border-radius: 6px !important;
            }
            [data-testid="stFileUploadDropzone"] button:hover,
            [data-testid="stFileUploaderDropzone"] button:hover {
                background-color: #334155 !important;
                border-color: #6366f1 !important;
            }
            /* File uploader label */
            [data-testid="stFileUploader"] label p,
            [data-testid="stFileUploader"] > label {
                color: #94a3b8 !important;
                font-weight: 600 !important;
            }

            /* Inputs and Textareas - Force Dark Mode Backgrounds */
            div[data-testid="stTextArea"] textarea,
            div[data-testid="stTextInput"] input {
                background-color: #151d30 !important;
                color: #f8fafc !important;
                border: 1px solid #22304d !important;
                border-radius: 8px !important;
            }

            /* Placeholder text - make it visible but muted */
            div[data-testid="stTextArea"] textarea::placeholder,
            div[data-testid="stTextInput"] input::placeholder {
                color: #64748b !important;
                opacity: 1 !important;
            }

            /* Fix Text Input hover/focus states */
            div[data-testid="stTextArea"] textarea:focus,
            div[data-testid="stTextInput"] input:focus {
                border-color: #6366f1 !important;
                box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
                color: #f8fafc !important;
            }

            /* Selectbox - force dark background and light text throughout */
            div[data-testid="stSelectbox"] > div,
            div[data-testid="stSelectbox"] > div > div,
            [data-baseweb="select"],
            [data-baseweb="select"] > div,
            [data-baseweb="select"] > div > div {
                background-color: #151d30 !important;
                color: #f8fafc !important;
                border-color: #22304d !important;
            }

            /* Selectbox displayed value text */
            [data-baseweb="select"] [data-baseweb="value"],
            [data-baseweb="select"] [data-baseweb="value"] *,
            [data-baseweb="select"] span,
            [data-baseweb="select"] div[class*="ValueContainer"] *,
            [data-baseweb="select"] div[class*="singleValue"],
            [data-baseweb="select"] div[class*="placeholder"] {
                color: #f8fafc !important;
                background-color: transparent !important;
            }

            /* Selectbox placeholder text */
            [data-baseweb="select"] [data-baseweb="placeholder"] {
                color: #64748b !important;
            }

            /* Selectbox arrow/icon */
            [data-baseweb="select"] svg {
                fill: #94a3b8 !important;
            }

            /* Dropdown Popover Lists */
            ul[role="listbox"],
            [data-baseweb="popover"] {
                background-color: #151d30 !important;
                border: 1px solid #22304d !important;
            }
            ul[role="listbox"] li {
                color: #f8fafc !important;
                background-color: #151d30 !important;
            }
            ul[role="listbox"] li:hover,
            ul[role="listbox"] li[aria-selected="true"] {
                background-color: #22304d !important;
            }

            /* General main content text */
            .stApp p, .stApp span, .stApp div {
                color: inherit;
            }

            /* Markdown text in main area */
            .stMarkdown p, .stMarkdown li, .stMarkdown span {
                color: #e2e8f0 !important;
            }

            /* Info/warning/error boxes */
            div[data-testid="stInfoMessage"] p,
            div[data-testid="stAlert"] p {
                color: #f8fafc !important;
            }
            
            /* High-fidelity Title and Subtitle */
            .main-header {
                font-size: 2.5rem;
                font-weight: 800;
                background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 0.5rem;
                letter-spacing: -0.05em;
            }
            .sub-header {
                font-size: 1.1rem;
                color: #64748b;
                margin-bottom: 2rem;
                font-weight: 400;
            }
            
            /* Glassmorphism Cards */
            .glass-card {
                background: rgba(255, 255, 255, 0.03) !important;
                border: 1px solid rgba(255, 255, 255, 0.08) !important;
                backdrop-filter: blur(12px) !important;
                border-radius: 16px !important;
                padding: 1.5rem !important;
                margin-bottom: 1.25rem !important;
                box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1) !important;
                color: #f8fafc !important;
            }
            
            /* Metrics and Badges */
            .metric-value {
                font-size: 2rem;
                font-weight: 800;
                color: #818cf8;
            }
            
            /* Custom Progress Bar for Phases */
            .phase-tracker {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 2rem;
                padding: 1rem;
                background: rgba(99, 102, 241, 0.04);
                border-radius: 12px;
                border: 1px solid rgba(99, 102, 241, 0.15);
            }
            
            .phase-step {
                flex: 1;
                text-align: center;
                position: relative;
                font-size: 0.85rem;
                font-weight: 600;
                color: #64748b;
                padding: 0.5rem;
            }
            .phase-step.active {
                color: #818cf8;
                font-weight: 800;
            }
            .phase-step.completed {
                color: #10b981;
            }
            
            .phase-step:not(:last-child)::after {
                content: '';
                position: absolute;
                top: 50%;
                right: -25px;
                width: 50px;
                height: 2px;
                background: #334155;
                z-index: 1;
            }
            .phase-step.completed:not(:last-child)::after {
                background: #10b981;
            }
            
            /* Timer Card Styles */
            .timer-container {
                background: linear-gradient(135deg, #1e1b4b 0%, #311042 100%);
                border: 1px solid rgba(168, 85, 247, 0.3);
                border-radius: 12px;
                padding: 1rem;
                text-align: center;
                box-shadow: 0 4px 20px rgba(168, 85, 247, 0.1);
                margin-bottom: 1.5rem;
            }
            
            .timer-label {
                font-size: 0.75rem;
                text-transform: uppercase;
                letter-spacing: 0.1em;
                color: #c084fc;
                font-weight: 700;
                margin-bottom: 0.25rem;
            }
            
            .timer-value {
                font-family: monospace;
                font-size: 2.25rem;
                font-weight: 700;
                color: #f8fafc;
            }
            .timer-warning {
                color: #f43f5e !important;
                animation: pulse 1s infinite alternate;
            }
            
            @keyframes pulse {
                from { opacity: 0.7; }
                to { opacity: 1; }
            }
            
            /* Chat Bubbles custom design overrides */
            .stChatMessage {
                background-color: transparent !important;
                padding: 1rem 0 !important;
            }
            
            .interviewer-bubble {
                background: rgba(99, 102, 241, 0.06);
                border-left: 4px solid #6366f1;
                border-radius: 0 16px 16px 16px;
                padding: 1.25rem;
                margin: 0.5rem 0;
                color: #f8fafc !important;
            }
            
            .candidate-bubble {
                background: rgba(30, 41, 59, 0.6);
                border-right: 4px solid #94a3b8;
                border-radius: 16px 0 16px 16px;
                padding: 1.25rem;
                margin: 0.5rem 0;
                color: #f8fafc !important;
            }
            
            /* Button Overrides */
            div.stButton > button {
                border-radius: 10px;
                font-weight: 600;
                transition: all 0.2s ease-in-out;
                background-color: #6366f1 !important;
                color: #ffffff !important;
                border: none !important;
            }
            
            div.stButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
                background-color: #4f46e5 !important;
            }
            
            /* Accent Badges */
            .badge {
                display: inline-block;
                padding: 0.25rem 0.6rem;
                font-size: 0.75rem;
                font-weight: 700;
                border-radius: 9999px;
                margin-right: 0.5rem;
            }
            .badge-primary { background-color: rgba(99, 102, 241, 0.2); color: #818cf8; border: 1px solid rgba(99, 102, 241, 0.3); }
            .badge-success { background-color: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }
            .badge-warning { background-color: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
            .badge-danger { background-color: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }
        </style>
        """,
        unsafe_allow_html=True
    )

def render_phase_tracker(current_phase):
    """Render the step-by-step visual phase progress tracker."""
    phases = ["Warm-up", "Resume Deep Dive", "Technical", "Behavioral", "Wrap-up"]
    steps_html = []
    
    for i, phase_name in enumerate(phases):
        step_num = i + 1
        active_class = ""
        if step_num == current_phase:
            active_class = "active"
        elif step_num < current_phase:
            active_class = "completed"
            
        steps_html.append(
            f'<div class="phase-step {active_class}">'
            f'<span>Phase {step_num}</span><br>'
            f'<small>{phase_name}</small>'
            f'</div>'
        )
        
    st.markdown(
        f'<div class="phase-tracker">{"".join(steps_html)}</div>',
        unsafe_allow_html=True
    )

def render_timer_ui(time_left_seconds):
    """Render the countdown timer UI."""
    minutes = int(time_left_seconds // 60)
    seconds = int(time_left_seconds % 60)
    time_str = f"{minutes:02d}:{seconds:02d}"
    
    warning_class = "timer-warning" if time_left_seconds <= 120 else ""
    
    st.markdown(
        f"""
        <div class="timer-container">
            <div class="timer-label">Time Remaining</div>
            <div class="timer-value {warning_class}">{time_str}</div>
        </div>
        """,
        unsafe_allow_html=True
    )
