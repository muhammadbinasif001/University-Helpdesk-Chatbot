from chatbot import Chatbot


def main():
    chatbot = Chatbot()
    print("University Helpdesk Chatbot")
    print("Ask about admissions, fees, timetables, examinations, labs, library and hostel.")
    print("Type 'exit' to stop.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in ("exit", "quit", "bye"):
            print("Chatbot: Goodbye! Best of luck with your studies.")
            break
        result = chatbot.ask(question)
        print("Chatbot:", result["answer"])
        print("Category:", result["category"], "| Office:", result["office"],
              "| Confidence:", round(result["confidence"], 2))
        if result["suggestions"]:
            print("Related questions:")
            for suggestion in result["suggestions"]:
                print("-", suggestion)
        feedback = input("Was this helpful? (yes/no, press Enter to skip): ").strip().lower()
        if feedback in ("yes", "no"):
            chatbot.save_feedback(question, result["answer"], feedback)
            print("Thank you. Your feedback is saved.")


if __name__ == "__main__":
    main()
