# Resume Genius — Intelligent PDF Resume Parser

An AI-powered resume parser that automatically extracts and organizes key information from PDF resumes using NLP, regex, and transformer-based summarization, with a clean Streamlit web interface and MySQL database storage.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Repository Structure](#repository-structure)
- [How It Works](#how-it-works)
- [Features](#features)
- [Getting Started](#getting-started)
- [Database Setup](#database-setup)
- [Future Improvements](#future-improvements)

---

## Project Overview

Manually screening resumes is time-consuming and error-prone. This project builds an end-to-end automated resume parsing system that:

- Extracts text from PDF resumes using **PyMuPDF**
- Identifies name, contact, email, skills, education, and experience using **SpaCy NLP** and **Regex**
- Generates a concise candidate summary using **HuggingFace Transformers**
- Stores all parsed data securely in a **MySQL database**
- Displays results through an interactive **Streamlit** web app

---

## Repository Structure

```
resume-genius/
│
├── Resume.py                  # Main Streamlit app
├── RESUMEPARSER.docx          # Project report
├── requirement.txt            # Python dependencies
├── simulated_logs.csv         # Sample/test logs
└── README.md
```

---

## How It Works

### 1. PDF Upload

User uploads a resume via the Streamlit interface. The file is read as a byte stream using PyMuPDF (fitz).

### 2. Name Extraction

Font size metadata is analyzed to identify the largest text block, which typically represents the candidate name. Regex filters ensure it matches a valid name pattern.

### 3. Contact Information

Phone numbers and email addresses are extracted using regex patterns that handle various formats, including international dialing codes.

### 4. Skill Detection

A predefined keyword list is matched against the resume text (case-insensitive). Detected skills are deduplicated and returned as a comma-separated list.

Supported skill keywords include:

```
Python, SQL, NLP, TensorFlow, Keras, PyTorch, scikit-learn,
Docker, AWS, Azure, GCP, Spark, MLOps, Data Analysis, and more
```

### 5. Education and Experience

Section headers like EDUCATION and WORK EXPERIENCE are identified using regex. Relevant lines are filtered using domain keywords such as B.E, Bachelor, Internship, Data Scientist, etc.

### 6. Resume Summarization

The full resume text is passed to a HuggingFace summarization pipeline, generating a concise 30-150 word summary of the candidate profile.

### 7. Database Storage

All extracted fields are inserted into a MySQL database table with the following schema:

| Field | Type |
|---|---|
| id | INT (Primary Key) |
| name | VARCHAR(255) |
| contact | VARCHAR(20) |
| email | VARCHAR(255) |
| skills | TEXT |
| education | TEXT |
| experience | TEXT |
| summary | TEXT |

---

## Features

| Feature | Description |
|---|---|
| PDF Parsing | Extracts text and font metadata from uploaded PDF resumes |
| Name Extraction | Identifies candidate name using font size analysis |
| Contact Extraction | Regex-based phone and email detection |
| Skill Detection | Keyword matching across 20+ ML/tech skills |
| Education Parsing | Extracts degree, institution, and qualification details |
| Experience Parsing | Detects job titles, roles, and internship details |
| AI Summarization | Generates a concise resume summary via Transformers |
| Database Storage | Stores all parsed data in a structured MySQL database |
| Streamlit UI | Clean, interactive web interface for upload and display |

---

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/resume-genius.git
cd resume-genius
```

### 2. Install Dependencies

```bash
pip install -r requirement.txt
```

```
pandas
numpy
streamlit
spacy
mysql-connector-python
transformers
tensorflow
PyMuPDF==1.23.8
keras
tf-keras
```

### 3. Download SpaCy Model

```bash
python -m spacy download en_core_web_sm
```

### 4. Run the App

```bash
streamlit run Resume.py
```

### Running on Google Colab

```bash
!curl ipv4.icanhazip.com
!streamlit run Resume.py &>./logs.txt & npx localtunnel --port 8501
```

---

## Database Setup

Make sure MySQL is running locally. The app automatically creates the database and table on first run.

Default credentials used in the code:

```
Host     : localhost
User     : root
Password : root1
Database : resume_db
Table    : resume_data
```

> Update the credentials in `Resume.py` if your MySQL setup is different.

---

## Future Improvements

- [ ] OCR support for scanned/image-based resumes (Tesseract / Google Vision)
- [ ] BERT-based contextual skill inference
- [ ] Multilingual resume support (mBERT)
- [ ] Resume scoring and candidate ranking
- [ ] Integration with Applicant Tracking Systems (ATS)
- [ ] Export parsed data to CSV or Excel
- [ ] Dashboard with analytics and skill distribution charts

---

## Acknowledgements

- HuggingFace Transformers — summarization pipeline
- SpaCy — NLP and named entity recognition
- PyMuPDF — PDF text and font extraction
- Streamlit — interactive web interface

---

## License

This project is open source under the [MIT License](LICENSE).
