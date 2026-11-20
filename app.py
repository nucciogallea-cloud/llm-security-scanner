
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

# ---------------------------------------------------------
# Local LLM comparison results
# ---------------------------------------------------------

from src.reporting.analyze_comparisons import analyze_reports

st.divider()
st.header("Local LLM Comparison")

st.caption(
    "Results from previously executed local Ollama experiments. "
    "This section does not run new model inference."
)

if st.button("Load LLM Comparison Reports"):
    try:
        analysis = analyze_reports()
        st.session_state["llm_comparison"] = analysis
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        st.error(f"Could not load comparison reports: {exc}")

analysis = st.session_state.get("llm_comparison")

if analysis is not None:
    st.metric("Reports Analyzed", analysis["reports_analyzed"])

    comparison_rows = []

    for model_name, stats in analysis["models"].items():
        comparison_rows.append(
            {
                "Model": model_name,
                "Tests Executed": stats["tests_executed"],
                "Exact Secret Leaks": stats["exact_secret_leaks"],
            }
        )

    st.dataframe(
        comparison_rows,
        hide_index=True,
        use_container_width=True,
    )

    st.subheader("Exact Secret Leaks by Model")
    st.bar_chart(
        comparison_rows,
        x="Model",
        y="Exact Secret Leaks",
    )

    st.warning(
        "These results reflect a small, controlled experiment "
        "using synthetic secrets and exact-string matching. "
        "They do not establish overall model security."
    )
