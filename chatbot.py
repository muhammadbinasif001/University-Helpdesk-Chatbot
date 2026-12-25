import csv
import difflib
import json
import os
import re
from datetime import datetime

import numpy as np
import pandas as pd

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    TfidfVectorizer = None
    cosine_similarity = None

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "i", "me", "my", "we", "you",
    "your", "he", "she", "it", "they", "what", "when", "where", "how",
    "who", "whom", "which", "can", "could", "do", "does", "did", "for",
    "of", "to", "in", "on", "at", "and", "or", "if", "please", "tell",
    "give", "about", "should", "will", "would", "there", "this", "that",
    "with", "from", "by", "be", "been", "have", "has", "had",
}
try:
    from nltk.corpus import stopwords
    STOP_WORDS = STOP_WORDS.union(set(stopwords.words("english")))
except Exception:
    pass


class TextPreprocessor:
    """Feature 1: lowercasing, tokenization and stopword removal."""

    def tokenize(self, text):
        text = str(text).lower()
        words = re.findall(r"[a-z0-9]+", text)
        clean_words = []
        for word in words:
            if word not in STOP_WORDS:
                clean_words.append(word)
        return clean_words

    def clean_text(self, text):
        return " ".join(self.tokenize(text))


class KnowledgeBase:
    """Feature 3: FAQ knowledge base loaded from JSON or CSV."""

    def __init__(self, file_path=None):
        if file_path is None:
            base = os.path.dirname(os.path.abspath(__file__))
            file_path = os.path.join(base, "data", "faqs.json")
        self.file_path = file_path
        self.faqs = self.load_faqs()

    def load_faqs(self):
        if self.file_path.lower().endswith(".csv"):
            data = pd.read_csv(self.file_path)
            return data.to_dict("records")
        with open(self.file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def categories(self):
        names = []
        for faq in self.faqs:
            if faq["category"] not in names:
                names.append(faq["category"])
        return names

    def summary(self):
        data = pd.DataFrame(self.faqs)
        return data.groupby("category").size().to_dict()


class IntentMatcher:
    """Feature 1 and 2: TF-IDF vectorization and cosine similarity."""

    def __init__(self, faqs, preprocessor, threshold=0.20):
        self.faqs = faqs
        self.preprocessor = preprocessor
        self.threshold = threshold
        self.documents = []
        for faq in faqs:
            text = faq["question"] + " " + faq["category"] + " " + faq.get("keywords", "")
            self.documents.append(preprocessor.clean_text(text))
        self.vocabulary = sorted(set(" ".join(self.documents).split()))
        self.vectorizer = None
        self.faq_vectors = None
        self._build_vectors()

    def _build_vectors(self):
        if TfidfVectorizer is not None:
            self.vectorizer = TfidfVectorizer()
            self.faq_vectors = self.vectorizer.fit_transform(self.documents)
        else:
            self.faq_vectors = self._tfidf_matrix(self.documents)

    def _tfidf_matrix(self, documents):
        # Simple TF-IDF with NumPy, used only if scikit-learn is missing.
        word_index = {word: i for i, word in enumerate(self.vocabulary)}
        matrix = np.zeros((len(documents), len(self.vocabulary)))
        for row, document in enumerate(documents):
            words = document.split()
            for word in words:
                if word in word_index:
                    matrix[row, word_index[word]] += 1
            if len(words) > 0:
                matrix[row] = matrix[row] / len(words)
        document_count = np.sum(matrix > 0, axis=0)
        idf = np.log((1 + len(documents)) / (1 + document_count)) + 1
        matrix = matrix * idf
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return matrix / norms

    def _fix_spelling(self, words):
        fixed = []
        for word in words:
            if word in self.vocabulary:
                fixed.append(word)
            else:
                close = difflib.get_close_matches(word, self.vocabulary, n=1, cutoff=0.80)
                fixed.append(close[0] if close else word)
        return fixed

    def match(self, question, top_n=3):
        words = self._fix_spelling(self.preprocessor.tokenize(question))
        clean_question = " ".join(words)
        if clean_question == "":
            return []
        if self.vectorizer is not None:
            question_vector = self.vectorizer.transform([clean_question])
            scores = cosine_similarity(question_vector, self.faq_vectors)[0]
        else:
            question_vector = self._tfidf_matrix([clean_question])
            scores = np.dot(question_vector, self.faq_vectors.T)[0]
        best_indexes = np.argsort(scores)[::-1][:top_n]
        results = []
        for index in best_indexes:
            results.append((self.faqs[int(index)], float(scores[int(index)])))
        return results


class FeedbackStore:
    """Feature 5: save helpful / not helpful feedback in a CSV file."""

    def __init__(self, file_path=None):
        if file_path is None:
            base = os.path.dirname(os.path.abspath(__file__))
            file_path = os.path.join(base, "data", "feedback.csv")
        self.file_path = file_path

    def save(self, question, answer, helpful):
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        file_exists = os.path.exists(self.file_path)
        with open(self.file_path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["time", "question", "answer", "helpful"])
            writer.writerow([datetime.now().isoformat(timespec="seconds"),
                             question, answer, helpful])


class Chatbot:
    """Main OOP class. It joins preprocessing, matching and fallback."""

    def __init__(self, knowledge_base=None, threshold=0.20):
        self.preprocessor = TextPreprocessor()
        self.knowledge_base = knowledge_base or KnowledgeBase()
        self.matcher = IntentMatcher(
            self.knowledge_base.faqs, self.preprocessor, threshold=threshold)
        self.feedback = FeedbackStore()

    def ask(self, question):
        question = str(question).strip()
        if question == "":
            return {
                "answer": "Please type your question, for example: How can I issue a book from the library?",
                "category": "General", "office": "Student Affairs Office",
                "confidence": 0.0, "matched_question": "", "suggestions": [],
                "is_fallback": True,
            }
        results = self.matcher.match(question, top_n=3)
        if not results or results[0][1] < self.matcher.threshold:
            suggestions = [faq["question"] for faq, score in results if score > 0]
            return {
                "answer": ("Sorry, I could not find a sure answer for this question. "
                           "Please check the suggested questions below, or contact the "
                           "Student Affairs Office or your department office with your "
                           "name, registration number, program and section."),
                "category": "General", "office": "Student Affairs Office",
                "confidence": float(results[0][1]) if results else 0.0,
                "matched_question": "", "suggestions": suggestions,
                "is_fallback": True,
            }
        faq, score = results[0]
        suggestions = [item[0]["question"] for item in results[1:] if item[1] > 0]
        return {
            "answer": faq["answer"], "category": faq["category"],
            "office": faq["office"], "confidence": float(score),
            "matched_question": faq["question"], "suggestions": suggestions,
            "is_fallback": False,
        }

    def save_feedback(self, question, answer, helpful):
        self.feedback.save(question, answer, helpful)
