import streamlit as st
import spacy
import mysql.connector
from transformers import pipeline
import re
import fitz  # PyMuPDF
import io
from transformers import pipeline
def initialize_database():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root1"
    )
    cursor = conn.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS resume_db")
    cursor.execute("USE resume_db")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS resume_data (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(255),
        contact VARCHAR(20),
        email VARCHAR(255),
        skills TEXT,
        education TEXT,
        experience TEXT,
        summary TEXT
    )
    """)
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Database and table initialized successfully.")

initialize_database()

nlp = spacy.load("en_core_web_sm")
summarizer = pipeline("summarization")

st.title("Resume Parser")

uploaded_file = st.file_uploader("Upload your resume (PDF format)", type="pdf")

def extract_name(file_bytes):
    memory_stream = io.BytesIO(file_bytes)
    try:
        # Try using PyMuPDF in a different way
        doc = fitz.Document(stream=memory_stream, filetype="pdf")
        text_with_fonts = []
        
        for page in doc:
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text_with_fonts.append({
                                "text": span["text"],
                                "font_size": span["size"]
                            })
        
        doc.close()
        
        # Sort text items by font size in descending order
        text_with_fonts.sort(key=lambda x: -x['font_size'])
        
        # Look for the first largest text block (assuming it's the name)
        for item in text_with_fonts:
            text = item['text'].strip()
            if re.match(r"^[A-Za-z\s]+$", text) and len(text.split()) <= 3:
                return text
        return "Unknown"
    except AttributeError:
        # If the above method fails, try alternative method
        memory_stream.seek(0)  # Reset stream position
        doc = fitz.open(stream=memory_stream, filetype="pdf")
        text_with_fonts = []
        
        for page in doc:
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text_with_fonts.append({
                                "text": span["text"],
                                "font_size": span["size"]
                            })
        
        doc.close()
        
        text_with_fonts.sort(key=lambda x: -x['font_size'])
        
        for item in text_with_fonts:
            text = item['text'].strip()
            if re.match(r"^[A-Za-z\s]+$", text) and len(text.split()) <= 3:
                return text
        return "Unknown"

def extract_text_from_pdf(file_bytes):
    memory_stream = io.BytesIO(file_bytes)
    try:
        doc = fitz.Document(stream=memory_stream, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
        return text.strip() if text else "No text extracted"
    except AttributeError:
        # If the above method fails, try alternative method
        memory_stream.seek(0)  # Reset stream position
        doc = fitz.open(stream=memory_stream, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
        return text.strip() if text else "No text extracted"

def extract_contact_info(text):
    phone = re.search(r"(\+91\s?)?\b\d{10}\b", text)
    email = re.search(r"\S+@\S+\.\S+", text)
    return phone.group(0) if phone else None, email.group(0) if email else None

def extract_skills(text):
    ml_keywords = [
        'python', 'sql', 'nlp', 'computer vision', 'tensorflow', 'keras', 
        'pytorch', 'scikit-learn', 'data analysis', 'data visualization',
        'mlops', 'docker', 'kubeflow', 'cloud computing', 'aws', 'azure',
        'gcp', 'hyperparameter tuning', 'feature engineering', 'model deployment',
        'big data', 'spark', 'data wrangling', 'pipeline automation'
    ]
    
    text_lower = text.lower()
    detected_skills = [skill for skill in ml_keywords if skill in text_lower]
    return ", ".join(set(detected_skills)) if detected_skills else "No specific skills detected"

def extract_education(text):
    education_section = re.search(r"EDUCATION\s*([\s\S]+?)(?=\n[A-Z]+\s|\n\n|$)", text, re.IGNORECASE)
    if education_section:
        education_text = education_section.group(1).strip()
    else:
        education_text = "No education details found"

    education_keywords = ["B.E", "Bachelor", "M.Tech", "MBA", "HSC", "SSLC", "Engineering", "CGPA", "Score"]
    education_lines = [line.strip() for line in education_text.split("\n") if any(keyword in line for keyword in education_keywords)]
    
    return " | ".join(education_lines) if education_lines else education_text

def extract_experience(text):
    experience_section = re.search(r"WORK EXPERIENCE\s*([\s\S]+?)(?=\n[A-Z]+\s|\n\n|$)", text, re.IGNORECASE)
    if experience_section:
        experience_text = experience_section.group(1).strip()
    else:
        experience_text = "No detailed experience found"

    experience_keywords = [
        "data scientist", "machine learning engineer", "data analyst", "software engineer", 
        "intern", "technical trainer", "developer", "business analyst", "deep learning", 
        "predictive models", "analysis", "applied machine learning", "trainer", 'internship',
        'junior software developer', "data engineer", 'junior'
    ]
    experience_lines = [line.strip() for line in experience_text.split("\n") if any(word in line.lower() for word in experience_keywords)]
    
    return " ".join(experience_lines) if experience_lines else experience_text

def summarize_text(text):
    summary = summarizer(text, max_length=150, min_length=30, do_sample=False)[0]["summary_text"]
    return summary

def store_to_db(data):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root1",
        database="resume_db"
    )
    cursor = conn.cursor()
    
    query = """
        INSERT INTO resume_data (name, contact, email, skills, education, experience, summary)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (
        data["name"], data["contact"], data["email"], data["skills"],
        data["education"], data["experience"], data["summary"]
    ))
    
    conn.commit()
    cursor.close()
    conn.close()

if uploaded_file is not None:
    try:
        file_bytes = uploaded_file.getvalue()
        
        name = extract_name(file_bytes)
        resume_text = extract_text_from_pdf(file_bytes)
        
        contact, email = extract_contact_info(resume_text)
        skills = extract_skills(resume_text)
        education = extract_education(resume_text)
        experience = extract_experience(resume_text)
        summary = summarize_text(resume_text)
        
        resume_data = {
            "name": name or "Unknown",
            "contact": contact,
            "email": email,
            "skills": skills,
            "education": education,
            "experience": experience,
            "summary": summary
        }
        
        store_to_db(resume_data)
        st.success("Resume data stored successfully in the database!")

        # Display parsed information
        st.write("**Name:**", name or "Not Found")
        st.write("**Contact:**", contact)
        st.write("**Email:**", email)
        st.write("**Skills:**", skills)
        st.write("**Education:**", education)
        st.write("**Experience:**", experience)
        st.write("**Summary:**", summary)
        
    except Exception as e:
        st.error(f"Error processing PDF: {str(e)}")






