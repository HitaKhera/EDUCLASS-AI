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

    st.markdown('<div class="section-kicker">LIVE WORKSPACE SUMMARY</div>', unsafe_allow_html=True)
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
                    "Status": ["Auto Approved", "Human Review", "Prediction Error"],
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
        st.dataframe(df.tail(10), use_container_width=True, hide_index=True)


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
        st.caption("Fill in the fields you have. Unavailable descriptions can be left blank.")

        record = {}
        left, right = st.columns(2)

        for i, col in enumerate(TEXT_COLS):
            with (left if i % 2 == 0 else right):
                record[col] = st.text_input(
