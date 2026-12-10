import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="EduPro Learner Intelligence",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 EduPro Learner Intelligence Dashboard")
st.write("Learner Demographics and Course Enrollment Analysis")

st.sidebar.header("Upload Your Dataset")

st.sidebar.info(
    "Upload an Excel workbook containing Users, Courses "
    "and Transactions sheets, or upload three separate CSV files."
)

excel_file = st.sidebar.file_uploader(
    "Upload Excel Workbook",
    type=["xlsx"]
)

users_file = st.sidebar.file_uploader(
    "Upload Users CSV",
    type=["csv"]
)

courses_file = st.sidebar.file_uploader(
    "Upload Courses CSV",
    type=["csv"]
)

transactions_file = st.sidebar.file_uploader(
    "Upload Transactions CSV",
    type=["csv"]
)

users = courses = transactions = None

try:
    if excel_file:
        users = pd.read_excel(excel_file, sheet_name="Users")
        excel_file.seek(0)
        courses = pd.read_excel(excel_file, sheet_name="Courses")
        excel_file.seek(0)
        transactions = pd.read_excel(
            excel_file, sheet_name="Transactions"
        )

    elif users_file and courses_file and transactions_file:
        users = pd.read_csv(users_file)
        courses = pd.read_csv(courses_file)
        transactions = pd.read_csv(transactions_file)

    else:
        st.info("👈 Please upload your three CSV files or Excel workbook.")
        st.stop()

    # Clean column names
    for df in [users, courses, transactions]:
        df.columns = df.columns.str.strip()

    # Check required columns
    required_users = ["UserID", "Age", "Gender"]
    required_courses = [
        "CourseID", "CourseName", "CourseCategory", "CourseLevel"
    ]
    required_transactions = ["UserID", "CourseID"]

    for col in required_users:
        if col not in users.columns:
            st.error(f"Missing column in Users: {col}")
            st.stop()

    for col in required_courses:
        if col not in courses.columns:
            st.error(f"Missing column in Courses: {col}")
            st.stop()

    for col in required_transactions:
        if col not in transactions.columns:
            st.error(f"Missing column in Transactions: {col}")
            st.stop()

    # Merge datasets
    data = transactions.merge(users, on="UserID", how="left")
    data = data.merge(courses, on="CourseID", how="left")

    data["Age"] = pd.to_numeric(data["Age"], errors="coerce")

    st.success("Dataset uploaded and processed successfully!")

    # Sidebar filters
    st.sidebar.header("Dashboard Filters")

    genders = data["Gender"].dropna().unique().tolist()
    selected_gender = st.sidebar.multiselect(
        "Select Gender",
        genders,
        default=genders
    )

    categories = data["CourseCategory"].dropna().unique().tolist()
    selected_category = st.sidebar.multiselect(
        "Select Course Category",
        categories,
        default=categories
    )

    filtered = data[
        data["Gender"].isin(selected_gender)
        & data["CourseCategory"].isin(selected_category)
    ]

    # KPI section
    st.header("📊 Key Performance Indicators")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Learners", users["UserID"].nunique())
    c2.metric("Total Courses", courses["CourseID"].nunique())
    c3.metric("Total Enrollments", len(transactions))
    c4.metric("Average Age", round(users["Age"].mean(), 1)
              if "Age" in users.columns else "N/A")

    st.divider()

    # Charts
    tab1, tab2, tab3, tab4 = st.tabs([
        "Demographics",
        "Course Preferences",
        "Age Analysis",
        "Enrollment Data"
    ])

    with tab1:
        st.subheader("Learner Gender Distribution")

        gender_data = users["Gender"].value_counts().reset_index()
        gender_data.columns = ["Gender", "Learners"]

        fig = px.pie(
            gender_data,
            names="Gender",
            values="Learners",
            title="Gender Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Learner Age Distribution")

        age_data = users.dropna(subset=["Age"])

        fig = px.histogram(
            age_data,
            x="Age",
            nbins=15,
            title="Age Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.subheader("Most Popular Course Categories")

        category_data = (
            filtered["CourseCategory"]
            .value_counts()
            .reset_index()
        )
        category_data.columns =
