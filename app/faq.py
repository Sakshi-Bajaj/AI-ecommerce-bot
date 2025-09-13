import os

from chromadb import HttpClient
import pandas as pd
import uuid
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

COLLECTION_NAME = "faqs"
faqs_path = Path(__file__).parent / "resources/faq_data.csv"
client = HttpClient(host="127.0.0.1", port=8000)

groq_client = Groq(
    api_key=os.environ.get("GROQ_API_KEY"),
)

faq_prompt= '''
Generate an answer of the question based on the context provided in here
===
context
===
'''


def load_faq(faqs_path):
    if COLLECTION_NAME not in [c.name for c in client.list_collections()]:
        df = pd.read_csv(faqs_path)
        questions = df['question']
        answers = df['answer']

        collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
        )

        uuids = [str(uuid.uuid4()) for _ in questions]

        collection.add(
            documents=questions.tolist(),
            ids=uuids,
            metadatas=[{"answer": answer} for answer in answers.tolist()]
        )

        print("Success:")
    #print(collection.peek())

def get_faq_context(query):
    collection = client.get_collection(name=COLLECTION_NAME)
    result =  collection.query(
        query_texts=[query],
        n_results=3)
    return " ".join([r.get('answer') for r in result['metadatas'][0]])

#

def get_answer(query, context):
    faq_prompt = f'''
    Generate an answer of the question based on the context only. 
    If answer is not found in context, say I don't know Don't make thing up on your language knowledge.
    ===
    context : {context}
    
    question : {query}
    ===
    '''
    chat_completion = groq_client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": faq_prompt,
            }
        ],
        model=os.environ.get("GROQ_MODEL"),  # Example model
    )

    return chat_completion.choices[0].message.content

def faq_answer(query):
    load_faq(faqs_path)
    context = get_faq_context(query)
    #print(context)
    answer = get_answer(query, context)
    return answer


if __name__ == '__main__':
    load_faq(faqs_path)
    query = "what's your policy on defective products?"
    #query = "Do you take cash as a payment option?"
    context = get_faq_context(query)
    print(context)
    answer = get_answer(query, context)
    print(answer)