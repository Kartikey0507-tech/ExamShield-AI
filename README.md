# ExamShield AI

ExamShield AI is an AI-powered exam paper leak detection and safe paper switching system. It is designed to reduce the impact of exam paper leaks by detecting leaked question papers early, blocking compromised paper sets, and selecting a safe non-leaked paper for all exam centers.

## Problem Statement

Exam paper leaks are a serious issue in India. When a question paper is leaked, exams are often cancelled or postponed, causing stress, delays, financial loss, and unfairness for honest students. In digital and online exam systems, leaks can happen through unauthorized access, screenshots, shared files, weak access control, or exam center misuse. Limited real-time monitoring and weak traceability make it difficult to quickly detect which set was leaked and where the leak may have originated.

## Proposed Solution

ExamShield AI stores multiple pre-approved question paper sets for the same online or digitally managed exam. If any set appears online, is found in a leaked screenshot, or is reported through suspicious content, the system detects which paper set is compromised using AI-based text similarity and OCR.

Once a set is identified as leaked, it is immediately blocked. The system then selects another safe non-leaked set and assigns the same selected paper to all exam centers or online exam sessions. This keeps the exam fair because every student receives the same safe paper, while reducing the chance of cancelling or postponing the exam.

The system also supports scheduled paper release, so exam centers or authorized exam sessions can access the selected paper only after the configured release time. This helps reduce early exposure and improves control over digital paper access.

## Key Features

- Admin dashboard for paper set management
- Add new paper sets from the app
- Manual leak detection using pasted leaked content
- OCR-based leak detection from uploaded paper images/screenshots
- Online leak monitor simulation for public platform scanning
- Add custom online posts for scanning
- AI-based text similarity using TF-IDF and cosine similarity
- Exact and partial question match count
- Risk level classification: LOW, MEDIUM, HIGH
- Automatic leaked paper blocking
- Automatic safe paper selection for all centers
- Scheduled paper release / time-locked exam center access
- Exam center portal with selected safe paper
- Watermark-based leak source tracking
- Activity logs for audit trail and monitoring
- Clear demo activity logs and online posts
- Polished Streamlit UI with custom CSS

## Tech Stack

- Python
- Streamlit
- scikit-learn
- pandas
- EasyOCR
- JSON file storage
- Custom CSS

## AI/ML Approach

ExamShield AI uses TF-IDF vectorization and cosine similarity to compare leaked content with stored question paper sets.

The system supports:

1. Text-based leak detection
2. OCR-based image leak detection
3. Question-level exact and partial matching
4. Confidence score generation
5. Risk level classification based on confidence and question matches

## How It Works

1. Exam authority uploads 5-7 pre-approved paper sets.
2. System stores all paper sets.
3. Admin can configure a scheduled release time for paper access.
4. A leak is detected from pasted content, uploaded image, or online monitoring.
5. AI compares leaked content with all stored paper sets.
6. The system shows confidence score, exact matches, partial matches, and risk level.
7. The matched leaked set is marked as blocked.
8. A safe non-leaked paper set is selected.
9. The same selected paper is assigned to all exam centers.
10. Exam centers can access the paper only after the scheduled release time.
11. Watermark tracking helps identify the possible leak source.
12. Activity logs record every important action.

## System Architecture

```mermaid
flowchart TD
    A[Exam Authority/Admin] --> B[Upload Pre-approved Paper Sets]
    B --> C[Paper Set Storage]
    C --> D[AI Leak Detection Engine]

    E[Manual Leak Report] --> D
    F[OCR Image Upload] --> D
    G[Online Leak Monitor] --> D

    D --> H{Leaked Set Detected?}
    H -- No --> I[Continue Monitoring]
    H -- Yes --> J[Show Confidence, Matches, Risk Level]
    J --> K[Block Leaked Paper Set]
    K --> L[Select Safe Paper Set]
    L --> M[Scheduled Release Check]
    M --> N[Exam Center Portal]
    L --> O[Activity Logs]

    P[Watermark Tracking] --> Q[Identify Possible Leak Source]
    D --> P

## Demo Flow

1. Open the Admin Dashboard.
2. Reset demo data.
3. Add or view paper sets.
4. Set a paper release schedule.
5. Go to Online Leak Monitor.
6. Add a suspicious online post or scan existing demo posts.
7. The system detects the leaked paper set.
8. The result shows confidence score, exact matches, partial matches, and risk level.
9. The leaked set is blocked automatically.
10. A new safe paper is selected for all centers.
11. Go to Manual Leak Detection and upload a leaked screenshot to test OCR.
12. Go to Exam Center Portal.
13. Select any exam center and view the final selected paper after release time.
14. Test watermark tracing by adding a watermark code in leaked content.

## Example Watermark Codes

- `WM-PATNA-001`
- `WM-DELHI-002`
- `WM-KOLKATA-003`

## How To Run

Create and activate virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

Open in browser:

```text
http://localhost:8501
```

## Future Scope

- Real-time monitoring of approved public web sources and official APIs
- Stronger semantic similarity using sentence embeddings
- PDF leak detection
- Multilingual OCR support for Indian languages
- Role-based login for admins and exam centers
- Encrypted paper storage
- Stronger time-locked paper access
- Advanced anomaly detection for suspicious logins and downloads
- Secure database integration
- Cloud deployment

## Core Value

**ExamShield AI** does not give different papers to different students. It protects fairness by giving the same non-leaked question paper to every student, while reducing the chance of cancelling the exam even if one or two paper sets are leaked.