import streamlit as st
import pandas as pd
import plotly.express as px
import pycountry

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="Job Market Analytics Dashboard",
    layout="wide"
)

st.title("📊 Job Market Analytics Dashboard")

st.markdown("""
### 📘 About This Project
This dashboard analyzes global Data Science job trends using interactive
visualizations to explore salaries, hiring patterns, and geographic demand.
""")

# -------------------------------------------------
# LOAD DATASET (CACHED)
# -------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("jobs.csv")

df = load_data()

# -------------------------------------------------
# COUNTRY CODE → COUNTRY NAME
# -------------------------------------------------
def get_country_name(code):
    try:
        country = pycountry.countries.get(alpha_2=code)
        return country.name if country else code
    except:
        return code

df["company_location"] = df["company_location"].apply(get_country_name)

# -------------------------------------------------
# CODE MAPPINGS
# -------------------------------------------------
experience_map = {
    "EN": "Entry Level",
    "MI": "Mid Level",
    "SE": "Senior Level",
    "EX": "Executive Level"
}

employment_map = {
    "FT": "Full Time",
    "PT": "Part Time",
    "CT": "Contract",
    "FL": "Freelance"
}

df["experience_level"] = df["experience_level"].map(experience_map)
df["employment_type"] = df["employment_type"].map(employment_map)

st.success("✅ Dataset Loaded Successfully!")

# -------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------
st.sidebar.header("🔎 Filters")

exp_filter = st.sidebar.multiselect(
    "Experience Level",
    options=df["experience_level"].dropna().unique(),
    default=df["experience_level"].dropna().unique()
)

emp_filter = st.sidebar.multiselect(
    "Employment Type",
    options=df["employment_type"].dropna().unique(),
    default=df["employment_type"].dropna().unique()
)

job_search = st.sidebar.text_input("🔎 Search Job Title")

salary_range = st.sidebar.slider(
    "Salary Range (USD)",
    int(df["salary_in_usd"].min()),
    int(df["salary_in_usd"].max()),
    (
        int(df["salary_in_usd"].min()),
        int(df["salary_in_usd"].max())
    )
)


# -------------------------------------------------
# APPLY FILTERS
# -------------------------------------------------
filtered_df = df[
    (df["experience_level"].isin(exp_filter)) &
    (df["employment_type"].isin(emp_filter))
]

filtered_df = filtered_df[
    (filtered_df["salary_in_usd"] >= salary_range[0]) &
    (filtered_df["salary_in_usd"] <= salary_range[1])
]

if job_search:
    filtered_df = filtered_df[
        filtered_df["job_title"].str.contains(job_search, case=False, na=False)
    ]

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# -------------------------------------------------
# KPI METRICS
# -------------------------------------------------
avg_salary = int(filtered_df["salary_in_usd"].mean())
total_jobs = filtered_df.shape[0]
total_countries = filtered_df["company_location"].nunique()
company_sizes = filtered_df["company_size"].nunique()

# -------------------------------------------------
# CHART DATA
# -------------------------------------------------
exp_counts = filtered_df["experience_level"].value_counts().reset_index()
exp_counts.columns = ["Experience Level", "Count"]

fig1 = px.bar(
    exp_counts,
    x="Experience Level",
    y="Count",
    color="Experience Level",
)
fig1.update_layout(template="plotly_white")

top_jobs = (
    filtered_df.groupby("job_title")["salary_in_usd"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)
fig2 = px.bar(
    top_jobs,
    x="job_title",
    y="salary_in_usd",
    color="salary_in_usd",
    labels={
        "salary_in_usd": "Average Salary (USD)",
        "job_title": "Job Title"
    },
    text_auto=".0f"   # ✅ removes decimals on bar labels
)

# ✅ Fix hover values (no large decimals)
fig2.update_traces(
    hovertemplate=
    "<b>%{x}</b><br>" +
    "Average Salary: $%{y:,.0f}<extra></extra>"
)

# ✅ Layout formatting
fig2.update_layout(
    template="plotly_white",
    yaxis_tickformat=",.0f"
)

st.plotly_chart(fig2, use_container_width=True)
country_salary = (
    filtered_df.groupby("company_location")["salary_in_usd"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig3 = px.bar(
    country_salary,
    x="company_location",
    y="salary_in_usd",
    color="salary_in_usd",
    labels={"company_location": "Country",
            "salary_in_usd": "Average Salary (USD)"},
)
fig3.update_layout(template="plotly_white")

map_data = (
    filtered_df.groupby("company_location")["salary_in_usd"]
    .mean()
    .reset_index()
)

fig_map = px.choropleth(
    map_data,
    locations="company_location",
    locationmode="country names",
    color="salary_in_usd",
    hover_name="company_location",
    color_continuous_scale="Blues",
    labels={"salary_in_usd": "Avg Salary (USD)"}
)

# -------------------------------------------------
# DOWNLOAD DATA
# -------------------------------------------------
csv = filtered_df.to_csv(index=False).encode("utf-8")

# -------------------------------------------------
# DASHBOARD TABS
# -------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "💰 Salary Analysis",
    "🌍 Geography",
    "📁 Data"
])

# -------------------------------------------------
# TAB 1 — OVERVIEW
# -------------------------------------------------
with tab1:

    st.subheader("📊 Job Market Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("💰 Avg Salary", f"${avg_salary:,}")
    col2.metric("👨‍💻 Total Jobs", total_jobs)
    col3.metric("🌍 Countries Hiring", total_countries)
    col4.metric("🏢 Company Sizes", company_sizes)

    st.info(f"""
    📌 Key Insights:
    - Average salary is **${avg_salary:,}**
    - Hiring spans **{total_countries} countries**
    - Market dominated by **{filtered_df['experience_level'].mode()[0]} professionals**
    """)

    st.plotly_chart(fig1, use_container_width=True)

# -------------------------------------------------
# TAB 2 — SALARY ANALYSIS
# -------------------------------------------------
with tab2:
    st.subheader("Top Paying Job Roles")
    st.plotly_chart(fig2, use_container_width=True)

# -------------------------------------------------
# TAB 3 — GEOGRAPHY
# -------------------------------------------------
with tab3:
    st.subheader("Top Paying Countries")
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("🌍 Global Salary Distribution")
    st.plotly_chart(fig_map, use_container_width=True)

# -------------------------------------------------
# TAB 4 — DATA
# -------------------------------------------------
with tab4:
    st.dataframe(filtered_df.head())

    st.download_button(
        "⬇️ Download Filtered Dataset",
        csv,
        "filtered_jobs.csv",
        "text/csv"
    )