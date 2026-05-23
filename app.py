import json
import random
import tempfile
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
import easyocr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
STYLE_FILE = ASSETS_DIR / "style.css"

PAPER_SETS_FILE = DATA_DIR / "paper_sets.json"
CENTERS_FILE = DATA_DIR / "centers.json"
ACTIVITY_LOGS_FILE = DATA_DIR / "activity_logs.json"
ONLINE_POSTS_FILE = DATA_DIR / "online_posts.json"
EXAM_SCHEDULE_FILE = DATA_DIR / "exam_schedule.json"

LEAK_CONFIDENCE_LIMIT = 45

ONLINE_POSTS = [
    {
        "source": "Public Telegram Channel",
        "time": "08:42 AM",
        "content": (
            "Leaked paper: Define artificial intelligence. "
            "What is machine learning? Explain supervised learning with an example."
        ),
    },
    {
        "source": "Public Website Forum",
        "time": "08:45 AM",
        "content": (
            "Exam tips: revise properly, carry admit card, sleep well, "
            "and reach center on time."
        ),
    },
    {
        "source": "Social Media Post",
        "time": "08:47 AM",
        "content": (
            "Possible paper leak: What is phishing? Define cybersecurity. "
            "Explain LAN and WAN. WM-DELHI-002"
        ),
    },
]


def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(file_path, data):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

def add_online_post(source, content):
    online_posts = load_json(ONLINE_POSTS_FILE)

    online_posts.insert(0, {
        "source": source,
        "time": datetime.now().strftime("%I:%M %p"),
        "content": content
    })

    save_json(ONLINE_POSTS_FILE, online_posts)

def clear_online_posts():
    save_json(ONLINE_POSTS_FILE, [])


def clear_activity_logs():
    save_json(ACTIVITY_LOGS_FILE, [])

def get_exam_schedule():
    return load_json(EXAM_SCHEDULE_FILE)


def save_exam_schedule(release_time):
    schedule = {
        "release_time": release_time
    }
    save_json(EXAM_SCHEDULE_FILE, schedule)


def is_paper_released():
    schedule = get_exam_schedule()
    release_time = schedule.get("release_time", "")

    if not release_time:
        return True

    release_datetime = datetime.strptime(release_time, "%Y-%m-%d %H:%M")
    return datetime.now() >= release_datetime

def add_activity_log(message):
    logs = load_json(ACTIVITY_LOGS_FILE)

    logs.insert(0, {
        "time": datetime.now().strftime("%I:%M:%S %p"),
        "message": message
    })

    save_json(ACTIVITY_LOGS_FILE, logs)


def get_paper_text(paper):
    return " ".join(paper["questions"])

@st.cache_resource
def load_ocr_reader():
    return easyocr.Reader(["en"], gpu=False)


def extract_text_from_image(uploaded_file):
    reader = load_ocr_reader()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_file:
        temp_file.write(uploaded_file.read())
        temp_image_path = temp_file.name

    extracted_parts = reader.readtext(temp_image_path, detail=0)
    return " ".join(extracted_parts)


def detect_leaked_set(leaked_text, paper_sets):
    paper_texts = [get_paper_text(paper) for paper in paper_sets]
    all_texts = paper_texts + [leaked_text]

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(all_texts)

    leaked_vector = vectors[-1]
    paper_vectors = vectors[:-1]

    similarities = cosine_similarity(leaked_vector, paper_vectors)[0]
    best_index = similarities.argmax()
    confidence = similarities[best_index] * 100

    return paper_sets[best_index], confidence


def block_paper_set(paper_sets, leaked_set_id):
    for paper in paper_sets:
        if paper["id"] == leaked_set_id:
            paper["status"] = "blocked"
        elif paper["status"] == "selected":
            paper["status"] = "safe"
    return paper_sets

def reset_paper_sets(paper_sets):
    for paper in paper_sets:
        paper["status"] = "safe"

    save_json(PAPER_SETS_FILE, paper_sets)
    return paper_sets

