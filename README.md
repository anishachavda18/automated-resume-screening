# Automated Resume Screening System

An AI-based resume screening web application built using Python, Flask, MySQL and Machine Learning techniques.

## Features

* Job requirement management
* PDF resume upload
* Resume text extraction
* Automatic skill extraction
* Required skill matching
* Match percentage calculation
* Matched skills detection
* Missing skills detection
* Resume database storage
* Screening result database storage
* Admin dashboard
* Screening history

## Technologies Used

* Python
* Flask
* MySQL
* PyPDF
* Pandas
* Scikit-learn
* HTML
* CSS
* Jinja2

## Project Structure

```text
automated_resume_screening/
│
├── app.py
├── database.py
├── matcher.py
├── resume_processor.py
├── requirements.txt
├── README.md
├── templates/
└── uploads/
```

## How to Run

### 1. Create Virtual Environment

```bash
python -m venv venv
```

### 2. Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Create the required database and tables in MySQL.

Update the database configuration according to your local MySQL setup.

### 5. Run Application

```bash
python app.py
```

### 6. Open Browser

```text
http://127.0.0.1:5000
```

## Application Flow

```text
Job Requirement
      ↓
Resume Upload
      ↓
Resume Text Extraction
      ↓
Skill Extraction
      ↓
Skill Matching
      ↓
Match Percentage
      ↓
Screening Result
      ↓
Admin Dashboard
      ↓
Screening History
```
