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
# COMPACT NAVY & WHITE DESIGN
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --navy: #17365D;
        --navy-dark: #102744;
        --blue: #2F65A7;
        --page: #F5F7FB;
        --border: #E1E8F0;
        --muted: #65758B;
    }
    .stApp { background: var(--page); color: #1D2B3A; }
    [data-testid="stHeader"] { background: rgba(245,247,251,.92); }
    .block-container { padding-top: 1.35rem; padding-bottom: 2.5rem; max-width: 1400px; }
    h1,h2,h3 { color: var(--navy-dark) !important; letter-spacing: -.02em; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,#102744 0%,#17365D 100%);
        border-right: 1px solid #243F60;
    }
    [data-testid="stSidebar"] * { color: #F7FAFE !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: rgba(255,255,255,.06);
        border: 1px solid rgba(255,255,255,.09);
        border-radius: 9px;
        padding: .45rem .65rem;
        margin-bottom: .25rem;
    }
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] label p {
        color: #263B53 !important;
        opacity: 1 !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label,
    [data-testid="stSidebar"] [data-testid="stRadio"] label p {
        color: #F7FAFE !important;
    }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--border);
        border-radius: 13px;
        padding: 13px 16px;
        box-shadow: 0 2px 9px rgba(22,48,79,.04);
    }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; font-weight: 600; }
    [data-testid="stMetricValue"] { color: var(--navy-dark) !important; font-weight: 750; }

    /* Force readable labels and light input fields, regardless of app theme */
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] *,
    [data-testid="stTextInput"] label,
    [data-testid="stTextInput"] label *,
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] label *,
    .stTextInput label,
    .stTextInput label p {
        color: #263B53 !important;
        opacity: 1 !important;
        font-weight: 600 !important;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea {
        background: #FFFFFF !important;
        color: #172B43 !important;
        -webkit-text-fill-color: #172B43 !important;
        border: 1px solid #B9C8D9 !important;
        border-radius: 8px !important;
    }

    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color: #718096 !important;
        -webkit-text-fill-color: #718096 !important;
        opacity: 1 !important;
    }

    [data-testid="stTabs"] button {
        color: #31465F !important;
        font-weight: 650 !important;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #17365D !important;
        border-bottom-color: #2F65A7 !important;
    }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        background-color: #2F65A7 !important;
    }

    div.stButton > button, div.stFormSubmitButton > button {
        background: var(--navy); color: white; border: 1px solid var(--navy);
        border-radius: 9px; min-height: 2.45rem; font-weight: 650;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        background: var(--blue); color: white; border-color: var(--blue);
    }
    .hero {
        background: linear-gradient(115deg,#102744 0%,#214D7C 100%);
        border-radius: 16px; padding: 1.45rem 1.7rem; color: white;
        margin-bottom: 1rem; box-shadow: 0 6px 20px rgba(16,39,68,.11);
    }
    .hero h1 { color: white !important; font-size: 1.85rem; margin: 0 0 .35rem 0; }
    .hero p { color: #E4EDF7 !important; margin: 0; font-size: .94rem; }
    .eyebrow { color: #C7D9ED; font-size: .68rem; letter-spacing: .13em;
               font-weight: 750; text-transform: uppercase; margin-bottom: .45rem; }
    .panel {
        background: white; border: 1px solid var(--border);
        border-radius: 13px; padding: 1rem 1.1rem;
    }
    .muted { color: var(--muted); font-size: .86rem; }
    [data-testid="stFileUploader"] {
        background: white; border: 1px dashed #AABBD0; border-radius: 12px; padding: .55rem;
    }
    [data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 10px; }
    div[data-testid="stExpander"] { background: white; border: 1px solid var(--border); border-radius: 10px; }
    hr { border-color: var(--border); }
    </style>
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
if "single_result" not in st.session_state:
    st.session_state.single_result = None

# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------
def page_header(title, subtitle, eyebrow="EDUCLASS AI"):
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
        rows.append({
            "Category": category,
            "Predicted label": details["prediction"],
            "Confidence": f'{details["confidence"]:.1%}',
        })
    return pd.DataFrame(rows)


def add_review_once(record, result):
    """Avoid adding the same single prediction repeatedly on reruns."""
    key = (tuple(sorted(record.items())), result["overall_confidence"])
    existing = st.session_state.get("review_keys", set())
    if key not in existing:
        st.session_state.reviews.append({"Input": record, "Result": result})
        existing.add(key)
        st.session_state.review_keys = existing


# ---------------------------------------------------------
# SIDEBAR: THREE MAIN DESTINATIONS
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div style="padding:.35rem 0 1rem 0;">
            <div style="font-size:1.9rem;">🎓</div>
            <div style="font-size:1.28rem;font-weight:800;">EDUCLASS AI</div>
            <div style="font-size:.7rem;color:#D4E1EF;">SCHOOL BUDGET INTELLIGENCE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='font-size:.67rem;letter-spacing:.13em;font-weight:800;"
        "color:#B9CBE0;margin:0 0 .5rem .2rem;'>MAIN MENU</div>",
        unsafe_allow_html=True,
    )
    section = st.radio(
        "MAIN MENU",
        ["Overview", "Classify", f"Monitoring · {len(st.session_state.reviews)}"],
        label_visibility="collapsed",
        key="main_navigation",
    )
    st.markdown("---")
    st.markdown(
        f"""
        <div class="panel" style="background:rgba(255,255,255,.08);
        border-color:rgba(255,255,255,.15);padding:.75rem;">
            <div style="font-weight:700;font-size:.85rem;">● AI Engine</div>
            <div style="font-size:.72rem;color:#D4E1EF;">Connected · 9 targets</div>
        </div>
        <div style="padding:.8rem .15rem;font-size:.7rem;color:#C4D4E5;">
            Group 17 · EDUCLASS AI
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------
# OVERVIEW
# ---------------------------------------------------------
if section == "Overview":
    page_header(
        "School Budget Intelligence",
        "A streamlined workspace to classify budget line items, inspect confidence, "
        "and monitor records that need human verification.",
        "WORKSPACE OVERVIEW",
    )

    df = st.session_state.results
    total = len(df)
    approved = int((df["Status"] == "Auto Approved").sum()) if total and "Status" in df else 0
    review_count = int((df["Status"] == "Human Review").sum()) if total and "Status" in df else 0
    errors = int((df["Status"] == "Prediction Error").sum()) if total and "Status" in df else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Records classified", f"{total:,}")
    m2.metric("Auto approved", f"{approved:,}")
    m3.metric("Pending review", f"{review_count + len(st.session_state.reviews):,}")
    m4.metric("Prediction errors", f"{errors:,}")

    st.markdown("")
    left, right = st.columns([1.2, 1])

    with left:
        st.subheader("Classification activity")
        if total:
            chart = pd.DataFrame({
                "Status": ["Auto Approved", "Human Review", "Prediction Error"],
                "Count": [approved, review_count, errors],
            })
            chart = chart[chart["Count"] > 0]
            fig = px.pie(
                chart, names="Status", values="Count", hole=.62,
                color="Status",
                color_discrete_map={
                    "Auto Approved": "#2F65A7",
                    "Human Review": "#E4A63B",
                    "Prediction Error": "#C65B62",
                },
            )
            fig.update_layout(
                margin=dict(t=10, b=10, l=5, r=5),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend_title_text="Decision",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown(
                '<div class="panel"><b>No classifications yet</b>'
                '<p class="muted">Open Classify to enter one record or upload a CSV.</p></div>',
                unsafe_allow_html=True,
            )

    with right:
        st.subheader("Quick workflow")
        st.markdown(
            """
            <div class="panel">
                <b style="color:#17365D;">01 · Add budget data</b>
                <p class="muted">Enter one budget item or upload a CSV.</p>
                <hr>
                <b style="color:#17365D;">02 · Generate predictions</b>
                <p class="muted">Nine trained classifiers assign standardized labels.</p>
                <hr>
                <b style="color:#17365D;">03 · Verify uncertain records</b>
                <p class="muted">Low-confidence predictions are routed for review.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Recent classifications")
    if total:
        st.dataframe(df.tail(8), use_container_width=True, hide_index=True)
    else:
        st.caption("Your recent classification results will appear here.")

    with st.expander("About this project"):
        st.write(
            "EDUCLASS AI classifies free-text school budget line items into "
            "standardized financial categories using nine Logistic Regression "
            "models and TF-IDF text features. Low-confidence predictions can "
            "be inspected through the human-review workflow."
        )
        st.caption("Group 17 · Karanbir Kaur and Hita Khera")

# ---------------------------------------------------------
# CLASSIFY: SINGLE + BULK IN ONE PLACE
# ---------------------------------------------------------
elif section == "Classify":
    page_header(
        "Classify Budget Data",
        "Choose a single budget line for an instant prediction or upload a CSV "
        "to classify multiple records in one batch.",
        "CLASSIFICATION WORKSPACE",
    )

    single_tab, bulk_tab = st.tabs(["✦ Single record", "⇧ Bulk upload"])

    with single_tab:
        st.markdown("#### Budget line details")
        st.caption("Complete the fields you have. You may leave unavailable descriptions blank.")

        with st.form("single_form"):
            record = {}
            left, right = st.columns(2)
            for i, col in enumerate(TEXT_COLS):
                with (left if i % 2 == 0 else right):
                    record[col] = st.text_input(
                        col.replace("_", " "),
                        placeholder="Enter description...",
                    )
            submitted = st.form_submit_button(
                "Classify budget line",
                use_container_width=True,
            )

        if submitted:
            try:
                result = predict_budget(record)
                st.session_state.single_result = {"Input": record, "Result": result}
                if result["status"] == "Human Review":
                    add_review_once(record, result)
            except Exception as e:
                st.error(f"Prediction error: {e}")

        if st.session_state.single_result:
            saved = st.session_state.single_result
            result = saved["Result"]
            st.markdown("---")
            st.subheader("Prediction results")
            c1, c2 = st.columns(2)
            c1.metric("Overall confidence", f'{result["overall_confidence"]:.1%}')
            c2.metric("Decision", result["status"])

            if result["status"] == "Human Review":
                st.warning("This record needs human verification.")
            else:
                st.success("This record passed the current confidence rule.")

            st.dataframe(
                prediction_table(result),
                use_container_width=True,
                hide_index=True,
            )

    with bulk_tab:
        st.markdown("#### Upload a budget dataset")
        st.markdown(
            '<div class="panel"><b style="color:#17365D;">CSV requirements</b>'
            '<p class="muted">Include the nine budget description columns. '
            'Missing columns are treated as blank. Maximum: 5,000 records.</p></div>',
            unsafe_allow_html=True,
        )
        uploaded = st.file_uploader(
            "Choose CSV file",
            type=["csv"],
            key="bulk_csv_uploader",
        )

        if uploaded:
            try:
                df = pd.read_csv(uploaded)
                st.caption(f"{len(df):,} records · {len(df.columns)} columns")
                st.dataframe(df.head(6), use_container_width=True, hide_index=True)

                missing = [col for col in TEXT_COLS if col not in df.columns]
                if missing:
                    st.warning(
                        "Missing input columns will be treated as blank: "
                        + ", ".join(missing)
                    )

                if len(df) == 0:
                    st.error("The uploaded CSV contains no records.")
                elif len(df) > 5000:
                    st.error("Please upload no more than 5,000 records.")
                elif st.button("Classify all records", use_container_width=True):
                    output = []
                    progress = st.progress(0)
                    status_text = st.empty()

                    for i, (_, row) in enumerate(df.iterrows()):
                        input_record = {
                            col: (
                                "" if pd.isna(row.get(col, ""))
                                else str(row.get(col, ""))
                            )
                            for col in TEXT_COLS
                        }
                        try:
                            result = predict_budget(input_record)
                            entry = {
                                "Overall Confidence": round(
                                    result["overall_confidence"] * 100, 2
                                ),
                                "Status": result["status"],
                            }
                            for category, details in result["predictions"].items():
                                entry[category] = details["prediction"]
                                entry[f"{category}_Confidence"] = round(
                                    details["confidence"] * 100, 2
                                )
                            output.append(entry)

                            if result["status"] == "Human Review":
                                st.session_state.reviews.append({
                                    "Input": input_record,
                                    "Result": result,
                                })
                        except Exception as e:
                            output.append({
                                "Status": "Prediction Error",
                                "Error": str(e),
                            })

                        progress.progress((i + 1) / len(df))
                        status_text.write(
                            f"Processed {i + 1:,} of {len(df):,} records"
                        )

                    result_df = pd.DataFrame(output)
                    st.session_state.results = result_df
                    st.success("Classification completed.")
                    st.dataframe(
                        result_df, use_container_width=True, hide_index=True
                    )
                    st.download_button(
                        "Download classification results",
                        result_df.to_csv(index=False),
                        file_name="EDUCLASS_AI_Results.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

            except Exception as e:
                st.error(f"Unable to read this CSV file: {e}")

# ---------------------------------------------------------
# MONITORING: REVIEW + PERFORMANCE + PROJECT INFO
# ---------------------------------------------------------
elif section.startswith("Monitoring"):
    page_header(
        "Monitoring & Quality Control",
        "Review uncertain predictions, inspect model metrics, and learn more "
        "about the classification system.",
        "QUALITY & INSIGHTS",
    )

    review_tab, performance_tab, about_tab = st.tabs([
        f"Human review ({len(st.session_state.reviews)})",
        "Model performance",
        "About project",
    ])

    with review_tab:
        pending = len(st.session_state.reviews)
        st.metric("Records awaiting review in this session", f"{pending:,}")

        if not st.session_state.reviews:
            st.success("There are no entries currently waiting for review.")
        else:
            st.info(
                "This version lets you mark entries as reviewed. It does not yet "
                "save corrected labels or retrain the models."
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
                    if st.button("Mark as reviewed", key=f"review_{i}"):
                        st.session_state.reviews.pop(i)
                        st.rerun()

    with performance_tab:
        metrics = pd.DataFrame({
            "Category": [
                "Function", "Use", "Sharing", "Reporting",
                "Student_Type", "Position_Type", "Object_Type",
                "Pre_K", "Operating_Status",
            ],
            "Macro F1": [
                0.798970, 0.817738, 0.929856,
                0.959738, 0.820837, 0.927288,
                0.945578, 0.932365, 0.780309,
            ],
        })

        average_f1 = metrics["Macro F1"].mean()
        best = metrics.loc[metrics["Macro F1"].idxmax()]
        lowest = metrics.loc[metrics["Macro F1"].idxmin()]

        c1, c2, c3 = st.columns(3)
        c1.metric("Average macro F1", f"{average_f1:.2%}")
        c2.metric("Highest category", str(best["Category"]), f'{best["Macro F1"]:.2%}')
        c3.metric("Lowest category", str(lowest["Category"]), f'{lowest["Macro F1"]:.2%}')

        st.subheader("Macro F1 by category")
        sorted_metrics = metrics.sort_values("Macro F1", ascending=True)
        fig = px.bar(
            sorted_metrics,
            x="Macro F1",
            y="Category",
            orientation="h",
            range_x=[0, 1],
            text=sorted_metrics["Macro F1"].map(lambda x: f"{x:.1%}"),
            color_discrete_sequence=["#2F65A7"],
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(
            xaxis_title="Macro F1",
            yaxis_title="",
            margin=dict(l=10, r=45, t=15, b=15),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

        display_metrics = metrics.copy()
        display_metrics["Macro F1"] = display_metrics["Macro F1"].map(
            lambda x: f"{x:.2%}"
        )
        st.dataframe(
            display_metrics, use_container_width=True, hide_index=True
        )
        st.caption(
            "These are previously recorded validation metrics from the training "
            "notebook, not live recalculations."
        )

    with about_tab:
        st.subheader("About EDUCLASS AI")
        st.write(
            "EDUCLASS AI classifies free-text school budget line items into "
            "standardized financial categories. It uses nine trained Logistic "
            "Regression classifiers with TF-IDF text vectorization. The goal is "
            "to reduce manual classification work, improve consistency, and "
            "identify uncertain predictions for human verification."
        )
        st.subheader("Workflow")
        a, b, c = st.columns(3)
        a.markdown("**01 · Understand**\n\nRead budget descriptions.")
        b.markdown("**02 · Classify**\n\nPredict nine target categories.")
        c.markdown("**03 · Escalate**\n\nSend uncertain records for review.")
        st.subheader("Technology")
        st.write(
            "Python · Streamlit · Pandas · Scikit-learn · TF-IDF · "
            "Logistic Regression · Plotly"
        )
        st.caption("Group 17 · Karanbir Kaur and Hita Khera")

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")
st.markdown(
    """
    <div style="text-align:center;color:#7B899A;font-size:.74rem;padding:.15rem 0;">
        EDUCLASS AI · School Budget Classification · Group 17
    </div>
    """,
    unsafe_allow_html=True,
)
