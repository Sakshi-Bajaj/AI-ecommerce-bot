import streamlit as st

from products import get_products
from router import router
from faq import faq_answer

# Title
st.title("🧠 E-Commerce ChatBot for FAQs and Products")

# Session state to store conversation
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Predefined response logic (very simple)
def get_bot_response(user_input):
    return ask(user_input)

def ask(query):
    route, _ = router.route(query)
    if route == 'faq':
        return faq_answer(query)
    elif route == 'product':
        return get_products(query)
    else:
        return "No route configured"


# Chat input
user_input = st.chat_input("You:", key="user_input")

# On submit
if user_input:
    bot_response = get_bot_response(user_input)
    # Add to chat history
    st.session_state.chat_history.append(("You", user_input))
    st.session_state.chat_history.append(("Bot", bot_response))
    # Clear input

# Display chat history
for speaker, message in st.session_state.chat_history:
    if speaker == "You":
        st.markdown(f"**🧑 You:** {message}")
    else:
        st.markdown(f"**🤖 Bot:** {message}")
