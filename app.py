
import streamlit as st
import pandas as pd
import plotly.express as px

from predictor import predict_budget, TEXT_COLS

st.set_page_config(
    page_title="EDUCLASS AI",
    page_icon="🎓",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.block-container {
    padding-top: 2rem;
}
h1, h2, h3 {
    color: #142b4a;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e4e9f2;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------

st.sidebar.title("🎓 EDUCLASS AI")
st.sidebar.caption("Intelligent School Budget Classification")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Single Classification",
        "Bulk Upload",
        "Human Review",
        "Model Performance",
        "About Project"
    ]
)

st.sidebar.divider()
st.sidebar.success("AI Engine Connected")

# ---------------- SESSION DATA ----------------

if "results" not in st.session_state:
    st.session_state.results = pd.DataFrame()

if "reviews" not in st.session_state:
    st.session_state.reviews = []

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("EDUCLASS AI Dashboard")
    st.write(
        "AI-powered classification of school budget "
        "line items with confidence-based escalation."
    )

    df = st.session_state.results

    total = len(df)

    approved = (
        int((df["Status"] == "Auto Approved").sum())
        if total else 0
    )

    review = (
        int((df["Status"] == "Human Review").sum())
        if total else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Classified", total)
    c2.metric("Auto Approved", approved)
    c3.metric("Needs Review", review)

    st.subheader("Classification Overview")

    if total:
        chart = pd.DataFrame({
            "Status": ["Auto Approved", "Human Review"],
            "Count": [approved, review]
        })

        fig = px.pie(
            chart,
            names="Status",
            values="Count",
            hole=0.55,
            title="Prediction Status Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Recent Classifications")
        st.dataframe(df.tail(10), use_container_width=True)

    else:
        st.info(
            "No records classified yet. "
            "Start with Single Classification or Bulk Upload."
        )

# ---------------- SINGLE CLASSIFICATION ----------------

elif page == "Single Classification":

    st.title("Budget Classification")
    st.write("Enter the details of a school budget line item.")

    with st.form("single_form"):

        record = {}

        left, right = st.columns(2)

        for i, col in enumerate(TEXT_COLS):
            with (left if i % 2 == 0 else right):
                record[col] = st.text_input(
                    col.replace("_", " "),
                    placeholder="Enter description..."
                )

        submitted = st.form_submit_button(
            "Classify Budget",
            use_container_width=True
        )

    if submitted:

        try:
            result = predict_budget(record)

            st.subheader("AI Prediction Results")

            a, b = st.columns(2)

            a.metric(
                "Overall Confidence",
                f"{result['overall_confidence']:.1%}"
            )

            b.metric("Decision", result["status"])

            if result["status"] == "Human Review":
                st.warning("This entry requires human verification.")
            else:
                st.success("This entry passed the initial confidence rule.")

            rows = []

            for category, details in result["predictions"].items():

                rows.append({
                    "Category": category,
                    "Prediction": details["prediction"],
                    "Confidence": round(
                        details["confidence"] * 100, 2
                    )
                })

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True
            )

            if result["status"] == "Human Review":
                st.session_state.reviews.append({
                    "Input": record,
                    "Result": result
                })

        except Exception as e:
            st.error(f"Prediction error: {e}")

# ---------------- BULK UPLOAD ----------------

