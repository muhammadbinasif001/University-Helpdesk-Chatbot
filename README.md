# University Helpdesk Chatbot

An AI question-answering assistant for PAF-IAST students.

**Course:** COMP-212L Programming for AI Lab
**Instructor:** Mr Nafees Ahmad
**Group:** Muhammad bin Asif B25F0668AI060 (Lead, Algorithm / Logic),
Zafar Iqbal B25F0986AI061 (Data / Pipeline),
Abdullah Azam B25F2568AI092 (Backend / Interface) — BS AI, Section RED

**GitHub repository:** https://github.com/muhammadbinasif001/University-Helpdesk-Chatbot

## Features

1. NLP preprocessing: lowercasing, tokenization and stopword removal.
2. Intent matching: TF-IDF vectorization and cosine similarity with a
   confidence threshold of 0.20.
3. FAQ knowledge base: 30 questions about admissions, fees, timetables,
   examinations, labs, library, hostel and general help, stored in
   `data/faqs.json` and `data/faqs.csv`.
4. Smart fallback: closest questions and office guidance when no answer
   matches confidently.
5. Streamlit chat interface with OOP classes `Chatbot`, `IntentMatcher`
   and `KnowledgeBase`, plus helpful / not helpful feedback saved in
   `data/feedback.csv`.

## How to run

Install the libraries:

```bash
pip install -r requirements.txt
```

Run the web app:

```bash
streamlit run app.py
```

Or run the command line version:

```bash
python main.py
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Files

- `app.py` — Streamlit chat interface
- `main.py` — command line interface
- `chatbot.py` — `TextPreprocessor`, `KnowledgeBase`, `IntentMatcher`,
  `FeedbackStore` and `Chatbot` classes
- `data/faqs.json`, `data/faqs.csv` — FAQ knowledge base
- `tests/test_chatbot.py` — automated tests
- `requirements.txt` — required libraries
