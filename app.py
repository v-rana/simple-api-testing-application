import streamlit as st
from workflows.ingest_to_vector_db import ingest_to_vector_db
from workflows.generate_test_cases import generate_test_cases_workflow
from workflows.execute_testcase import execute_multiple_test_cases_with_mcp
from workflows.generate_test_report import generate_test_report
import os
import asyncio
import pandas as pd


st.title("Swagger Test Case Automation Suite")

activity = st.sidebar.radio(
    "Choose Activity",
    (
        "1. Ingest Swagger/Context to Vector DB",
        "2. Generate Test Cases",
        "3. Execute Test Cases",
        "4. Generate Test Report"
    )
)

if activity == "1. Ingest Swagger/Context to Vector DB":
    ingest_to_vector_db()
elif activity == "2. Generate Test Cases":
    generate_test_cases_workflow()
elif activity == "3. Execute Test Cases":
    st.header("2. Execute Test Cases (MCP)")
    test_cases = st.session_state.get('test_cases')
    if not test_cases:
        st.info("No test cases found. Please generate test cases first.")
    else:
        if st.button("Run Test Cases with MCP"):
            with st.spinner("Running test cases with MCP..."):
                results = asyncio.run(execute_multiple_test_cases_with_mcp(test_cases))
                st.session_state['test_results'] = results
            st.success("Test cases executed.")
            # Flatten results for DataFrame
            df = pd.DataFrame([
                {**r['test_case'], 'result': r['result']} for r in results
            ])
            st.dataframe(df)
elif activity == "4. Generate Test Report":
    generate_test_report() 