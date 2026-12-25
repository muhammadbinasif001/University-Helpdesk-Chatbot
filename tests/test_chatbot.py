import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chatbot import Chatbot, KnowledgeBase, TextPreprocessor


class TestChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Chatbot()

    def test_preprocessing(self):
        words = TextPreprocessor().tokenize("How can I PAY my Fee?")
        self.assertEqual(words, ["pay", "fee"])

    def test_knowledge_base_categories(self):
        categories = KnowledgeBase().categories()
        for name in ["Admissions", "Fees", "Timetables", "Examinations",
                     "Labs", "Library", "Hostel"]:
            self.assertIn(name, categories)

    def test_admission_question(self):
        result = self.bot.ask("How can I apply for admission?")
        self.assertEqual(result["category"], "Admissions")
        self.assertFalse(result["is_fallback"])

    def test_fee_question(self):
        result = self.bot.ask("What is the fee deadline?")
        self.assertEqual(result["category"], "Fees")
        self.assertFalse(result["is_fallback"])

    def test_library_question(self):
        result = self.bot.ask("How can I issue a book from the library?")
        self.assertEqual(result["category"], "Library")
        self.assertFalse(result["is_fallback"])

    def test_spelling_mistake(self):
        result = self.bot.ask("How can I get a book from the libary?")
        self.assertEqual(result["category"], "Library")

    def test_unknown_question_fallback(self):
        result = self.bot.ask("Who won the cricket match yesterday?")
        self.assertTrue(result["is_fallback"])

    def test_empty_question(self):
        result = self.bot.ask("")
        self.assertTrue(result["is_fallback"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
