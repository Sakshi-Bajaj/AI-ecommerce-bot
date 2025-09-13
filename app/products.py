import os
import sqlite3
from pathlib import Path

import pandas
import regex
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
groq_client = Groq(
    api_key=os.environ.get("GROQ_API_KEY")
)

DB_PATH = Path(__file__).parent / "db.sqlite"


sql1_prompt= '''
Generate a sql query based question asked using the schema provided under <SCHEMA> </SCHEMA> tag. 
Wrap the result sql query under <SQL> </SQL> tags
If you are not able to generate sql query based on the question provided return None Don't make up things. 
<SCHEMA>
table: product 

fields: 
product_link - string (hyperlink to product)	
title - string (name of the product)	
brand - string (brand of the product)	
price - integer (price of the product in Indian Rupees)	
discount - float (discount on the product. 10 percent discount is represented as 0.1, 20 percent as 0.2, and such.)	
avg_rating - float (average rating of the product. Range 0-5, 5 is the highest.)	
total_ratings - integer (total number of ratings for the product)
</SCHEMA>

Make sure whenever you try to search for the brand name, the name can be in any case. 
So, make sure to use %LIKE% to find the brand in condition. Never use "ILIKE". 
Create a single SQL query for the question provided. 
The query should have all the fields in SELECT clause (i.e. SELECT *)

total_ratings is the actual ratings value
===
'''

sql_prompt = """You are an expert in understanding the database schema and generating SQL queries for a natural language question asked
pertaining to the data you have. The schema is provided in the schema tags. 
<schema> 
table: product 

fields: 
product_link - string (hyperlink to product)	
title - string (name of the product)	
brand - string (brand of the product)	
price - integer (price of the product in Indian Rupees)	
discount - float (discount on the product. 10 percent discount is represented as 0.1, 20 percent as 0.2, and such.)	
avg_rating - float (average rating of the product. Range 0-5, 5 is the highest.)	
total_ratings - integer (total number of ratings for the product)

</schema>
Make sure whenever you try to search for the brand name, the name can be in any case. 
So, make sure to use %LIKE% to find the brand in condition. Never use "ILIKE". 
Create a single SQL query for the question provided. 
The query should have all the fields in SELECT clause (i.e. SELECT *)

Just the SQL query is needed, nothing more. Always provide the SQL in between the <SQL></SQL> tags."""


comprehension_prompt = """You are an expert in understanding the context of the question and replying based on the data pertaining to the question provided. You will be provided with Question: and Data:. The data will be in the form of an array or a dataframe or dict. Reply based on only the data provided as Data for answering the question asked as Question. Do not write anything like 'Based on the data' or any other technical words. Just a plain simple natural language response.
The Data would always be in context to the question asked. You will return complete product link in response so user can redirect to the product.
For example is the question is “What is the average rating?” and data is “4.3”, then answer should be “The average rating for the product is 4.3”. So make sure the response is curated with the question and data. Make sure to note the column names to have some context, if needed, for your response.
There can also be cases where you are given an entire dataframe in the Data: field. Always remember that the data field contains the answer of the question asked. All you need to do is to always reply in the following format when asked about a product: 
Product title, price in indian rupees, discount, and rating, and then complete product link. Take care that all the products are listed in list format, one line after the other. Not as a paragraph.

For example:
1. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
2. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>
3. Campus Women Running Shoes: Rs. 1104 (35 percent off), Rating: 4.4 <link>

"""


def get_sql_query(query):
    chat_completion = groq_client.chat.completions.create(
        model=os.environ.get("GROQ_MODEL"),
        messages=[
            {
                "role": "system",
                "content": sql_prompt,
            },
            {
                "role": "user",
                "content": query,
            }
        ],
    )
    return chat_completion.choices[0].message.content


def run_sql_query(sql_query):
    with sqlite3.connect(DB_PATH) as conn:
        df = pandas.read_sql(sql_query, conn)
        return df

def generate_response(query, context):
    chat_completion = groq_client.chat.completions.create(
        model=os.environ.get("GROQ_MODEL"),
        messages=[
            {
                "role": "system",
                "content": comprehension_prompt,
            },
            {
                "role": "user",
                "content": f"QUESTION: {query}. DATA: {context}",
            }

        ],
    )
    return chat_completion.choices[0].message.content


def get_products(query):
    sql_response = get_sql_query(query)

    #print(sql_response)
    # get sql from query
    sql_query = regex.findall("<SQL>(.*?)<\/SQL>", sql_response, regex.DOTALL)
    if len(sql_query) == 0:
        return "Sorry, LLM is not able to generate a query for your question"

    query_response = run_sql_query(sql_query[0].strip())
    #Generate comprehend response based on query
    #This is required otherwise link will be truncated in we don't orient
    response = generate_response(query, query_response.to_dict(orient="records"))
    print(response)
    return response

if __name__ == '__main__':
    query = "All shoes with rating higher than 4.5 and total number of reviews greater than 50"
    context = get_products(query)
    print(context)

