import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate, load_prompt
import random
import os

# Load environment variables and setup model
load_dotenv()
gemini_chat_model = ChatGoogleGenerativeAI(model='gemini-2.5-flash', temperature=0, max_retries=0)

def get_gemini_response(input_text):
    if not api_key:
        st.error("Google API Key is missing. Please set it in your environment variables.")
        return None
    
    try:
        return gemini_chat_model.invoke(input_text)
    except Exception as e:
        error_msg = str(e)
        if "RESOURCE_EXHAUSTED" in error_msg or "429" in error_msg:
             st.error("We hit the speed limit (API Quota).")
        else:
            st.error(f"Oops! Something went wrong: {str(e)}")
        return None

# App configuration and styling
st.set_page_config(page_title="Shobdopath AI", page_icon="🦊", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;700;900&display=swap');
    
    /* General Settings */
    .stApp {
        background-color: #FFFFFF;
        font-family: 'Nunito', sans-serif;
    }
    
    /* Remove padding/margin from main block to fix "white border" */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }
    
    /* Hero Section */
    .hero-container {
        background-color: #58CC02;
        padding: 2rem;
        border-radius: 0px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 6px 0 #46A302; /* 3D Effect */
        border: 2px solid #58CC02;
    }
    .hero-title {
        font-family: 'Nunito', sans-serif;
        font-size: 3.5rem;
        font-weight: 900;
        margin-bottom: 0.5rem;
        color: #FFFFFF !important;
        text-shadow: 2px 2px 0px rgba(0,0,0,0.1);
    }
    .hero-subtitle {
        font-size: 1.3rem;
        font-weight: 700;
        opacity: 0.95;
    }
    
    /* Speech Bubble / Result Card */
    .speech-bubble {
        background-color: #FFFFFF;
        padding: 25px;
        border-radius: 20px;
        border: 2px solid #E5E5E5;
        margin-top: 20px;
        box-shadow: 0 4px 0 #E5E5E5;
        position: relative;
    }
    .speech-bubble::before {
        /* Little triangle for speech bubble effect */
        content: ""; 
        position: absolute;
        top: -20px;
        left: 30px;
        border-width: 10px;
        border-style: solid;
        border-color: transparent transparent #E5E5E5 transparent;
    }
    .speech-bubble::after {
        content: "";
        position: absolute;
        top: -16px;
        left: 30px;
        border-width: 10px;
        border-style: solid;
        border-color: transparent transparent #FFFFFF transparent;
    }
    
    .result-header {
        color: #1CB0F6; /* Info Blue */
        font-family: 'Nunito', sans-serif;
        font-size: 1.5rem;
        font-weight: 800;
        margin-bottom: 15px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .result-content {
        color: #4B4B4B;
        line-height: 1.6;
        font-size: 1.1rem;
        font-weight: 600;
    }
    
    /* Chunky Buttons */
    .stButton {
        display: flex;
        justify-content: center;
    }
    .stButton > button {
        background-color: #58CC02;
        color: white;
        border-radius: 16px;
        border: none;
        padding: 0.5rem 1rem;
        font-family: 'Nunito', sans-serif;
        font-weight: 800;
        font-size: 1.1rem;
        /* text-transform: uppercase; Removed per request (interpreted "gaps" as "caps") */
        box-shadow: 0 5px 0 #46A302; /* The 3D Shadow */
        transition: all 0.1s;
        margin-top: 10px;
    }
    .stButton > button:hover {
        background-color: #61E002;
        transform: translateY(-2px);
        box-shadow: 0 7px 0 #46A302;
        color: white !important; /* Force white text */
    }
    .stButton > button:active {
        box-shadow: none;
        transform: none;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 15px;
        margin-bottom: 20px;
        margin-left: auto;
        margin-right: auto;
    }
    
    /* Responsive Widths */
    @media (min-width: 768px) {
        .stTabs [data-baseweb="tab-list"] {
            width: 75%;
        }
    }
    @media (max-width: 768px) {
        .stTabs [data-baseweb="tab-list"] {
            width: 100%;
        }
        .stTabs [data-baseweb="tab"] p, .stTabs [data-baseweb="tab"] div {
            font-size: 1rem !important; /* Smaller text on mobile */
        }
        /* Mobile Buttons */
        .stButton > button {
            padding: 0.4rem 0.8rem;
            font-size: 0.9rem;
        }
    }
    .stTabs [data-baseweb="tab"] {
        min-height: 50px;
        background-color: transparent;
        border-radius: 15px;
        color: #000000;
        font-weight: 800;
        border: 2px solid transparent;
        font-family: 'Nunito', sans-serif;
        font-size: 1.5rem !important; /* Made visible larger */
        flex-grow: 1; /* Expand to fill space */
        justify-content: center; /* Center text */
    }
    
    /* Ensure text inside tab follows the size */
    .stTabs [data-baseweb="tab"] p, .stTabs [data-baseweb="tab"] div {
        font-size: 1.5rem !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: transparent !important;
        color: #4B4B4B;
        border-bottom: none;
        box-shadow: none !important;
    }
    
    /* Remove red underline */
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: transparent !important;
    }
    .stTabs [data-baseweb="tab-border"] {
        background-color: transparent !important;
    }
    
    /* Get Started Button in Hero */
    .hero-button {
        background-color: white;
        color: #58CC02 !important; /* Green text */
        border: none;
        padding: 0.8rem 2rem;
        font-size: 1.2rem;
        font-weight: 800;
        border-radius: 30px;
        cursor: pointer;
        text-decoration: none !important;
        display: inline-block;
        margin-top: 20px;
        box-shadow: 0 4px 0 #cfcfcf; 
        transition: transform 0.1s;
    }
    .hero-button:hover {
        transform: translateY(-2px);
        color: #58CC02 !important;
    }
    .hero-button:active {
        transform: translateY(2px);
        box-shadow: none;
        color: #58CC02 !important;
    }
    
    /* Landing Page Specifics */
    .landing-hero {
        min-height: 100vh; /* Full screen */
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        padding-top: 5vh;
        padding-bottom: 5vh;
    }
    
    .feature-list {
        display: flex;
        flex-direction: column;
        gap: 20px;
        margin-top: 50px;
        width: 100%;
        max-width: 800px;
    }
    .feature-item {
        background-color: white;
        color: #58CC02;
        padding: 15px 30px;
        border-radius: 25px;
        font-weight: 800;
        font-size: 1.2rem;
        box-shadow: 0 5px 0 #46A302; /* Negative shadow for depth on white? actually let's use darker green shadow */
        box-shadow: 0 5px 0 rgba(0,0,0,0.1);
        width: fit-content;
        max-width: 80%;
    }
    .feature-item:nth-child(odd) {
        align-self: flex-start;
        border-bottom-left-radius: 5px; /* Quirky shape */
    }
    .feature-item:nth-child(even) {
        align-self: flex-end;
        border-bottom-right-radius: 5px; /* Quirky shape */
    }



    /* Navigation Buttons (Primary) -> Green Cards */
    div.stButton > button[data-testid="baseButton-primary"],
    div.stButton > button.st-emotion-cache-1cl4umz,
    div.stButton > button.e8vg11g1 {
        background-color: #58CC02 !important;
        color: white !important;
        border: 2px solid #58CC02 !important;
        box-shadow: 0 5px 0 #46A302 !important;
        height: 220px !important; 
        min-height: 220px !important;
        width: 100% !important;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        font-size: 1.8rem !important;
        border-radius: 20px !important;
        white-space: pre-wrap; 
        line-height: 1.5;
    }
    div.stButton > button[data-testid="baseButton-primary"]:hover,
    div.stButton > button.st-emotion-cache-1cl4umz:hover,
    div.stButton > button.e8vg11g1:hover {
        background-color: #61E002 !important;
        border-color: #61E002 !important;
        color: white !important;
        box-shadow: 0 7px 0 #46A302 !important;
        transform: translateY(-2px);
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar Configuration
# Sidebar Configuration
# st.sidebar.markdown("## ⚙️ Config") 
# user_api_key = st.sidebar.text_input("Google API Key", type="password", help="Enter your Gemini API Key here")
api_key = os.getenv("GOOGLE_API_KEY")

# Initialize Session State
if 'app_started' not in st.session_state:
    st.session_state.app_started = False

def start_app():
    st.session_state.app_started = True

# Landing Page Logic
if not st.session_state.app_started:
    # Landing Page Styles
    st.markdown("""
        <style>
        .stApp {
            background-color: #FFFFFF !important; /* White Background for Features */
        }
        
        /* Landing Hero - The Green Top Section */
        .landing-hero {
            background-color: #58CC02;
            margin-left: -4rem; /* Break out of container */
            margin-right: -4rem;
            padding: 4rem 2rem 6rem 2rem; /* Extra bottom padding for flow */
            width: calc(100% + 8rem) !important;
            margin-bottom: 2rem;
            box-shadow: 0 10px 0 rgba(0,0,0,0.1);
        }
        
        /* Button Styling - Make it Green on White (since it will likely fall below) 
           OR White on Green if we pull it up. 
           Let's style it as a "Primary" pill.
        */
        div.stButton > button {
            background-color: #58CC02 !important;
            color: white !important;
            border: 2px solid #58CC02 !important;
            box-shadow: 0 5px 0 #46A302 !important;
            padding: 0.75rem 2.5rem;
            font-size: 1.3rem;
            border-radius: 30px;
        }
        div.stButton > button:hover {
            background-color: #61E002 !important;
            transform: translateY(-2px);
            box-shadow: 0 7px 0 #46A302 !important;
            border-color: #61E002 !important;
        }
        div.stButton > button:active {
             transform: translateY(2px);
             box-shadow: none !important;
             outline: none !important;
             border: 2px solid #58CC02 !important;
        }
        div.stButton > button:focus:not(:active) {
            border-color: #58CC02 !important;
            color: white !important;
            box-shadow: 0 5px 0 #46A302 !important;
            outline: none !important;
        }
        div.stButton > button:focus {
             border-color: #58CC02 !important;
             outline: none !important;
             box-shadow: 0 5px 0 #46A302 !important; /* Keep shadow on simple focus */
        }
        
        /* Clean Feature Layout */
        .feature-list {
            display: flex;
            flex-direction: column;
            gap: 40px;
            margin: 40px auto;
            max-width: 900px;
        }
        .feature-item {
            font-family: 'Nunito', sans-serif;
            color: #4B4B4B; /* Dark Grey text */
            padding: 30px;
            max-width: 60%;
            display: flex;
            flex-direction: column; /* Stack Title and Desc */
        }
        .feature-title {
            font-size: 1.5rem;
            font-weight: 800;
            margin-bottom: 10px;
            color: #58CC02;
        }
        .feature-desc {
            font-size: 1.1rem;
            font-weight: 600;
            line-height: 1.5;
            color: #666;
        }
        
        /* Alternating Zigzag */
        .feature-item:nth-child(odd) {
            align-self: flex-start;
            text-align: left;
            border-left: 5px solid #58CC02;
            background: linear-gradient(90deg, #f0fff0 0%, #ffffff 100%);
            border-radius: 0 20px 20px 0;
        }
        .feature-item:nth-child(even) {
            align-self: flex-end;
            text-align: right;
            border-right: 5px solid #58CC02; /* Green accent matching others */
            background: linear-gradient(-90deg, #f0fff0 0%, #ffffff 100%);
            border-radius: 20px 0 0 20px;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Hero Section HTML
    st.markdown("""
        <div class="landing-hero">
            <div class="hero-title">🦊 Shobdopath AI</div>
            <div class="hero-subtitle">Your Personal English Learning Companion</div>
        </div>
    """, unsafe_allow_html=True)
    
    # Get Started Button - Centered
    _, col_btn, _ = st.columns([1, 1, 1])
    with col_btn:
        # Just standard button flow, it will appear below the green hero block
        st.button("GET STARTED", on_click=start_app, use_container_width=True)
    
    # Feature List HTML
    st.markdown("""
        <div class="feature-list">
            <div class="feature-item">
                <div class="feature-title">1. Your own Word Explorer </div>
                <div class="feature-desc">
                    Explore English words from every angle. From Bengali translations and pronunciation to synonyms, etymology, and usage examples—discover everything about a word to truly understand and remember it.
                </div>
            </div>
            <div class="feature-item">
                <div class="feature-title">2. Language Games to make it interesting for you </div>
                <div class="feature-desc">
                    Three exciting games to boost your English skills. Challenge yourself with word associations, strengthen vocabulary systematically, and solve anagrams to improve spelling. Learning has never been this entertaining!
                </div>
            </div>
            <div class="feature-item">
                <div class="feature-title">3. Reading Assistant to summarize your long text </div>
                <div class="feature-desc">
                    No more struggling with lengthy English texts. Our AI-powered assistant breaks down complex articles, stories, and documents into bite-sized summaries, helping you understand the core message in simple language.
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Footer Section
    st.markdown("""
        <style>
        .landing-footer {
            background-color: #58CC02;
            margin-left: -4rem;
            margin-right: -4rem;
            margin-bottom: -4rem; /* Go to very bottom */
            padding: 4rem 2rem;
            width: calc(100% + 8rem) !important;
            text-align: center;
            color: white;
            font-family: 'Nunito', sans-serif;
            font-size: 1.5rem;
            font-weight: 800;
        }
        
        /* Default Buttons (Secondary) -> Green Pill (e.g. Random Word) */
        div.stButton > button[data-testid="baseButton-secondary"] {
            background-color: #58CC02 !important;
            color: white !important;
            border: 2px solid #58CC02 !important;
            box-shadow: 0 5px 0 #46A302 !important;
            padding: 0.75rem 2.5rem;
            font-size: 1.3rem;
            border-radius: 30px;
        }
        div.stButton > button[data-testid="baseButton-secondary"]:hover {
            background-color: #61E002 !important;
            transform: translateY(-2px);
            box-shadow: 0 7px 0 #46A302 !important;
        }
        

        </style>
        </style>
        <div class="landing-footer">
            Learn English anytime, anywhere, at your own pace
        </div>
    """, unsafe_allow_html=True)
    
    st.stop()

# --- Main App (Only renders if app_started is True) ---



# Clickable Logo Header (Replacing Hero Banner)
header_col, _ = st.columns([2, 5]) # Left align logo, empty space on right

with header_col:
    # Using HTML Link for Logo to avoid button styling conflicts and enable easy "Reset"
    st.markdown("""
        <style>
        .logo-link {
            font-family: 'Nunito', sans-serif;
            font-size: 1.8rem;
            font-weight: 900;
            text-decoration: none !important;
            color: #58CC02 !important;
            background: transparent !important;
            display: inline-flex;
            align-items: center;
            transition: transform 0.2s;
        }
        .logo-link:hover {
            color: #46A302 !important;
            transform: scale(1.05);
        }
        </style>
        <a href="." target="_self" class="logo-link">🦊 Shobdopath AI</a>
    """, unsafe_allow_html=True)


# Anchor for scrolling (kept for reference, though new flow handles entry)
st.markdown('<div id="main-menu"></div>', unsafe_allow_html=True)

# Create tabs for different functionalities
# tab1, tab2, tab3 = st.tabs(["Word Explorer", "Language Games", "Reading Assistant"])

# Custom Navigation Logic
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = None

# Navigation Bar
st.markdown('<div class="nav-container">', unsafe_allow_html=True)
_, nav_col1, nav_col2, nav_col3, _ = st.columns([1, 2, 2, 2, 1]) # 5 columns to center and constrain width

with nav_col1:
    if st.button("\nWord Explorer", use_container_width=True, type="primary"):
        st.session_state.active_tab = "Word Explorer"
with nav_col2:
    if st.button("\nLanguage Games", use_container_width=True, type="primary"):
        st.session_state.active_tab = "Language Games"
with nav_col3:
    if st.button("\nReading Assistant", use_container_width=True, type="primary"):
        st.session_state.active_tab = "Reading Assistant"
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---") # Separator

if st.session_state.active_tab == "Word Explorer":
    st.header('Word Explorer')
    
    col1, col2 = st.columns([3, 1])
    with col1:
        user_input_word = st.text_input("Enter a word to explore:")
    with col2:
        if st.button("Random Word"):
            common_words = ["serendipity", "eloquent", "ephemeral", "mellifluous", "petrichor", 
                           "luminous", "resilience", "ubiquitous", "sublime", "ethereal"]
            user_input_word = random.choice(common_words)
            st.session_state.random_word = user_input_word
    
    # Show the random word in the text input
    if 'random_word' in st.session_state:
        user_input_word = st.session_state.random_word
    
    selection_option = st.selectbox(
        "What would you like to know?",
        ('Synonym', 'Antonym', 'Bangla Translation', 'IPA Pronunciation', 
         'English Definition', 'Example Sentences', 'Etymology', 'Part of Speech')
    )


    template = load_prompt('word_explorer_prompt.json')

    if user_input_word:
        with st.spinner(f'Retrieving {selection_option.lower()} for "{user_input_word}"...'):
            fullTemplate = template.format(
                input_word=user_input_word,
                input_option=selection_option
            )
            result = get_gemini_response(fullTemplate)
            
            if result:
                # Display result in a styled container
                st.markdown(f"""
                <div class="speech-bubble">
                    <div class="result-header">{selection_option}</div>
                    <div class="result-content">{result.content}</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Quick access buttons for other options
            st.write("Quick Explore:")
            col1, col2, col3, col4 = st.columns(4)
            quick_options = {
                "Definition": "English Definition",
                "Synonyms": "Synonym", 
                "Examples": "Example Sentences",
                "Etymology": "Etymology"
            }
            
            for col, (label, option) in zip([col1, col2, col3, col4], quick_options.items()):
                if col.button(label) and option != selection_option:
                    with st.spinner(f'Retrieving {option.lower()} for "{user_input_word}"...'):
                        quick_template = template.format(
                            input_word=user_input_word,
                            input_option=option
                        )
                        quick_result = get_gemini_response(quick_template)
                        if quick_result:
                            st.markdown(f"""
                            <div class="speech-bubble">
                                <div class="result-header">{option}</div>
                                <div class="result-content">{quick_result.content}</div>
                            </div>
                            """, unsafe_allow_html=True)

elif st.session_state.active_tab == "Language Games":
    st.header("Language Games")
    
    # Initialize session state for game selection if not present
    if 'selected_game' not in st.session_state:
        st.session_state.selected_game = "Word Association"
    
    # Button-based navigation
    # Button-based navigation
    # Align with Tabs (75% width) -> 12.5% | 75% | 12.5%
    _, center_col, _ = st.columns([1, 6, 1])
    
    with center_col:
        col_g1, col_g2, col_g3 = st.columns(3)
        with col_g1:
            if st.button("Word Association", type="primary", use_container_width=True):
                st.session_state.selected_game = "Word Association"
        with col_g2:
            if st.button("Vocabulary Builder", type="primary", use_container_width=True):
                st.session_state.selected_game = "Vocabulary Builder"
        with col_g3:
            if st.button("Anagram Solver", type="primary", use_container_width=True):
                st.session_state.selected_game = "Anagram Solver"
            
    game_options = st.session_state.selected_game
    
    if game_options == "Word Association":
        st.subheader("Word Association Game")
        st.write("Enter a word and see what it makes the AI think of!")
        
        assoc_word = st.text_input("Enter a word for association:")
        if assoc_word:
            prompt = f"""Generate a mind map of 5 words that are strongly associated with '{assoc_word}'. 
            For each associated word, provide a brief explanation of the connection.
            Format: Associated word: explanation"""
            
            with st.spinner("Generating associations..."):
                result = get_gemini_response(prompt)
                if result:
                    st.markdown(f"""
                    <div class="speech-bubble">
                        <div class="result-header">Associations for "{assoc_word}"</div>
                        <div class="result-content">{result.content}</div>
                    </div>
                    """, unsafe_allow_html=True)
    
    elif game_options == "Vocabulary Builder":
        st.subheader("Vocabulary Builder")
        difficulty = st.select_slider(
            "Select difficulty level:",
            options=["Easy", "Medium", "Hard", "Advanced"]
        )
        
        if st.button("Generate New Word"):
            prompt = f"""Generate an interesting {difficulty.lower()} level English word that would help expand someone's vocabulary.
            Provide the word, its pronunciation, definition, and one example sentence.
            Format your response in these sections clearly labeled."""
            
            with st.spinner("Finding an interesting word..."):
                result = get_gemini_response(prompt)
                if result:
                    st.markdown(f"""
                    <div class="speech-bubble">
                        <div class="result-header">New Word: {difficulty} Level</div>
                        <div class="result-content">{result.content}</div>
                    </div>
                    """, unsafe_allow_html=True)
    
    elif game_options == "Anagram Solver":
        st.subheader("Anagram Solver")
        letters = st.text_input("Enter letters to rearrange:")
        if letters:
            prompt = f"""Find up to 10 meaningful English words that can be created using some or all of these letters: {letters}
            Sort them from longest to shortest. Only include valid English words."""
            
            with st.spinner("Finding anagrams..."):
                result = get_gemini_response(prompt)
                if result:
                    st.markdown(f"""
                    <div class="speech-bubble">
                        <div class="result-header">Anagrams for "{letters}"</div>
                        <div class="result-content">{result.content}</div>
                    </div>
                    """, unsafe_allow_html=True)

elif st.session_state.active_tab == "Reading Assistant":
    st.header("Reading Assistant")
    
    text_to_analyze = st.text_area("Paste text to analyze:", height=150)
    
    if text_to_analyze:
        analysis_type = st.radio(
            "What would you like to do with this text?",
            ["Simplify Language", "Identify Key Vocabulary", "Summarize"]
        )
        
        if st.button("Process Text"):
            if analysis_type == "Simplify Language":
                prompt = f"""Rewrite the following text using simpler language while preserving the meaning:
                
                {text_to_analyze}
                
                Make it accessible to someone with basic English proficiency."""
                
            elif analysis_type == "Identify Key Vocabulary":
                prompt = f"""Identify the 5-8 most important vocabulary words from the following text:
                
                {text_to_analyze}
                
                For each word, provide:
                1. The word itself
                2. Its definition as used in this context
                3. A simpler synonym"""
                
            else:  # Summarize
                prompt = f"""Summarize the following text in 2-3 sentences:
                
                {text_to_analyze}"""
            
            with st.spinner("Processing text..."):
                result = get_gemini_response(prompt)
                if result:
                    st.markdown(f"""
                    <div class="speech-bubble">
                        <div class="result-header">{analysis_type} Result</div>
                        <div class="result-content">{result.content}</div>
                    </div>
                    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center">
    <p>Made with ❤️ by debjotyms.com</p>
</div>
""", unsafe_allow_html=True)