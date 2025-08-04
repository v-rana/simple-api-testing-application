import streamlit as st
from swagger_ingest import parse_swagger
from vector_store import ingest_documents
import tempfile
import requests
import os

def save_uploaded_file(uploaded_file, suffix):
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        tmp_file.write(uploaded_file.read())
        return tmp_file.name

def download_swagger(swagger_url):
    response = requests.get(swagger_url)
    response.raise_for_status()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp_file:
        tmp_file.write(response.content)
        return tmp_file.name

def read_context_file(context_path):
    with open(context_path, 'r', encoding='utf-8') as f:
        return f.read()

def ingest_swagger_and_context(swagger_path, context_path=None):
    docs = parse_swagger(swagger_path)
    for doc in docs:
        doc['source'] = 'swagger'
    all_docs = docs
    if context_path:
        context_text = read_context_file(context_path)
        context_doc = {'id': 'context', 'text': context_text, 'metadata': {}, 'source': 'context'}
        all_docs.append(context_doc)
    ingest_documents(all_docs)


def ingest_to_vector_db():
    st.header("Ingest Swagger/Context to Vector DB")
    uploaded_file = st.file_uploader("Upload Swagger/OpenAPI JSON file", type=["json"]) 
    swagger_url = st.text_input("Or enter Swagger/OpenAPI JSON URL:")
    context_file = st.file_uploader("Upload Additional Context File (optional)", type=["txt", "md"]) 

    swagger_path = None
    context_path = None

    if uploaded_file:
        swagger_path = save_uploaded_file(uploaded_file, ".json")
        st.success("Swagger file uploaded!")
    elif swagger_url:
        try:
            swagger_path = download_swagger(swagger_url)
            st.success("Swagger file downloaded from URL!")
        except Exception as e:
            st.error(f"Failed to download Swagger JSON: {e}")

    if context_file:
        context_path = save_uploaded_file(context_file, ".txt")
        st.success("Context file uploaded!")

    if swagger_path:
        if st.button("Ingest Swagger to Vector DB"):
            try:
                with st.spinner("Parsing and ingesting Swagger file..."):
                    ingest_swagger_and_context(swagger_path, context_path)
                st.success("Swagger and context ingested into vector DB!")
                st.session_state['swagger_ingested'] = True
            except Exception as e:
                st.error(f"Error during ingestion: {e}")

if __name__ == "__main__":
    ingest_to_vector_db() 