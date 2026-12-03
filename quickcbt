
import streamlit as st
import random
import json
import os
import re
import pickle
import time

# --- Multi-user Setup ---
SESSIONS_DIR = "user_sessions"
os.makedirs(SESSIONS_DIR, exist_ok=True)

def get_current_username():
    """Get a sanitized version of the current username"""
    username = st.session_state.get('username', 'guest')
    safe_username = "".join([c for c in username if c.isalnum() or c in ('-', '_')]).strip()
    return safe_username if safe_username else "guest"

def get_session_file():
    """Get the persistent session file for the current user"""
    return os.path.join(SESSIONS_DIR, f"{get_current_username()}_pasted_session.pkl")

def save_session_state():
    """Save critical session state to the user's specific file for persistence"""
    try:
        session_data = {
            'questions': st.session_state.get('questions', []),
            'current_question': st.session_state.get('current_question', 0),
            'score': st.session_state.get('score', 0),
            'answered': st.session_state.get('answered', False),
            'user_answers': st.session_state.get('user_answers', []),
            'exam_completed': st.session_state.get('exam_completed', False),
            'topics': st.session_state.get('topics', {}),
            'questions_loaded': st.session_state.get('questions_loaded', False),
            'session_timestamp': time.time()
        }
        with open(get_session_file(), 'wb') as f:
            pickle.dump(session_data, f)
    except Exception as e:
        print(f"Warning: Could not save session: {e}")

def load_session_state():
    """Load user's session state from file if it exists and is recent"""
    try:
        session_file = get_session_file()
        if os.path.exists(session_file):
            file_age = time.time() - os.path.getmtime(session_file)
            if file_age < 24 * 3600:  # 24 hours
                with open(session_file, 'rb') as f:
                    session_data = pickle.load(f)
                return session_data
    except Exception as e:
        print(f"Warning: Could not load session: {e}")
    return None

# --- FIX: ROBUST QUESTION EXTRACTION ---
def extract_valid_questions(data_list):
    """Filters a list to return ONLY perfectly formatted questions"""
    valid_qs = []
    for q in data_list:
        if isinstance(q, dict) and 'question' in q and 'options' in q and 'correct_answer' in q:
            valid_qs.append(q)
    return valid_qs

def extract_questions_from_data(data):
    """Extract and validate questions from JSON data structure"""
    if isinstance(data, list):
        valid = extract_valid_questions(data)
        if valid: return valid
    
    possible_keys = [
        "programming_languages_exam_questions", "chemistry_questions",
        "questions", "quiz_questions", "exam_questions", "question_bank", "items"
    ]
    
    if isinstance(data, dict):
        for key in possible_keys:
            if key in data and isinstance(data[key], list):
                valid = extract_valid_questions(data[key])
                if valid: return valid
        
        # Fallback loop
        for key, value in data.items():
            if isinstance(value, list):
                valid = extract_valid_questions(value)
                if valid: return valid
                
    return None
# ---------------------------------------

def analyze_exam_topics(questions):
    """Analyze and categorize exam questions by topic"""
    topics = {}
    for q in questions:
        topic = q.get('topic', 'General')
        topics[topic] = topics.get(topic, 0) + 1
    return topics

def initialize_exam_state(questions=None):
    """Initialize or reset the exam state"""
    questions = questions or []
    # Forget radio selections left over from the previous attempt
    for key in list(st.session_state.keys()):
        if re.fullmatch(r"q\d+", str(key)):
            del st.session_state[key]
    st.session_state.questions = questions
    st.session_state.current_question = 0
    st.session_state.score = 0
    st.session_state.answered = False
    st.session_state.user_answers = [None] * len(questions)
    st.session_state.exam_completed = False
    st.session_state.topics = analyze_exam_topics(questions)
    st.session_state.questions_loaded = True
    save_session_state()

def parse_pasted_json(json_text):
    """Parse pasted JSON text and extract questions"""
    try:
        questions = extract_questions_from_data(json.loads(json_text.strip()))
    except json.JSONDecodeError as e:
        st.error(f"❌ Invalid JSON format: {e}")
        return None
    if not questions:
        st.error("❌ No valid questions found. Each question needs 'question', 'options' and 'correct_answer'.")
    return questions

