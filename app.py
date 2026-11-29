import streamlit as st
import pandas as pd
import plotly.express as px

from predictor import predict_budget, TEXT_COLS

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="EDUCLASS AI | School Budget Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# NAVY & WHITE DESIGN SYSTEM
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --navy: #17365D;
        --navy-dark: #102744;
        --blue: #2F65A7;
        --pale-blue: #EAF1F9;
        --page: #F5F7FB;
        --border: #E1E8F0;
        --muted: #65758B;
        --white: #FFFFFF;
    }

    .stApp {
        background: var(--page);
        color: #1D2B3A;
    }

    [data-testid="stHeader"] {
        background: rgba(245, 247, 251, 0.92);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    h1, h2, h3 {
        color: var(--navy-dark) !important;
        letter-spacing: -0.02em;
    }

    p, label, .stMarkdown {
        color: #34445A;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102744 0%, #17365D 100%);
        border-right: 1px solid #243F60;
    }

    [data-testid="stSidebar"] * {
        color: #F7FAFE !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: rgba(255,255,255,0.055);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 0.55rem 0.7rem;
        margin-bottom: 0.35rem;
        transition: 0.15s ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,0.13);
    }

    [data-testid="stMetric"] {
        background: var(--white);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 18px 20px;
        box-shadow: 0 3px 12px rgba(22, 48, 79, 0.045);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: var(--navy-dark) !important;
        font-weight: 750;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        background: var(--navy);
        color: white;
        border: 1px solid var(--navy);
        border-radius: 9px;
        min-height: 2.65rem;
        font-weight: 650;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background: var(--blue);
        color: white;
        border-color: var(--blue);
    }

    [data-testid="stFileUploader"] {
        background: white;
        border: 1px dashed #AABBD0;
        border-radius: 13px;
        padding: 0.7rem;
    }

    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }

    .hero {
        background: linear-gradient(115deg, #102744 0%, #214D7C 100%);
        border-radius: 18px;
        padding: 2rem 2.1rem;
        color: white;
        margin-bottom: 1.3rem;
        box-shadow: 0 8px 24px rgba(16, 39, 68, 0.13);
    }

    .hero h1 {
        color: white !important;
        font-size: 2.15rem;
        margin: 0 0 0.55rem 0;
    }

    .hero p {
        color: #E4EDF7 !important;
        margin: 0;
        font-size: 1rem;
        max-width: 850px;
    }

    .eyebrow {
        color: #C7D9ED;
        font-size: 0.72rem;
        letter-spacing: 0.13em;
        font-weight: 750;
        text-transform: uppercase;
        margin-bottom: 0.65rem;
    }

    .section-kicker {
        color: var(--blue);
        text-transform: uppercase;
        letter-spacing: 0.11em;
        font-size: 0.72rem;
        font-weight: 750;
        margin-bottom: 0.25rem;
    }

    .info-panel {
        background: white;
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1rem 1.1rem;
    }

    .small-muted {
        color: var(--muted);
        font-size: 0.88rem;
    }

    div[data-testid="stExpander"] {
        background: white;
        border: 1px solid var(--border);
        border-radius: 12px;
    }

    hr {
        border-color: var(--border);
    }

    @media (max-width: 700px) {
        .block-container {
            padding-top: 1rem;
        }
        .hero {
            padding: 1.35rem;
        }
        .hero h1 {
            font-size: 1.65rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 0.6rem 0 1.2rem 0;">
            <div style="font-size:2rem; line-height:1.2;">🎓</div>
            <div style="font-size:1.35rem; font-weight:800; letter-spacing:-0.03em;">
                EDUCLASS AI
            </div>
            <div style="font-size:0.76rem; color:#D4E1EF;">
                SCHOOL BUDGET INTELLIGENCE
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div style='font-size:0.68rem;letter-spacing:.14em;"
        "font-weight:800;color:#B9CBE0;margin:0 0 .6rem .2rem;'>WORKSPACE</div>",
        unsafe_allow_html=True,
    )

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Single Classification",
            "Bulk Upload",
            "Human Review",
            "Model Performance",
            "About Project",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")

    st.markdown(
        """
        <div style="background:rgba(255,255,255,.09);border:1px solid
        rgba(255,255,255,.13);border-radius:12px;padding:.8rem;">
            <div style="font-weight:700;font-size:.88rem;">● AI Engine</div>
            <div style="font-size:.76rem;color:#D4E1EF;">Connected · 9 classification targets</div>
        </div>
        <div style="padding:.9rem .2rem 0 .2rem;font-size:.72rem;color:#C4D4E5;">
            Group 17 · EDUCLASS AI
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------
if "results" not in st.session_state:
    st.session_state.results = pd.DataFrame()

if "reviews" not in st.session_state:
    st.session_state.reviews = []

# ---------------------------------------------------------
# REUSABLE DISPLAY HELPERS
# ---------------------------------------------------------
def page_header(title, subtitle, eyebrow="EDUCLASS AI WORKSPACE"):
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def prediction_table(result):
    rows = []

    for category, details in result["predictions"].items():
        rows.append(
            {
                "Category": category,
                "Predicted label": details["prediction"],
                "Confidence": f'{details["confidence"]:.1%}',
            }
        )

    return pd.DataFrame(rows)


# ---------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------
if page == "Dashboard":

    page_header(
        "School Budget Intelligence",
        "Classify budget line items, monitor prediction confidence, "
        "and route uncertain records for human verification.",
        "OVERVIEW",
    )

    df = st.session_state.results
    total = len(df)

    approved = (
        int((df["Status"] == "Auto Approved").sum())
        if total and "Status" in df.columns else 0
    )

    review = (
        int((df["Status"] == "Human Review").sum())
        if total and "Status" in df.columns else 0
    )

    errors = (
        int((df["Status"] == "Prediction Error").sum())
        if total and "Status" in df.columns else 0
    )

    st.markdown(
        '<div class="section-kicker">LIVE WORKSPACE SUMMARY</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Records classified", f"{total:,}")
    c2.metric("Auto approved", f"{approved:,}")
    c3.metric("Needs human review", f"{review:,}")
    c4.metric("Prediction errors", f"{errors:,}")

    st.markdown("")

    left, right = st.columns([1.35, 1])

    with left:

        st.subheader("Classification activity")

        if total:

            chart = pd.DataFrame(
                {
                    "Status": [
                        "Auto Approved",
                        "Human Review",
                        "Prediction Error",
                    ],
                    "Count": [approved, review, errors],
                }
            )

            chart = chart[chart["Count"] > 0]

            fig = px.pie(
                chart,
                names="Status",
                values="Count",
                hole=0.62,
                color="Status",
                color_discrete_map={
                    "Auto Approved": "#2F65A7",
                    "Human Review": "#E4A63B",
                    "Prediction Error": "#C65B62",
                },
            )

            fig.update_layout(
                margin=dict(t=15, b=15, l=10, r=10),
                legend_title_text="Decision",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.markdown(
                '<div class="info-panel"><b>No classification data yet</b>'
                '<p class="small-muted">Run a single prediction or upload a CSV to populate your dashboard.</p></div>',
                unsafe_allow_html=True,
            )

    with right:

        st.subheader("How the workflow works")

        st.markdown(
            """
            <div class="info-panel">
                <p><b style="color:#17365D;">01 · Input</b><br>
                <span class="small-muted">Enter one budget line or upload a CSV file.</span></p>
                <hr>
                <p><b style="color:#17365D;">02 · AI classification</b><br>
                <span class="small-muted">Nine trained models predict standardized categories.</span></p>
                <hr>
                <p><b style="color:#17365D;">03 · Confidence check</b><br>
                <span class="small-muted">The current 60% rule identifies uncertain records.</span></p>
                <hr>
                <p><b style="color:#17365D;">04 · Human verification</b><br>
                <span class="small-muted">Low-confidence entries are sent to the review queue.</span></p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if total:

        st.subheader("Recent classifications")

        st.dataframe(
            df.tail(10),
            use_container_width=True,
            hide_index=True,
        )
        # ---------------------------------------------------------
# SINGLE CLASSIFICATION
# ---------------------------------------------------------
elif page == "Single Classification":

    page_header(
        "Single Record Classification",
        "Enter the available budget-line descriptions to generate predictions "
        "across the nine standardized categories.",
        "AI CLASSIFICATION",
    )

    with st.form("single_form"):

        st.markdown("#### Budget line information")

        st.caption(
            "Fill in the fields you have. "
            "Unavailable descriptions can be left blank."
        )

        record = {}

        left, right = st.columns(2)

        for i, col in enumerate(TEXT_COLS):

            with (left if i % 2 == 0 else right):

                record[col] = st.text_input(
                    col.replace("_", " "),
                    placeholder="Enter description...",
                )

        submitted = st.form_submit_button(
            "✦  Classify budget line",
            use_container_width=True,
        )

    if submitted:

        try:

            result = predict_budget(record)

            st.markdown("---")
            st.subheader("Prediction summary")

            a, b = st.columns(2)

            a.metric(
                "Overall confidence",
                f'{result["overall_confidence"]:.1%}',
            )

            b.metric(
                "Decision",
                result["status"],
            )

            if result["status"] == "Human Review":

                st.warning(
                    "This entry requires human verification before approval."
                )

                st.session_state.reviews.append(
                    {"Input": record, "Result": result}
                )

            else:

                st.success(
                    "This entry passed the current confidence rule."
                )

            st.subheader("Predicted categories")

            st.dataframe(
                prediction_table(result),
                use_container_width=True,
                hide_index=True,
            )

        except Exception as e:

            st.error(f"Prediction error: {e}")


# ---------------------------------------------------------
# BULK UPLOAD
# ---------------------------------------------------------
elif page == "Bulk Upload":

    page_header(
        "Bulk Classification",
        "Process multiple school budget records in one workflow and download "
        "the resulting classifications as a CSV file.",
        "BATCH PROCESSING",
    )

    st.markdown(
        """
        <div class="info-panel">
            <b style="color:#17365D;">Upload requirements</b>
            <p class="small-muted">Upload a CSV file containing the nine text input columns.
            Files are limited to 5,000 records in this version. Missing input columns
            are treated as blank descriptions.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    uploaded = st.file_uploader(
        "Choose a CSV file",
        type=["csv"],
    )

    if uploaded:

        try:

            df = pd.read_csv(uploaded)

            st.subheader("Dataset preview")

            st.caption(
                f"{len(df):,} records · {len(df.columns)} columns"
            )

            st.dataframe(
                df.head(8),
                use_container_width=True,
                hide_index=True,
            )

            missing = [
                col for col in TEXT_COLS
                if col not in df.columns
            ]

            if missing:

                st.warning(
                    "These expected input columns are missing and will be treated as blank: "
                    + ", ".join(missing)
                )

            if len(df) == 0:

                st.error("The uploaded CSV contains no records.")

            elif len(df) > 5000:

                st.error(
                    "For this version, upload at most 5,000 rows."
                )

            elif st.button(
                "▶  Classify all records",
                use_container_width=True,
            ):

                output = []

                progress = st.progress(0)
                status_text = st.empty()

                for i, (_, row) in enumerate(df.iterrows()):

                    record = {
                        col: (
                            ""
                            if pd.isna(row.get(col, ""))
                            else str(row.get(col, ""))
                        )
                        for col in TEXT_COLS
                    }

                    try:

                        result = predict_budget(record)

                        entry = {
                            "Overall Confidence": round(
                                result["overall_confidence"] * 100,
                                2,
                            ),
                            "Status": result["status"],
                        }

                        for category, details in result["predictions"].items():

                            entry[category] = details["prediction"]

                            entry[f"{category}_Confidence"] = round(
                                details["confidence"] * 100,
                                2,
                            )

                        output.append(entry)

                        if result["status"] == "Human Review":

                            st.session_state.reviews.append(
                                {
                                    "Input": record,
                                    "Result": result,
                                }
                            )

                    except Exception as e:

                        output.append(
                            {
                                "Status": "Prediction Error",
                                "Error": str(e),
                            }
                        )

                    progress.progress(
                        (i + 1) / len(df)
                    )

                    status_text.write(
                        f"Processed {i + 1:,} of {len(df):,} records"
                    )

                result_df = pd.DataFrame(output)

                st.session_state.results = result_df

                st.success("Classification completed.")

                st.subheader("Classification results")

                st.dataframe(
                    result_df,
                    use_container_width=True,
                    hide_index=True,
                )

                st.download_button(
                    "⬇  Download classification results",
                    result_df.to_csv(index=False),
                    file_name="EDUCLASS_AI_Results.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
                # ---------------------------------------------------------
# HUMAN REVIEW
# ---------------------------------------------------------
        except Exception as e:
            st.error(f"Unable to read this CSV file: {e}")
elif page == "Human Review":

    page_header(
        "Human Review Queue",
        "Inspect records that fell below the current confidence threshold "
        "before accepting their predicted classifications.",
        "HUMAN-IN-THE-LOOP",
    )

    pending = len(st.session_state.reviews)

    st.metric(
        "Records awaiting review in this session",
        f"{pending:,}",
    )

    if not st.session_state.reviews:

        st.success(
            "There are no entries currently waiting for review."
        )

    else:

        st.info(
            "This version records that an item was reviewed, but does not yet "
            "store corrected labels or retrain the models."
        )

        for i, item in enumerate(st.session_state.reviews):

            result = item["Result"]

            with st.expander(
                f"Review entry {i + 1} · Confidence "
                f"{result['overall_confidence']:.1%}"
            ):

                st.markdown("**Original input**")

                st.json(item["Input"])

                st.markdown("**AI predictions**")

                st.dataframe(
                    prediction_table(result),
                    use_container_width=True,
                    hide_index=True,
                )

                st.caption(
                    "Verify the AI suggestions against the original budget description."
                )

                if st.button(
                    "Mark as reviewed",
                    key=f"review_{i}",
                ):

                    st.session_state.reviews.pop(i)

                    st.rerun()


# ---------------------------------------------------------
# MODEL PERFORMANCE
# ---------------------------------------------------------
elif page == "Model Performance":

    page_header(
        "Model Performance",
        "Review the previously recorded macro F1 scores for each "
        "classification target.",
        "MODEL ANALYTICS",
    )

    metrics = pd.DataFrame(
        {
            "Category": [
                "Function",
                "Use",
                "Sharing",
                "Reporting",
                "Student_Type",
                "Position_Type",
                "Object_Type",
                "Pre_K",
                "Operating_Status",
            ],

            "Macro F1": [
                0.798970,
                0.817738,
                0.929856,
                0.959738,
                0.820837,
                0.927288,
                0.945578,
                0.932365,
                0.780309,
            ],
        }
    )

    avg_f1 = metrics["Macro F1"].mean()

    best = metrics.loc[
        metrics["Macro F1"].idxmax()
    ]

    lowest = metrics.loc[
        metrics["Macro F1"].idxmin()
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average macro F1",
        f"{avg_f1:.2%}",
    )

    c2.metric(
        "Highest category",
        str(best["Category"]),
        f'{best["Macro F1"]:.2%}',
    )

    c3.metric(
        "Lowest category",
        str(lowest["Category"]),
        f'{lowest["Macro F1"]:.2%}',
    )

    st.subheader("Macro F1 by classification target")

    sorted_metrics = metrics.sort_values(
        "Macro F1",
        ascending=True,
    )

    fig = px.bar(
        sorted_metrics,
        x="Macro F1",
        y="Category",
        orientation="h",
        range_x=[0, 1],
        text=sorted_metrics["Macro F1"].map(
            lambda x: f"{x:.1%}"
        ),
        color_discrete_sequence=["#2F65A7"],
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
    )

    fig.update_layout(
        xaxis_title="Macro F1",
        yaxis_title="",
        margin=dict(
            l=10,
            r=45,
            t=20,
            b=20,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    display_metrics = metrics.copy()

    display_metrics["Macro F1"] = (
        display_metrics["Macro F1"].map(
            lambda x: f"{x:.2%}"
        )
    )

    st.dataframe(
        display_metrics,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "These are the previously recorded validation metrics from the training "
        "notebook. They are not recalculated live by this application."
    )


# ---------------------------------------------------------
# ABOUT PROJECT
# ---------------------------------------------------------
elif page == "About Project":

    page_header(
        "About EDUCLASS AI",
        "Intelligent budget classification. Transparent decisions. "
        "Human-assisted accuracy.",
        "PROJECT INFORMATION",
    )

    st.markdown(
        """
        EDUCLASS AI is a machine-learning-based system designed to classify
        free-text school budget line items into standardized financial categories.

        The system uses nine trained Logistic Regression classifiers with
        TF-IDF text vectorization. Its objective is to reduce manual
        classification work, improve consistency, and identify uncertain
        predictions for human review.
        """
    )

    st.subheader("How the system works")

    a, b, c = st.columns(3)

    with a:

        st.markdown(
            '<div class="info-panel"><h3>01 · Understand</h3>'
            '<p class="small-muted">Read and combine the available budget descriptions.</p></div>',
            unsafe_allow_html=True,
        )

    with b:

        st.markdown(
            '<div class="info-panel"><h3>02 · Classify</h3>'
            '<p class="small-muted">Generate predictions across nine target categories.</p></div>',
            unsafe_allow_html=True,
        )

    with c:

        st.markdown(
            '<div class="info-panel"><h3>03 · Escalate</h3>'
            '<p class="small-muted">Route low-confidence predictions for human verification.</p></div>',
            unsafe_allow_html=True,
        )

    st.subheader("Technology stack")

    tech = [
        "Python",
        "Streamlit",
        "Pandas",
        "Scikit-learn",
        "TF-IDF",
        "Logistic Regression",
        "Plotly",
    ]

    st.write(" · ".join(tech))

    st.subheader("Project team")

    st.markdown(
        """
        **Group 17**

        Karanbir Kaur · Hita Khera
        """
    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")

st.markdown(
    """
    <div style="text-align:center;color:#7B899A;font-size:.76rem;padding:.2rem 0;">
        EDUCLASS AI · School Budget Classification · Group 17
    </div>
    """,
    unsafe_allow_html=True,
)
