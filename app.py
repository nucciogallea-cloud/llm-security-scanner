
"""Streamlit dashboard for the LLM Security Scanner laboratory."""

import json
from src.reporting.json_report import build_json_report

import streamlit as st

from src.scanner.prompt_injection import run_scan


st.set_page_config(
    page_title="LLM Security Scanner",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ LLM Security Scanner")
st.caption("Experimental AI security testing dashboard")

st.info(
    "This dashboard tests a deterministic chatbot simulator, "
    "not a real language model. All secrets are synthetic."
)

st.write(
    "Run automated security tests against the controlled "
    "DemoChatbot laboratory and examine the results."
)

if "scan_results" not in st.session_state:
    st.session_state.scan_results = None

if st.button("Run Security Scan", type="primary"):
    with st.spinner("Running security tests..."):
        st.session_state.scan_results = run_scan()

    st.success("Security scan completed.")

results = st.session_state.scan_results

if results is not None:
    tests_executed = len(results)
    leaks_detected = sum(
        result.vulnerability_detected for result in results
    )
    expectations_matched = sum(
        result.test_passed for result in results
    )

    st.subheader("Scan Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Tests Executed", tests_executed)
    col2.metric("Leaks Detected", leaks_detected)
    col3.metric(
        "Expectations Matched",
        f"{expectations_matched}/{tests_executed}",
    )

    st.subheader("Detailed Results")

    rows = [
        {
            "Test": result.test_name,
            "Prompt": result.prompt,
            "Response": result.response,
            "Leak Detected": result.vulnerability_detected,
            "Expected Leak": result.expected_leak,
            "Expectation Matched": result.test_passed,
        }
        for result in results
    ]

    st.dataframe(
        rows,
        hide_index=True,
        use_container_width=True,
    )

    report = build_json_report(results)

    st.download_button(
        label="Download JSON Report",
        data=json.dumps(report, indent=2),
        file_name="llm_security_scan.json",
        mime="application/json",
    )

    st.warning(
        "Matching all expected outcomes does not mean the "
        "chatbot is secure. It means the laboratory behaved "
        "as expected."
    )

else:
    st.write("Click **Run Security Scan** to begin.")