def main():
    st.set_page_config(page_title="EXAM QUESTIONS", page_icon="💻", layout="wide", initial_sidebar_state="expanded")

    st.sidebar.header("👤 User Login")
    username_input = st.sidebar.text_input("Enter your Username:", value=st.session_state.get('username', ''))
    
    if not username_input.strip():
        st.title("💻 Multi-User Exam Application")
        st.warning("👈 Please enter a Username in the sidebar to start.")
        return
        
    if st.session_state.get('username') != username_input.strip():
        st.session_state.username = username_input.strip()
        keys_to_clear = ['questions', 'current_question', 'score', 'answered', 'user_answers', 'exam_completed', 'topics', 'questions_loaded']
        for key in keys_to_clear:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

    if 'questions_loaded' not in st.session_state:
        saved_session = load_session_state()
        if saved_session:
            for key, value in saved_session.items():
                st.session_state[key] = value
            st.success(f"🔁 Welcome back, **{st.session_state.username}**! Restored your previous exam session.")
        else:
            initialize_exam_state()
            st.success(f"👋 Welcome, **{st.session_state.username}**! Paste your questions to begin.")
    
    st.title(f"💻 Exam - Logged in as: {st.session_state.username}")
    st.markdown("### Your progress is automatically saved! Leave and return anytime.")
    st.info("💾 **Auto-save enabled**: Your progress is safely linked to your username.")
    
    with st.expander("📝 Paste JSON Questions", expanded=not st.session_state.get('questions')):
        json_text = st.text_area("Paste your JSON here:", height=200, key="json_text_area")
        if st.button("📥 Load Questions", type="primary"):
            if json_text.strip():
                questions = parse_pasted_json(json_text)
                if questions:
                    initialize_exam_state(questions)
                    st.rerun()
            else:
                st.warning("Paste your JSON first.")
    
    if not st.session_state.get('questions'):
        st.info("👆 No questions yet. Paste your JSON above and click **Load Questions**.")
        return
    
    st.write("---")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Questions", len(st.session_state.questions))
    with col2:
        st.metric("Topics Covered", len(st.session_state.topics))
    with col3:
        if not st.session_state.exam_completed:
            current_attempted = sum(1 for ans in st.session_state.user_answers if ans is not None)
            st.metric("Current Score", f"{st.session_state.score}/{current_attempted}")
        else:
            st.metric("Final Score", f"{st.session_state.score}/{len(st.session_state.questions)}")
    with col4:
        if st.button("🔄 Reset Exam"):
            initialize_exam_state(st.session_state.questions)
            st.rerun()
    
    answered_count = sum(1 for ans in st.session_state.user_answers if ans is not None)
    st.write(f"**Progress:** {answered_count}/{len(st.session_state.questions)} questions answered")
    
    with st.sidebar:
        st.header("📊 Exam Progress")
        current_score = st.session_state.score
        total_questions = len(st.session_state.questions)
        
        if not st.session_state.exam_completed:
            progress = answered_count / total_questions
            score_percentage = (current_score / answered_count) * 100 if answered_count > 0 else 0
        else:
            progress = 1.0
            score_percentage = (current_score / total_questions) * 100
        
        st.write(f"**Score:** {current_score}/{answered_count}")
        st.write(f"**Accuracy:** {score_percentage:.1f}%")
        st.progress(progress)
        
        st.header("💾 Session")
        if st.button("💾 Save Progress Now", use_container_width=True):
            save_session_state()
            st.success("Progress saved!")
        
        if st.button("🗑️ Clear My Saved Session", use_container_width=True):
            session_file = get_session_file()
            if os.path.exists(session_file):
                os.remove(session_file)
            st.success("Your saved session was cleared!")
            time.sleep(1)
            for key in ['questions_loaded']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
        
        st.header("🎯 Controls")
        if st.button("🔀 Shuffle Questions", use_container_width=True):
            random.shuffle(st.session_state.questions)
            st.session_state.current_question = 0
            st.session_state.answered = False
            save_session_state()
            st.rerun()
    
    if not st.session_state.exam_completed:
        current_q = st.session_state.questions[st.session_state.current_question]
        
        q_topic = current_q.get('topic', 'General')
        q_text = current_q.get('question', '⚠️ [Error: Question text missing from data]')
        q_options = current_q.get('options', {'Error': 'No options provided'})
        q_correct = current_q.get('correct_answer', '')
        
        st.subheader(f"📝 Question {st.session_state.current_question + 1}")
        st.markdown(f"**Topic:** {q_topic}")
        if 'page' in current_q:
            st.markdown(f"**Reference:** Page {current_q['page']}")
        
        st.markdown(f"### {q_text}")
        
        if not st.session_state.answered:
            option_labels = list(q_options.keys())
            previous_answer = st.session_state.user_answers[st.session_state.current_question]
            
            user_answer = st.radio(
                "Select your answer:",
                option_labels,
                index=option_labels.index(previous_answer) if previous_answer in option_labels else 0,
                format_func=lambda x: f"{x}. {q_options[x]}",
                key=f"q{st.session_state.current_question}"
            )
            
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("🚀 Submit Answer", type="primary"):
                    st.session_state.answered = True
                    st.session_state.user_answers[st.session_state.current_question] = user_answer
                    
                    if user_answer == q_correct:
                        st.session_state.score += 1
                    
                    save_session_state()
                    st.rerun()
        
        else:
            st.write("---")
            user_answer = st.session_state.user_answers[st.session_state.current_question]
            
            if user_answer == q_correct:
                st.success("🎉 **Correct!** Well done!")
            else:
                st.error(f"😞 **Incorrect.** The correct answer is **{q_correct}**")
            
            st.subheader("📋 Answer Review")
            option_labels = list(q_options.keys())
            for option in option_labels:
                option_text = f"{option}. {q_options[option]}"
                if option == q_correct:
                    st.success(f"✅ **{option_text}** - **Correct Answer**")
                elif option == user_answer:
                    st.error(f"❌ **{option_text}** - **Your Answer**")
                else:
                    st.write(f"📝 {option_text}")
            
            st.write("---")
            if 'explanation' in current_q and current_q['explanation']:
                st.subheader("💡 Explanation")
                st.info(current_q['explanation'])
            else:
                st.warning("No explanation available for this question.")
            
            st.write("---")
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                if st.session_state.current_question > 0:
                    if st.button("⏮️ Previous Question", use_container_width=True):
                        st.session_state.current_question -= 1
                        st.session_state.answered = False
                        save_session_state()
                        st.rerun()
            
            with col2:
                if st.session_state.current_question < len(st.session_state.questions) - 1:
                    if st.button("⏭️ Next Question", type="primary", use_container_width=True):
                        st.session_state.current_question += 1
                        st.session_state.answered = False
                        save_session_state()
                        st.rerun()
                else:
                    if st.button("🏁 Finish Exam", type="primary", use_container_width=True):
                        st.session_state.exam_completed = True
                        save_session_state()
                        st.rerun()
            
            with col3:
                if st.button("🔄 Try Again", use_container_width=True):
                    if user_answer == q_correct:
                        st.session_state.score -= 1 
                    st.session_state.answered = False
                    st.session_state.user_answers[st.session_state.current_question] = None
                    save_session_state()
                    st.rerun()
    
    else:
        st.balloons()
        st.success("## 🎉 Exam Completed!")
        
        final_score = st.session_state.score
        total_questions = len(st.session_state.questions)
        score_percentage = (final_score / total_questions) * 100
        
        st.subheader("📈 Final Exam Results")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Questions", total_questions)
        with col2:
            st.metric("Correct Answers", final_score)
        with col3:
            st.metric("Final Score", f"{score_percentage:.1f}%")
        
        st.write("---")
        if st.button("🔄 Take Exam Again", type="primary"):
            initialize_exam_state(st.session_state.questions)
            st.rerun()

if __name__ == "__main__":
    main()
