from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import streamlit as st
# Initialize LLM (adjust temperature/model as needed)
llm = ChatOpenAI(model="gpt-4o", temperature=0)

def generate_test_cases(endpoint_docs):
    """Generate structured test cases for given endpoint docs using an LLM."""
    if not endpoint_docs:
        return []

    if isinstance(endpoint_docs, list):
        endpoint_info = "\n---\n".join(doc['text'] if isinstance(doc, dict) else doc for doc in endpoint_docs)
    else:
        endpoint_info = endpoint_docs['text'] if isinstance(endpoint_docs, dict) else endpoint_docs

    prompt_template = PromptTemplate(
        input_variables=["endpoint_info"],
        template="""You are a QA engineer. Given the following API endpoint documentation, generate a structured list of REST API test cases in JSON format. Each test case should have:

- name: A short descriptive name
- method: HTTP method (GET, POST, etc.)
- endpoint: API path (e.g. /items/{{id}})
- payload: JSON object or null
- expected_status: Expected HTTP response status

API Documentation:
{endpoint_info}

Respond with ONLY valid JSON (no markdown, no explanations, no ```json blocks). Just raw JSON output like:
[
  {{
    "name": "Positive test - Get item",
    "method": "GET",
    "endpoint": "/items/123",
    "payload": null,
    "expected_status": 200
  }},
  ...
]
"""
    )

    chain = prompt_template | llm
    result = chain.invoke({"endpoint_info": endpoint_info})

    # Try to parse JSON response
    import json
    try:
        print(result.content)
        return json.loads(result.content)
    except Exception as e:
        st.error(f"Failed to parse test cases as JSON: {e}")
        return []


# def generate_test_cases(endpoint_docs):
#     """Generate test cases for given endpoint docs using an LLM."""
#     if not endpoint_docs:
#         return "No endpoint information found."

#     if isinstance(endpoint_docs, list):
#         endpoint_info = "\n---\n".join(doc['text'] if isinstance(doc, dict) else doc for doc in endpoint_docs)
#     else:
#         endpoint_info = endpoint_docs['text'] if isinstance(endpoint_docs, dict) else endpoint_docs

#     prompt_template = PromptTemplate(
#         input_variables=["endpoint_info"],
#         template="""You are a QA engineer. Given the following API endpoint documentation, generate a set of REST API test cases in markdown list format that cover:
# - Positive test cases
# - Negative test cases
# - Edge cases

# API Documentation:
# {endpoint_info}

# Test Cases:
# """
#     )

#     chain = prompt_template | llm
#     result = chain.invoke(input=endpoint_info)
#     return result.text()
