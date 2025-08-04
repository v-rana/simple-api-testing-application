import streamlit as st
from vector_store import query_endpoint
from test_case_generator import generate_test_cases
import pandas as pd

def get_test_cases_for_endpoint(endpoint):
    # query_endpoint returns a list of docs most similar to the endpoint string
    endpoint_docs = query_endpoint(endpoint)
    # generate_test_cases expects a list of docs
    test_cases = generate_test_cases(endpoint_docs)
    return test_cases

def generate_test_cases_workflow():
    st.header("Generate Test Cases")
    if not st.session_state.get('swagger_ingested', False):
        st.warning("Please ingest Swagger/context data first using the ingestion workflow.")
        return
    endpoint = st.text_input("Enter endpoint path (e.g. /users) or leave blank for all:")
    if st.button("Generate Test Cases"):
        with st.spinner("Generating test cases..."):
            test_cases = get_test_cases_for_endpoint(endpoint)
        st.subheader("Generated Test Cases:")
        if isinstance(test_cases, list) and test_cases:
            df = pd.DataFrame(test_cases)
            st.dataframe(df)
        else:
            st.info("No test cases generated.")
        st.session_state['test_cases'] = test_cases

if __name__ == "__main__":
    generate_test_cases_workflow() 