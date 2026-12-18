
import streamlit as st
import mysql.connector
import pandas as pd

st.set_page_config(
    page_title="Complaint Management System",
    page_icon="📋",
    layout="wide"
)

# ---------------- DATABASE CONNECTION ----------------

def connect_db():
    return mysql.connector.connect(
        host=st.secrets["mysql"]["host"],
        port=st.secrets["mysql"]["port"],
        user=st.secrets["mysql"]["user"],
        password=st.secrets["mysql"]["password"],
        database=st.secrets["mysql"]["database"],
        ssl_ca="/etc/ssl/certs/ca-certificates.crt",
        ssl_verify_cert=True,
        ssl_verify_identity=True,
        use_pure=True
    )

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #F8F9FC;
    color: #263248;
}

/* Main Page Text */
.stApp p,
.stApp label,
.stApp .stMarkdown,
.stApp [data-testid="stMetricLabel"] {
    color: #263248 !important;
}

/* Main Headings */
.stApp h1, .stApp h2, .stApp h3,
.stApp h4 {
    color: #172554 !important;
}

/* SIDEBAR THEME FIX */

[data-testid="stSidebar"] {
    background-color: #172554 !important;
}

/* All sidebar text */
[data-testid="stSidebar"],
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}

/* Navigation radio labels */
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #FFFFFF !important;
}

/* Selected navigation option */
[data-testid="stSidebar"] [role="radio"][aria-checked="true"] {
    background-color: #3155A4 !important;
    border-radius: 8px;
}

/* Radio circles */
[data-testid="stSidebar"] [role="radio"] div {
    color: #FFFFFF !important;
}

/* Sidebar divider */
[data-testid="stSidebar"] hr {
    border-color: #64748B !important;
}


/* Input Fields */
.stApp input,
.stApp textarea,
.stApp [data-baseweb="select"] * {
    color: #263248 !important;
    background-color: #FFFFFF !important;
}

/* Dashboard Cards */
.dashboard-card {
    background: #FFFFFF;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #DCE3EF;
    box-shadow: 0 3px 10px rgba(0,0,0,0.05);
    min-height: 125px;
}

.card-label {
    color: #475569 !important;
    font-size: 14px;
    font-weight: 600;
}

.card-number {
    color: #172554 !important;
    font-size: 32px;
    font-weight: 750;
    margin-top: 8px;
}

.card-icon {
    font-size: 23px;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background-color: #2563EB;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #1D4ED8;
    color: #FFFFFF !important;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
}

