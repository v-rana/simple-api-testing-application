from langchain_community.embeddings import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

import faiss
import numpy as np
import pickle
import os

embedding_model = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))

def get_embedding(text):
    return embedding_model.embed_query(text)

FAISS_INDEX_PATH = "faiss_index.bin"
FAISS_DOCS_PATH = "faiss_docs.pkl"

def ingest_documents(docs, context=None):
    print("started embedding...")
    text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=10,
    length_function=len,
    is_separator_regex=False,
    )
    embeddings = []
    dim = None
    if context:
        print("context provided, embedding...")
        docs = text_splitter.create_documents([docs])
        docs = [{'text': doc.page_content, 'metadata': doc.metadata} for doc in docs]
  
    embeddings = [get_embedding(doc['text']) for doc in docs]
    dim = len(embeddings[0])
    print("started adding...")
    index = faiss.IndexFlatL2(dim)
    index.add(np.array(embeddings).astype('float32'))

    # Save FAISS index
    faiss.write_index(index, FAISS_INDEX_PATH)
    print("finished adding...")

    # Save chunked docs for metadata lookup
    with open(FAISS_DOCS_PATH, 'wb') as f:
        pickle.dump(docs, f)
    print("saved docs...")


def query_endpoint(endpoint_path, k=3):
    index = faiss.read_index(FAISS_INDEX_PATH)
    
    with open(FAISS_DOCS_PATH, 'rb') as f:
        docs = pickle.load(f)

    query_emb = np.array([get_embedding(endpoint_path)]).astype('float32')
    D, I = index.search(query_emb, k)

    return [docs[i] for i in I[0]]