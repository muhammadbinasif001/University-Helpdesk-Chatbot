import streamlit as st

from chatbot import Chatbot

st.set_page_config(page_title="University Helpdesk Chatbot", page_icon="🎓")
st.title("🎓 University Helpdesk Chatbot")
st.write("PAF-IAST student helpdesk. Ask about admissions, fees, timetables, "
         "examinations, labs, library and hostel.")

if "chatbot" not in st.session_state:
    st.session_state.chatbot = Chatbot()
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant",
         "content": "Hello! I am the University Helpdesk Chatbot. How can I help you?"}
    ]

with st.sidebar:
    st.header("Project")
    st.write("**Course:** COMP-212L Programming for AI Lab")
    st.write("**Group:** Muhammad bin Asif (Lead), Zafar Iqbal, Abdullah Azam")
    st.write("**Categories:**")
    for name in st.session_state.chatbot.knowledge_base.categories():
        st.write("- " + name)
    st.write("**Example questions:**")
    st.write("- How can I apply for admission?")
    st.write("- What is the fee deadline?")
    st.write("- How can I issue a book from the library?")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Type your question here")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    result = st.session_state.chatbot.ask(question)
    reply = result["answer"]
    reply += "\n\n**Category:** " + result["category"]
    reply += " | **Office:** " + result["office"]
    reply += " | **Confidence:** " + str(round(result["confidence"], 2))
    if result["suggestions"]:
        reply += "\n\n**Related questions:**"
        for suggestion in result["suggestions"]:
            reply += "\n- " + suggestion
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.last_question = question
    st.session_state.last_answer = result["answer"]
    st.rerun()

if "last_question" in st.session_state:
    st.write("Was the last answer helpful?")
    col1, col2 = st.columns(2)
    if col1.button("👍 Helpful"):
        st.session_state.chatbot.save_feedback(
            st.session_state.last_question, st.session_state.last_answer, "yes")
        st.success("Thank you. Your feedback is saved.")
    if col2.button("👎 Not helpful"):
        st.session_state.chatbot.save_feedback(
            st.session_state.last_question, st.session_state.last_answer, "no")
        st.info("Thank you. Your feedback is saved and will help improve the FAQs.")