def add_paper_set(paper_sets, paper_id, title, questions_text):
    questions = [
        question.strip()
        for question in questions_text.split("\n")
        if question.strip()
    ]

    new_paper = {
        "id": paper_id,
        "title": title,
        "status": "safe",
        "questions": questions,
    }

    paper_sets.append(new_paper)
    save_json(PAPER_SETS_FILE, paper_sets)

    return paper_sets

def select_safe_set(paper_sets):
    safe_sets = [paper for paper in paper_sets if paper["status"] == "safe"]

    if not safe_sets:
        return None, paper_sets

    selected_paper = random.choice(safe_sets)

    for paper in paper_sets:
        if paper["id"] == selected_paper["id"]:
            paper["status"] = "selected"

    return selected_paper, paper_sets


def find_watermark_source(leaked_text, centers):
    for center in centers:
        if center["watermark"] in leaked_text:
            return center
    return None

def analyze_question_matches(leaked_text, paper):
    leaked_text_lower = leaked_text.lower()

    exact_matches = []
    partial_matches = []

    for question in paper["questions"]:
        question_lower = question.lower()

        if question_lower in leaked_text_lower:
            exact_matches.append(question)
        else:
            question_words = set(question_lower.replace("?", "").replace(".", "").split())
            leaked_words = set(leaked_text_lower.replace("?", "").replace(".", "").split())

            if not question_words:
                continue

            common_words = question_words.intersection(leaked_words)
            match_ratio = len(common_words) / len(question_words)

            if match_ratio >= 0.4:
                partial_matches.append(question)

    return exact_matches, partial_matches

def calculate_risk_level(confidence, exact_count, partial_count):
    if confidence >= 70 or exact_count >= 2:
        return "HIGH"
    if confidence >= 45 or exact_count >= 1 or partial_count >= 2:
        return "MEDIUM"
    return "LOW"

def handle_leak_action(leaked_text, paper_sets, centers):
    detected_paper, confidence = detect_leaked_set(leaked_text, paper_sets)
    source_center = find_watermark_source(leaked_text, centers)

    add_activity_log(
        f"Leak detected: {detected_paper['title']} matched with {confidence:.2f}% confidence."
    )

    if source_center:
        add_activity_log(
            f"Possible leak source identified: {source_center['name']} ({source_center['watermark']})."
        )

    paper_sets = block_paper_set(paper_sets, detected_paper["id"])
    add_activity_log(f"{detected_paper['title']} was blocked.")

    selected_paper, paper_sets = select_safe_set(paper_sets)

    if selected_paper:
        add_activity_log(
            f"{selected_paper['title']} selected as the new safe paper for all centers."
        )
    else:
        add_activity_log("No safe paper set available after blocking leaked set.")

    save_json(PAPER_SETS_FILE, paper_sets)

    return detected_paper, confidence, source_center, selected_paper, paper_sets

st.set_page_config(page_title="ExamShield AI", layout="wide")

