# 🛒 E-Commerce Chatbot

An intelligent chatbot built with **Streamlit** that supports:

1. **Answering Frequently Asked Questions (FAQ)** related to e-commerce.
2. **Providing Shoe Product Details**.

The system classifies user queries and routes them to the appropriate module for a relevant response.

---

## 🚀 Features

- Natural language query handling
- Smart routing to either:
  - FAQ system
  - Product detail system
- Fallback for unknown or irrelevant queries
- Interactive web UI using Streamlit

---

## 🧠 Chatbot Flow Architecture

```mermaid
flowchart TD
    A[User Input] --> B[Router]
    B --> |FAQ| C[FAQ Module]
    B --> |Product| D[Product Module]
    B --> |None| E[No Match Handler]
    C --> F[Response]
    D --> F[Response]
    E --> F[Response]
   
   
```

![product screenshot](app/resources/e-commerce-chatbot.png)

### Set-up & Execution

1. Run the following command to install all dependencies. 

    ```bash
    pip install -r requirements.txt
    ```

1. Inside app folder, create a .env file with your GROQ credentials as follows:
    ```text
    GROQ_MODEL=<Add the model name, e.g. llama-3.3-70b-versatile>
    GROQ_API_KEY=<Add your groq api key here>
    ```

1. Run the streamlit app by running the following command.

    ```bash
    streamlit run app/main.py
    ```


### Note
1. Ensure your Chroma DB instance is running before launching the app.
