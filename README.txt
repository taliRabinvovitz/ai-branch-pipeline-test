Retail Branch Locator & Entity Resolution Pipeline


Project Overview:
זהו Proof of Concept (PoC) למערכת אוטונומית לאיתור, חילוץ וטיוב נתונים של רשתות קמעונאיות. המערכת עושה שימוש ב-AI Pipeline אסינכרוני כדי לשאוב מידע עדכני מהרשת, להפוך אותו לנתונים מובנים (Structured Data) ולבצע איחוד ישויות (Deduplication) חכם.

Key Features:
Asynchronous Orchestration: ביצוע שאילתות מקביליות לשיפור ביצועים וקיצור זמן ריצה.
Google Search Grounding: אימות נתונים בזמן אמת באמצעות Gemini 2.5 וחיפוש Google.
Semantic Deduplication: איחוד כפילויות מבוסס הבנה סמנטית (Reasoning) ולא רק התאמת מחרוזות.
Data Integrity: מנגנון מובנה לטיפול בערכים חסרים (None-Fix logic) ואכיפת סכימה באמצעות Pydantic.

Tech Stack:
Language: Python 3.9+
AI Platform: Google Vertex AI
Model: Gemini 2.5 Flash
Libraries: google-genai, pydantic, asyncio

Prerequisites:
חשבון Google Cloud עם פרויקט פעיל.
גישה ל-Vertex AI API מופעלת בפרויקט.
התקנת Google Cloud SDK וביצוע אימות מקומי:
gcloud auth application-default login

Setup & Installation:
שכפול/העתקת קבצי הפרויקט לתיקייה מקומית.
התקנת תלויות:
pip install google-genai pydantic
הגדרת משתני סביבה:
העתק את הקובץ .env.example לקובץ חדש בשם .env.
עדכן את ה-PROJECT_ID למזהה הפרויקט שלך ב-GCP.

Execution:
להרצת ה-Pipeline המלא:
python main.py

Output:
בסיום הריצה, המערכת תפיק קובץ בשם final_branches_report.json המכיל את רשימת הסניפים המזוקקת עבור כל החברות שהוגדרו.

הסבר על שדה ה-Reasoning:
כל ישות כוללת שדה reasoning המספק שקיפות (Explainability) לתהליך קבלת ההחלטות של המודל (איחוד רשומות, העשרת נתונים או חילוץ ישיר).

Deployment:
Google Cloud service URL:
https://ai-pipeline-507267634784.us-central1.run.app