def load_css(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        st.markdown(f"<style>{file.read()}</style>", unsafe_allow_html=True)


load_css(STYLE_FILE)

st.markdown(
    """
    <div class="info-card">
        <div class="info-card-title">ExamShield AI</div>
        <div class="info-card-text">
            AI-powered exam paper leak detection, source tracking, and safe paper switching system.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

paper_sets = load_json(PAPER_SETS_FILE)
centers = load_json(CENTERS_FILE)

menu = st.sidebar.radio(
    "Navigation",
    [
        "Admin Dashboard",
        "Manual Leak Detection",
        "Online Leak Monitor",
        "Exam Center Portal",
    ],
)

if menu == "Admin Dashboard":
    st.header("Paper Set Dashboard")

    if st.button("Reset Demo Data"):
        paper_sets = reset_paper_sets(paper_sets)
        st.success("All paper sets have been reset to SAFE.")
    
        st.subheader("Exam Release Schedule")

    current_schedule = get_exam_schedule()
    current_release_time = current_schedule.get("release_time", "")

    release_date = st.date_input("Paper Release Date")
    release_time = st.time_input("Paper Release Time")

    if st.button("Save Release Schedule"):
        release_datetime = datetime.combine(release_date, release_time)
        formatted_release_time = release_datetime.strftime("%Y-%m-%d %H:%M")

        save_exam_schedule(formatted_release_time)
        add_activity_log(f"Paper release scheduled for {formatted_release_time}.")
        st.success(f"Release time saved: {formatted_release_time}")

    if current_release_time:
        st.info(f"Current release schedule: {current_release_time}")
    else:
        st.info("No release schedule set. Paper access is currently open.")

    total_sets = len(paper_sets)
    safe_sets = len([paper for paper in paper_sets if paper["status"] == "safe"])
    blocked_sets = len([paper for paper in paper_sets if paper["status"] == "blocked"])
    selected_sets = len([paper for paper in paper_sets if paper["status"] == "selected"])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Sets", total_sets)
    col2.metric("Safe Sets", safe_sets)
    col3.metric("Blocked Sets", blocked_sets)
    col4.metric("Selected Set", selected_sets)

    selected_papers = [paper for paper in paper_sets if paper["status"] == "selected"]
    blocked_papers = [paper for paper in paper_sets if paper["status"] == "blocked"]
    safe_papers = [paper for paper in paper_sets if paper["status"] == "safe"]

    if selected_papers:
        st.success(f"Final paper selected for all centers: {selected_papers[0]['title']}")
    else:
        st.info("No final paper selected yet.")

    if blocked_papers:
        blocked_names = ", ".join([paper["title"] for paper in blocked_papers])
        st.error(f"Blocked leaked paper sets: {blocked_names}")

    with st.expander("View Safe Paper Sets"):
        for paper in safe_papers:
            st.write(f"- {paper['title']}")

    table_data = []
    for paper in paper_sets:
        if paper["status"] == "safe":
            status_view = "SAFE"
        elif paper["status"] == "blocked":
            status_view = "BLOCKED"
        elif paper["status"] == "selected":
            status_view = "SELECTED"
        else:
            status_view = paper["status"].upper()

        table_data.append(
            {
                "Paper ID": paper["id"],
                "Title": paper["title"],
                "Status": status_view,
                "Total Questions": len(paper["questions"]),
            }
        )

    st.dataframe(pd.DataFrame(table_data), use_container_width=True)

    st.subheader("Paper Status Overview")

    for paper in paper_sets:
        if paper["status"] == "safe":
            badge_class = "status-safe"
            badge_text = "SAFE"
        elif paper["status"] == "blocked":
            badge_class = "status-blocked"
            badge_text = "BLOCKED"
        elif paper["status"] == "selected":
            badge_class = "status-selected"
            badge_text = "SELECTED"
        else:
            badge_class = "status-safe"
            badge_text = paper["status"].upper()

        st.markdown(
            f"""
            <div class="info-card">
                <div class="info-card-title">{paper['title']}</div>
                <span class="{badge_class}">{badge_text}</span>
                <div class="info-card-text" style="margin-top: 10px;">
                    Paper ID: {paper['id']} | Questions: {len(paper['questions'])}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    st.subheader("Recent Activity Logs")

    if st.button("Clear Activity Logs"):
        clear_activity_logs()
        st.success("Activity logs cleared.")

    activity_logs = load_json(ACTIVITY_LOGS_FILE)

    if activity_logs:
        st.dataframe(pd.DataFrame(activity_logs), use_container_width=True)
    else:
        st.info("No activity logs yet.")
    st.subheader("Add New Paper Set")

    with st.form("add_paper_form"):
        paper_id = st.text_input("Paper ID", placeholder="Example: SET-F")
        paper_title = st.text_input("Paper Title", placeholder="Example: Paper Set F")
        questions_text = st.text_area(
            "Enter questions, one question per line",
            height=160,
            placeholder="What is AI?\nWhat is machine learning?\nExplain supervised learning."
        )

        submitted = st.form_submit_button("Add Paper Set")

        if submitted:
            existing_ids = [paper["id"] for paper in paper_sets]

            if not paper_id.strip() or not paper_title.strip() or not questions_text.strip():
                st.warning("Please fill Paper ID, Paper Title, and Questions.")
            elif paper_id in existing_ids:
                st.error("This Paper ID already exists. Use a different ID.")
            else:
                paper_sets = add_paper_set(
                    paper_sets,
                    paper_id.strip(),
                    paper_title.strip(),
                    questions_text
                )
                st.success(f"{paper_title} has been added successfully.")

elif menu == "Manual Leak Detection":
    st.header("AI Leak Detection")

    leaked_text = st.text_area(
        "Paste leaked question text or leaked paper content here",
        height=180,
    )

    uploaded_image = st.file_uploader(
        "Or upload leaked paper image/screenshot",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_image:
        with st.spinner("Extracting text from image using OCR..."):
            ocr_text = extract_text_from_image(uploaded_image)

        st.subheader("OCR Extracted Text")
        st.text_area("Extracted text from uploaded image", value=ocr_text, height=140)

        if not leaked_text.strip():
            leaked_text = ocr_text

    if st.button("Detect Leaked Set"):
        if not leaked_text.strip():
            st.warning("Please paste leaked content first.")
        else:
            (
                detected_paper,
                confidence,
                source_center,
                selected_paper,
                paper_sets,
            ) = handle_leak_action(leaked_text, paper_sets, centers)

            st.error(f"Detected Leaked Paper: {detected_paper['title']}")
            st.write(f"Match Confidence: **{confidence:.2f}%**")

            exact_matches, partial_matches = analyze_question_matches(
            leaked_text,
            detected_paper
            )

            st.write(f"Exact Questions Matched: **{len(exact_matches)}**")
            st.write(f"Partial Questions Matched: **{len(partial_matches)}**")

            risk_level = calculate_risk_level(
                confidence,
                len(exact_matches),
                len(partial_matches)
            )

            if risk_level == "HIGH":
                st.error("Risk Level: HIGH")
            elif risk_level == "MEDIUM":
                st.warning("Risk Level: MEDIUM")
            else:
                st.info("Risk Level: LOW")

            with st.expander("View matched questions"):
                if exact_matches:
                    st.subheader("Exact Matches")
                    for question in exact_matches:
                        st.write(f"- {question}")

                if partial_matches:
                    st.subheader("Partial Matches")
                    for question in partial_matches:
                        st.write(f"- {question}")

                if not exact_matches and not partial_matches:
                    st.write("No direct question-level matches found. Detection is based on overall text similarity.")

            if source_center:
                st.warning(
                    f"Possible leak source: {source_center['name']} "
                    f"({source_center['watermark']})"
                )
            else:
                st.info("No center watermark found in leaked content.")

            st.success(f"{detected_paper['title']} has been blocked.")

            if selected_paper:
                st.success(
                    f"New safe paper selected for all centers: {selected_paper['title']}"
                )
            else:
                st.error("No safe paper sets are available. Exam cannot continue safely.")

elif menu == "Online Leak Monitor":
    st.header("Online Leak Monitor")
    st.caption(
        "This prototype scans demo public posts and checks whether any post matches stored paper sets."
    )

    st.subheader("Add Demo Online Post")

    with st.form("add_online_post_form"):
        post_source = st.text_input(
            "Source",
            placeholder="Example: Public Telegram Channel"
        )
        post_content = st.text_area(
            "Post Content",
            height=140,
            placeholder="Paste suspicious online post content here"
        )

        post_submitted = st.form_submit_button("Add Online Post")

        if post_submitted:
            if not post_source.strip() or not post_content.strip():
                st.warning("Please enter both source and post content.")
            else:
                add_online_post(post_source.strip(), post_content.strip())
                st.success("Online post added successfully.")

    online_posts = load_json(ONLINE_POSTS_FILE)

    st.subheader("Monitored Online Posts")

    if st.button("Clear Online Posts"):
        clear_online_posts()
        st.success("Online posts cleared.")
        online_posts = []

    st.dataframe(pd.DataFrame(online_posts), use_container_width=True)

    if st.button("Scan Online Platforms"):
        leak_alerts = []

        for post in online_posts:
            detected_paper, confidence = detect_leaked_set(post["content"], paper_sets)

            if confidence >= LEAK_CONFIDENCE_LIMIT:
                leak_alerts.append(
                    {
                        "post": post,
                        "paper": detected_paper,
                        "confidence": confidence,
                    }
                )

        if not leak_alerts:
            st.success("No paper leak found in monitored online posts.")
            add_activity_log("Online platforms scanned. No matching paper leak found.")
        else:
            strongest_alert = max(leak_alerts, key=lambda alert: alert["confidence"])

            post = strongest_alert["post"]
            leak_text = post["content"]

            (
                detected_paper,
                confidence,
                source_center,
                selected_paper,
                paper_sets,
            ) = handle_leak_action(leak_text, paper_sets, centers)

            add_activity_log(
                f"Online leak alert from {post['source']} at {post['time']}."
            )

            st.error("Possible online paper leak detected.")
            st.write(f"Source: **{post['source']}**")
            st.write(f"Time: **{post['time']}**")
            st.write(f"Matched Paper: **{detected_paper['title']}**")
            st.write(f"Match Confidence: **{confidence:.2f}%**")

            exact_matches, partial_matches = analyze_question_matches(
                leak_text,
                detected_paper
            )

            st.write(f"Exact Questions Matched: **{len(exact_matches)}**")
            st.write(f"Partial Questions Matched: **{len(partial_matches)}**")

            risk_level = calculate_risk_level(
                confidence,
                len(exact_matches),
                len(partial_matches)
            )

            if risk_level == "HIGH":
                st.error("Risk Level: HIGH")
            elif risk_level == "MEDIUM":
                st.warning("Risk Level: MEDIUM")
            else:
                st.info("Risk Level: LOW")

            with st.expander("View matched questions"):
                if exact_matches:
                    st.subheader("Exact Matches")
                    for question in exact_matches:
                        st.write(f"- {question}")

                if partial_matches:
                    st.subheader("Partial Matches")
                    for question in partial_matches:
                        st.write(f"- {question}")

                if not exact_matches and not partial_matches:
                    st.write(
                        "No direct question-level matches found. "
                        "Detection is based on overall text similarity."
                    )

            st.code(post["content"])

            if source_center:
                st.warning(
                    f"Possible leak source: {source_center['name']} "
                    f"({source_center['watermark']})"
                )
            else:
                st.info("No center watermark found in this online post.")

            st.success(f"{detected_paper['title']} has been blocked.")

            if selected_paper:
                st.success(
                    f"New safe paper selected for all centers: {selected_paper['title']}"
                )
            else:
                st.error("No safe paper sets are available. Exam cannot continue safely.")

elif menu == "Exam Center Portal":
    st.header("Exam Center Paper Access")

    center_names = [center["name"] for center in centers]
    selected_center_name = st.selectbox("Select Exam Center", center_names)

    selected_center = next(
        center for center in centers if center["name"] == selected_center_name
    )

    selected_papers = [paper for paper in paper_sets if paper["status"] == "selected"]

    if not selected_papers:
        st.warning("No paper has been selected yet.")
    elif not is_paper_released():
        schedule = get_exam_schedule()
        st.warning(f"Paper access is locked until {schedule['release_time']}.")
    else:
        selected_paper = selected_papers[0]

        st.subheader(selected_paper["title"])
        st.info(f"Watermark: {selected_center['watermark']}")

        for index, question in enumerate(selected_paper["questions"], start=1):
            st.write(f"Q{index}. {question}")

        st.caption(
            "All centers receive the same selected non-leaked paper. "
            "Watermark helps trace possible leak source."
        )

st.markdown(
    """
    <div class="footer">
        ExamShield AI | AI-powered paper leak detection and safe exam continuity system
    </div>
    """,
    unsafe_allow_html=True
)