</style>
""", unsafe_allow_html=True)



# ---------------- SIDEBAR ----------------

choice = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Register Complaint",
        "Manage Complaints",
        "View Complaints",
        "Search Complaint"
    ]
)



# ---------------- PAGE HEADER ----------------

st.title("📋 Complaint Management System")
st.caption("Manage, monitor and resolve customer complaints efficiently.")
st.divider()


# ---------------- DASHBOARD ----------------

if choice == "Dashboard":

    st.subheader("Welcome to Your Dashboard 👋")
    st.write("Here is an overview of your complaint management system.")

    if st.button("🔄 Refresh Dashboard"):
        st.rerun()

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END),
                SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END),
                SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END)
            FROM Complaints
        """)

        result = cursor.fetchone()

        total = result[0] or 0
        pending = result[1] or 0
        progress = result[2] or 0
        resolved = result[3] or 0

        # Dashboard Cards
        st.markdown("### 📊 Complaint Overview")

        col1, col2, col3, col4 = st.columns(4)

        cards = [
            (col1, "📋", "Total Complaints", total),
            (col2, "⏳", "Pending", pending),
            (col3, "🔄", "In Progress", progress),
            (col4, "✅", "Resolved", resolved)
        ]

        for col, icon, label, number in cards:
            with col:
                st.markdown(f"""
                <div class="dashboard-card">
                    <div class="card-icon">{icon}</div>
                    <div class="card-label">{label}</div>
                    <div class="card-number">{number}</div>
                </div>
                """, unsafe_allow_html=True)

        st.write("")

        # Charts
        st.markdown("### 📈 Complaint Analytics")

        chart_col, info_col = st.columns([2, 1])

        with chart_col:
            st.markdown("**Complaints by Status**")

            chart_data = pd.DataFrame({
                "Status": ["Pending", "In Progress", "Resolved"],
                "Complaints": [pending, progress, resolved]
            })

            st.bar_chart(
                chart_data.set_index("Status"),
                use_container_width=True
            )

        with info_col:
            st.markdown("**Resolution Summary**")

            if total > 0:
                resolution_rate = round((resolved / total) * 100, 1)
            else:
                resolution_rate = 0

            st.metric("Resolution Rate", f"{resolution_rate}%")
            st.metric("Unresolved Complaints", pending + progress)

            st.progress(resolution_rate / 100)

        st.divider()

        # Recent Complaints
        st.markdown("### 🕒 Recent Complaints")

        recent_query = """
            SELECT
                c.complaint_id AS 'Complaint ID',
                cu.customer_name AS 'Customer Name',
                c.complaint_title AS 'Complaint Title',
                c.complaint_date AS 'Date',
                c.status AS 'Status'
            FROM Complaints c
            JOIN Customers cu
            ON c.customer_id = cu.customer_id
            ORDER BY c.complaint_id DESC
            LIMIT 5
        """

        recent_df = pd.read_sql(recent_query, conn)

        if not recent_df.empty:
            st.dataframe(
                recent_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No complaints registered yet.")

        st.markdown("""
        <div style="
            background-color: #064E3B;
            color: #FFFFFF;
            padding: 15px;
            border-radius: 8px;
            font-weight: 600;
        ">
            🟢 Database Connected Successfully!
        </div>
        """, unsafe_allow_html=True)

    


        cursor.close()
        conn.close()

    except Exception as e:
        st.error("Dashboard could not be loaded.")
        st.write(e)


# ---------------- REGISTER COMPLAINT ----------------

elif choice == "Register Complaint":

    st.subheader("📝 Register a New Complaint")
    st.write("Enter customer and complaint details below.")

    with st.form("complaint_form"):

        st.markdown("#### Customer Information")

        name = st.text_input("Customer Name *")
        email = st.text_input("Email Address")
        phone = st.text_input("Phone Number")

        st.divider()
        st.markdown("#### Complaint Information")

        title = st.text_input("Complaint Title *")
        description = st.text_area("Complaint Description *")

        submit = st.form_submit_button(
            "📨 Submit Complaint",
            use_container_width=True
        )

        if submit:

            if name.strip() and title.strip() and description.strip():

                conn = None
                cursor = None

                try:
                    conn = connect_db()
                    cursor = conn.cursor()

                    cursor.execute(
                        """
                        INSERT INTO Customers
                        (customer_name, email, phone)
                        VALUES (%s, %s, %s)
                        """,
                        (name.strip(), email.strip(), phone.strip())
                    )

                    customer_id = cursor.lastrowid

                    cursor.execute(
                        """
                        INSERT INTO Complaints
                        (customer_id, complaint_title,
                         complaint_description, complaint_date)
                        VALUES (%s, %s, %s, CURDATE())
                        """,
                        (customer_id, title.strip(), description.strip())
                    )

                    complaint_id = cursor.lastrowid
                    conn.commit()

                    st.success("🎉 Complaint Registered Successfully!")
                    st.info(f"Your Complaint ID is: {complaint_id}")

                except Exception as e:
                    if conn:
                        conn.rollback()
                    st.error("Unable to register complaint.")
                    st.write(e)

                finally:
                    if cursor:
                        cursor.close()
                    if conn and conn.is_connected():
                        conn.close()

            else:
                st.warning("Please fill all required fields marked with *.")


# ---------------- VIEW COMPLAINTS ----------------

# ---------------- MANAGE COMPLAINTS ----------------

elif choice == "Manage Complaints":

    st.subheader("⚙️ Manage Complaints")
    st.write("Select a complaint and update its status.")

    conn = None
    cursor = None

    try:
        conn = connect_db()

        query = """
            SELECT
                c.complaint_id,
                cu.customer_name,
                c.complaint_title,
                c.complaint_date,
                c.status
            FROM Complaints c
            JOIN Customers cu
            ON c.customer_id = cu.customer_id
            ORDER BY c.complaint_id DESC
        """

        df = pd.read_sql(query, conn)

        if not df.empty:

            st.markdown("### 📋 Registered Complaints")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            complaint_ids = df["complaint_id"].tolist()

            selected_id = st.selectbox(
                "Select Complaint ID",
                complaint_ids
            )

            selected_complaint = df[
                df["complaint_id"] == selected_id
            ].iloc[0]

            st.write(
                "**Customer:**",
                selected_complaint["customer_name"]
            )

            st.write(
                "**Complaint:**",
                selected_complaint["complaint_title"]
            )

            st.write(
                "**Current Status:**",
                selected_complaint["status"]
            )

            status_options = [
                "Pending",
                "In Progress",
                "Resolved"
            ]

            current_status = selected_complaint["status"]

            new_status = st.selectbox(
                "Update Complaint Status",
                status_options,
                index=(
                    status_options.index(current_status)
                    if current_status in status_options
                    else 0
                )
            )

            if st.button("💾 Update Status"):

                cursor = conn.cursor()

                cursor.execute(
                    """
                    UPDATE Complaints
                    SET status = %s
                    WHERE complaint_id = %s
                    """,
                    (new_status, selected_id)
                )

                conn.commit()

                st.success("Complaint status updated successfully!")
                st.rerun()

        else:
            st.info("No complaints available to manage.")

    except Exception as e:
        st.error("Unable to manage complaints.")
        st.write(e)

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


elif choice == "View Complaints":

    st.subheader("📁 All Registered Complaints")

    try:
        conn = connect_db()

        query = """
            SELECT
                c.complaint_id,
                cu.customer_name,
                cu.email,
                cu.phone,
                c.complaint_title,
                c.complaint_description,
                c.complaint_date,
                c.status
            FROM Complaints c
            JOIN Customers cu
            ON c.customer_id = cu.customer_id
            ORDER BY c.complaint_id DESC
        """

        df = pd.read_sql(query, conn)
        conn.close()

        if not df.empty:

            search_text = st.text_input("🔍 Search by customer or complaint title")

            status_options = ["All"] + sorted(
                df["status"].dropna().unique().tolist()
            )

            selected_status = st.selectbox(
                "Filter by Status",
                status_options
            )

            filtered_df = df.copy()

            if search_text:
                mask = (
                    filtered_df["customer_name"].str.contains(
                        search_text, case=False, na=False
                    )
                    | filtered_df["complaint_title"].str.contains(
                        search_text, case=False, na=False
                    )
                )
                filtered_df = filtered_df[mask]

            if selected_status != "All":
                filtered_df = filtered_df[
                    filtered_df["status"] == selected_status
                ]

            st.caption(f"Showing {len(filtered_df)} complaint(s)")

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No complaints found.")

    except Exception as e:
        st.error("Error loading complaints!")
        st.write(e)


# ---------------- SEARCH COMPLAINT ----------------

elif choice == "Search Complaint":

    st.subheader("🔍 Search Complaint")
    st.write("Enter your Complaint ID to view its details.")

    complaint_id = st.number_input(
        "Enter Complaint ID",
        min_value=1,
        step=1
    )

    if st.button("🔎 Search Complaint", use_container_width=True):

        conn = None
        cursor = None

        try:
            conn = connect_db()
            cursor = conn.cursor()

            query = """
                SELECT
                    c.complaint_id,
                    cu.customer_name,
                    cu.email,
                    cu.phone,
                    c.complaint_title,
                    c.complaint_description,
                    c.complaint_date,
                    c.status
                FROM Complaints c
                JOIN Customers cu
                ON c.customer_id = cu.customer_id
                WHERE c.complaint_id = %s
            """

            cursor.execute(query, (complaint_id,))
            record = cursor.fetchone()

            if record:

                st.success("✅ Complaint Found!")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("#### Customer Details")
                    st.write("**Customer Name:**", record[1])
                    st.write("**Email:**", record[2])
                    st.write("**Phone:**", record[3])

                with col2:
                    st.markdown("#### Complaint Details")
                    st.write("**Complaint ID:**", record[0])
                    st.write("**Date:**", record[6])
                    st.write("**Status:**", record[7])

                st.divider()

                st.markdown("#### Complaint Information")
                st.write("**Title:**", record[4])
                st.write("**Description:**", record[5])

            else:
                st.warning("No Complaint Found!")

        except Exception as e:
            st.error("Error searching complaint!")
            st.write(e)

        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()