elif page == "Bulk Upload":

    st.title("Bulk Budget Classification")

    st.write(
        "Upload a CSV containing school budget descriptions."
    )

    uploaded = st.file_uploader(
        "Upload CSV",
        type=["csv"]
    )

    if uploaded:

        df = pd.read_csv(uploaded)

        st.write("Preview of uploaded data")
        st.dataframe(df.head(), use_container_width=True)

        if st.button("Classify All Records"):

            if len(df) > 5000:
                st.error("For this first version, upload at most 5,000 rows.")
            else:
                output = []

                progress = st.progress(0)
                status_text = st.empty()

                for i, (_, row) in enumerate(df.iterrows()):

                    record = {
                        col: row.get(col, "")
                        for col in TEXT_COLS
                    }

                    try:
                        result = predict_budget(record)

                        entry = {
                            "Overall Confidence": round(
                                result["overall_confidence"] * 100, 2
                            ),
                            "Status": result["status"]
                        }

                        for category, details in result["predictions"].items():
                            entry[category] = details["prediction"]
                            entry[f"{category}_Confidence"] = round(
                                details["confidence"] * 100, 2
                            )

                        output.append(entry)

                        if result["status"] == "Human Review":
                            st.session_state.reviews.append({
                                "Input": record,
                                "Result": result
                            })

                    except Exception as e:
                        output.append({
                            "Status": "Prediction Error",
                            "Error": str(e)
                        })

                    progress.progress((i + 1) / len(df))
                    status_text.write(
                        f"Processed {i + 1} of {len(df)} records"
                    )

                result_df = pd.DataFrame(output)

                st.session_state.results = result_df

                st.success("Classification completed!")

                st.dataframe(
                    result_df,
                    use_container_width=True
                )

                st.download_button(
                    "Download Classification Results",
                    result_df.to_csv(index=False),
                    file_name="EDUCLASS_AI_Results.csv",
                    mime="text/csv"
                )

# ---------------- HUMAN REVIEW ----------------

elif page == "Human Review":

    st.title("Human Review Queue")

    st.write(
        "Entries with low model confidence are sent here "
        "for manual verification."
    )

    if not st.session_state.reviews:

        st.success("No entries currently waiting for review.")

    else:

        for i, item in enumerate(st.session_state.reviews):

            with st.expander(f"Review Entry {i + 1}"):

                st.write("Original Input")
                st.json(item["Input"])

                st.write("AI Predictions")

                for category, details in item["Result"]["predictions"].items():

                    st.write(
                        f"**{category}:** "
                        f"{details['prediction']} "
                        f"({details['confidence']:.1%})"
                    )

                st.caption(
                    "Verify the AI suggestions against the original "
                    "budget description before approving."
                )

                if st.button("Mark Reviewed", key=f"review_{i}"):

                    st.session_state.reviews.pop(i)
                    st.rerun()

# ---------------- MODEL PERFORMANCE ----------------

elif page == "Model Performance":

    st.title("Model Performance Analytics")

    st.write(
        "Validation macro F1 scores from the training notebook."
    )

    metrics = pd.DataFrame({
        "Category": [
            "Function", "Use", "Sharing", "Reporting",
            "Student_Type", "Position_Type", "Object_Type",
            "Pre_K", "Operating_Status"
        ],
        "Macro F1": [
            0.798970, 0.817738, 0.929856,
            0.959738, 0.820837, 0.927288,
            0.945578, 0.932365, 0.780309
        ]
    })

    st.metric(
        "Average Macro F1",
        f"{metrics['Macro F1'].mean():.2%}"
    )

    fig = px.bar(
        metrics,
        x="Category",
        y="Macro F1",
        title="Validation Macro F1 by Category",
        range_y=[0, 1],
        text_auto=".2%"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(metrics, use_container_width=True)

    st.caption(
        "These are the previously recorded validation metrics, "
        "not newly calculated live metrics."
    )

# ---------------- ABOUT ----------------

elif page == "About Project":

    st.title("About EDUCLASS AI")

    st.subheader(
        "Intelligent Budget Classification. "
        "Transparent Decisions. Human-Assisted Accuracy."
    )

    st.write("""
    EDUCLASS AI is a machine-learning-based system designed
    to classify free-text school budget line items into
    standardized financial categories.

    The system uses nine trained Logistic Regression
    classifiers with TF-IDF text vectorization.

    Its objective is to reduce manual classification work,
    improve consistency and identify uncertain predictions
    for human review.
    """)

    st.subheader("Technology Stack")

    st.write("""
    - Python
    - Streamlit
    - Pandas
    - Scikit-learn
    - TF-IDF
    - Logistic Regression
    - Plotly
    """)

    st.subheader("Project Team")
    st.write("Group 17")
    st.write("Karanbir Kaur and Hita Khera")
