import streamlit as st
import mysql.connector
import pandas as pd
from io import BytesIO
from datetime import date

# ==================================================
# PAGE SETTINGS
# ==================================================

st.set_page_config(
    page_title="Complaint Management System",
    page_icon="📋",
    layout="wide"
)

STATUSES = ["Pending", "In Progress", "Resolved"]
PRIORITIES = ["Low", "Medium", "High"]


# ==================================================
# DATABASE CONNECTION
# Keep the existing TiDB Cloud connection unchanged
# ==================================================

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


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def load_complaints():
    conn = connect_db()

    query = """
        SELECT
            c.complaint_id AS `Complaint ID`,
            cu.customer_id AS `Customer ID`,
            cu.customer_name AS `Customer Name`,
            cu.email AS `Email`,
            cu.phone AS `Phone`,
            c.complaint_title AS `Complaint Title`,
            c.complaint_description AS `Description`,
            c.complaint_date AS `Date`,
            c.status AS `Status`,
            c.priority AS `Priority`
        FROM Complaints c
        JOIN Customers cu
            ON c.customer_id = cu.customer_id
        ORDER BY c.complaint_id DESC
    """

    try:
        df = pd.read_sql(query, conn)
    finally:
        conn.close()

    return df


def validate_email(email):
    if not email.strip():
        return True
    return "@" in email and "." in email.split("@")[-1]


def validate_phone(phone):
    if not phone.strip():
        return True

    digits = "".join(ch for ch in phone if ch.isdigit())
    return len(digits) in range(10, 16)


def make_excel_file(dataframe):
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(
            writer,
            index=False,
            sheet_name="Complaints"
        )

    output.seek(0)
    return output


# ==================================================
# CUSTOM DESIGN
# ==================================================

st.markdown("""
<style>

/* Main page */
.stApp {
    background-color: #F8F9FC;
    color: #263248;
}

.stApp p,
.stApp label,
.stApp [data-testid="stMetricLabel"] {
    color: #263248 !important;
}

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4 {
    color: #172554 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #172554 !important;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

[data-testid="stSidebar"] [role="radio"][aria-checked="true"] {
    background-color: #3155A4 !important;
    border-radius: 8px;
}

[data-testid="stSidebar"] hr {
    border-color: #64748B !important;
}

/* Inputs */
.stApp input,
.stApp textarea,
.stApp [data-baseweb="select"] * {
    color: #263248 !important;
    background-color: #FFFFFF !important;
}

/* Dashboard cards */
.dashboard-card {
    background: #FFFFFF;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #DCE3EF;
    box-shadow: 0 3px 10px rgba(0,0,0,0.05);
    min-height: 120px;
}

.card-label {
    color: #475569 !important;
    font-size: 14px;
    font-weight: 600;
}

.card-number {
    color: #172554 !important;
    font-size: 30px;
    font-weight: 750;
    margin-top: 8px;
}

.card-icon {
    font-size: 22px;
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

/* Success message */
div[data-testid="stAlert"][kind="success"] {
    background-color: #064E3B !important;
}

div[data-testid="stAlert"][kind="success"] p,
div[data-testid="stAlert"][kind="success"] span,
div[data-testid="stAlert"][kind="success"] div {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Data tables */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.markdown("# 📋 CMS Portal")
st.sidebar.caption("Complaint Management System")
st.sidebar.divider()

choice = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Register Complaint",
        "Manage Complaints",
        "View Complaints",
        "Search Complaint",
        "Reports & Export"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Complaint Management Portal")


# ==================================================
# PAGE HEADER
# ==================================================

st.title("📋 Complaint Management System")
st.caption("Manage, monitor and resolve customer complaints efficiently.")
st.divider()


# ==================================================
# DASHBOARD
# ==================================================

if choice == "Dashboard":

    st.subheader("Welcome to Your Dashboard 👋")
    st.write("Here is an overview of your complaint management system.")

    if st.button("🔄 Refresh Dashboard"):
        st.rerun()

    try:
        df = load_complaints()

        total = len(df)
        pending = int((df["Status"] == "Pending").sum())
        progress = int((df["Status"] == "In Progress").sum())
        resolved = int((df["Status"] == "Resolved").sum())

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

            resolution_rate = round((resolved / total) * 100, 1) if total else 0

            st.metric("Resolution Rate", f"{resolution_rate}%")
            st.metric("Unresolved Complaints", pending + progress)
            st.progress(resolution_rate / 100)

            st.markdown("**Priority Overview**")
            high_priority = int((df["Priority"] == "High").sum())
            medium_priority = int((df["Priority"] == "Medium").sum())
            low_priority = int((df["Priority"] == "Low").sum())

            st.write(f"🔴 High: {high_priority}")
            st.write(f"🟡 Medium: {medium_priority}")
            st.write(f"🟢 Low: {low_priority}")

        st.divider()
        st.markdown("### 🕒 Recent Complaints")

        if not df.empty:
            st.dataframe(
                df[[
                    "Complaint ID",
                    "Customer Name",
                    "Complaint Title",
                    "Date",
                    "Status",
                    "Priority"
                ]].head(5),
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

    except Exception as e:
        st.error("Dashboard could not be loaded.")
        st.write(e)


# ==================================================
# REGISTER COMPLAINT
# ==================================================

elif choice == "Register Complaint":

    st.subheader("📝 Register a New Complaint")
    st.write("Enter customer and complaint details below.")

    with st.form("complaint_form", clear_on_submit=True):

        st.markdown("#### Customer Information")

        name = st.text_input("Customer Name *")
        email = st.text_input("Email Address")
        phone = st.text_input("Phone Number")

        st.divider()
        st.markdown("#### Complaint Information")

        title = st.text_input("Complaint Title *")
        description = st.text_area("Complaint Description *")

        priority = st.selectbox(
            "Complaint Priority",
            PRIORITIES,
            index=1
        )

        submit = st.form_submit_button(
            "📨 Submit Complaint",
            use_container_width=True
        )

    if submit:

        if not name.strip() or not title.strip() or not description.strip():
            st.warning("Please fill all required fields marked with *.")

        elif not validate_email(email):
            st.warning("Please enter a valid email address.")

        elif not validate_phone(phone):
            st.warning("Please enter a valid phone number (10 to 15 digits).")

        else:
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
                     complaint_description, complaint_date,
                     status, priority)
                    VALUES (%s, %s, %s, CURDATE(), 'Pending', %s)
                    """,
                    (
                        customer_id,
                        title.strip(),
                        description.strip(),
                        priority
                    )
                )

                complaint_id = cursor.lastrowid
                conn.commit()

                st.success("🎉 Complaint Registered Successfully!")
                st.info(f"Your Complaint ID is: {complaint_id}")
                st.write("Initial Status: **Pending**")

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


# ==================================================
# MANAGE COMPLAINTS
# ==================================================

elif choice == "Manage Complaints":

    st.subheader("⚙️ Manage Complaints")
    st.write("Update status, priority, edit details or delete a complaint.")

    try:
        df = load_complaints()

        if df.empty:
            st.info("No complaints available to manage.")

        else:
            st.markdown("### 📋 Registered Complaints")

            st.dataframe(
                df[[
                    "Complaint ID",
                    "Customer Name",
                    "Complaint Title",
                    "Date",
                    "Status",
                    "Priority"
                ]],
                use_container_width=True,
                hide_index=True
            )

            complaint_ids = df["Complaint ID"].tolist()

            selected_id = st.selectbox(
                "Select Complaint ID",
                complaint_ids,
                key="manage_complaint_id"
            )

            selected = df[df["Complaint ID"] == selected_id].iloc[0]

            st.divider()
            st.markdown("### 🔄 Update Status and Priority")

            with st.form("update_complaint_form"):

                status_index = (
                    STATUSES.index(selected["Status"])
                    if selected["Status"] in STATUSES else 0
                )

                priority_index = (
                    PRIORITIES.index(selected["Priority"])
                    if selected["Priority"] in PRIORITIES else 1
                )

                new_status = st.selectbox(
                    "Complaint Status",
                    STATUSES,
                    index=status_index
                )

                new_priority = st.selectbox(
                    "Complaint Priority",
                    PRIORITIES,
                    index=priority_index
                )

                update_button = st.form_submit_button("💾 Update Status & Priority")

            if update_button:
                conn = None
                cursor = None

                try:
                    conn = connect_db()
                    cursor = conn.cursor()

                    cursor.execute(
                        """
                        UPDATE Complaints
                        SET status = %s, priority = %s
                        WHERE complaint_id = %s
                        """,
                        (new_status, new_priority, selected_id)
                    )

                    conn.commit()
                    st.success("Complaint status and priority updated successfully!")
                    st.rerun()

                except Exception as e:
                    if conn:
                        conn.rollback()
                    st.error("Unable to update complaint.")
                    st.write(e)

                finally:
                    if cursor:
                        cursor.close()
                    if conn and conn.is_connected():
                        conn.close()

            st.divider()
            st.markdown("### ✏️ Edit Complaint Details")

            with st.form("edit_complaint_form"):

                edit_name = st.text_input(
                    "Customer Name",
                    value=str(selected["Customer Name"] or "")
                )

                edit_email = st.text_input(
                    "Email Address",
                    value=str(selected["Email"] or "")
                )

                edit_phone = st.text_input(
                    "Phone Number",
                    value=str(selected["Phone"] or "")
                )

                edit_title = st.text_input(
                    "Complaint Title",
                    value=str(selected["Complaint Title"] or "")
                )

                edit_description = st.text_area(
                    "Complaint Description",
                    value=str(selected["Description"] or "")
                )

                edit_button = st.form_submit_button("✏️ Save Edited Details")

            if edit_button:

                if not edit_name.strip() or not edit_title.strip() or not edit_description.strip():
                    st.warning("Customer name, complaint title and description are required.")

                elif not validate_email(edit_email):
                    st.warning("Please enter a valid email address.")

                elif not validate_phone(edit_phone):
                    st.warning("Please enter a valid phone number (10 to 15 digits).")

                else:
                    conn = None
                    cursor = None

                    try:
                        conn = connect_db()
                        cursor = conn.cursor()

                        cursor.execute(
                            """
                            UPDATE Customers cu
                            JOIN Complaints c
                                ON cu.customer_id = c.customer_id
                            SET
                                cu.customer_name = %s,
                                cu.email = %s,
                                cu.phone = %s,
                                c.complaint_title = %s,
                                c.complaint_description = %s
                            WHERE c.complaint_id = %s
                            """,
                            (
                                edit_name.strip(),
                                edit_email.strip(),
                                edit_phone.strip(),
                                edit_title.strip(),
                                edit_description.strip(),
                                selected_id
                            )
                        )

                        conn.commit()
                        st.success("Complaint details updated successfully!")
                        st.rerun()

                    except Exception as e:
                        if conn:
                            conn.rollback()
                        st.error("Unable to edit complaint details.")
                        st.write(e)

                    finally:
                        if cursor:
                            cursor.close()
                        if conn and conn.is_connected():
                            conn.close()

            st.divider()
            st.markdown("### 🗑️ Delete Complaint")

            confirm_delete = st.checkbox(
                f"I confirm that I want to delete Complaint ID {selected_id}",
                key=f"confirm_delete_{selected_id}"
            )

            if st.button(
                "🗑️ Delete Selected Complaint",
                disabled=not confirm_delete
            ):
                conn = None
                cursor = None

                try:
                    conn = connect_db()
                    cursor = conn.cursor()

                    cursor.execute(
                        "DELETE FROM Complaints WHERE complaint_id = %s",
                        (selected_id,)
                    )

                    conn.commit()
                    st.success("Complaint deleted successfully.")
                    st.rerun()

                except Exception as e:
                    if conn:
                        conn.rollback()
                    st.error("Unable to delete complaint.")
                    st.write(e)

                finally:
                    if cursor:
                        cursor.close()
                    if conn and conn.is_connected():
                        conn.close()

    except Exception as e:
        st.error("Unable to load/manage complaints.")
        st.write(e)


# ==================================================
# VIEW COMPLAINTS
# ==================================================

elif choice == "View Complaints":

    st.subheader("📁 All Registered Complaints")

    try:
        df = load_complaints()

        if not df.empty:

            search_text = st.text_input(
                "🔍 Search by customer or complaint title"
            )

            status_options = ["All"] + STATUSES
            selected_status = st.selectbox(
                "Filter by Status",
                status_options
            )

            priority_options = ["All"] + PRIORITIES
            selected_priority = st.selectbox(
                "Filter by Priority",
                priority_options
            )

            filtered_df = df.copy()

            if search_text:
                mask = (
                    filtered_df["Customer Name"].str.contains(
                        search_text, case=False, na=False
                    )
                    | filtered_df["Complaint Title"].str.contains(
                        search_text, case=False, na=False
                    )
                )
                filtered_df = filtered_df[mask]

            if selected_status != "All":
                filtered_df = filtered_df[
                    filtered_df["Status"] == selected_status
                ]

            if selected_priority != "All":
                filtered_df = filtered_df[
                    filtered_df["Priority"] == selected_priority
                ]

            st.caption(f"Showing {len(filtered_df)} complaint(s)")

            st.dataframe(
                filtered_df.drop(columns=["Customer ID"]),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No complaints found.")

    except Exception as e:
        st.error("Error loading complaints!")
        st.write(e)


# ==================================================
# SEARCH COMPLAINT
# ==================================================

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
                    c.status,
                    c.priority
                FROM Complaints c
                JOIN Customers cu
                    ON c.customer_id = cu.customer_id
                WHERE c.complaint_id = %s
            """

            cursor.execute(query, (int(complaint_id),))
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
                    st.write("**Priority:**", record[8])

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


# ==================================================
# REPORTS & EXPORT
# ==================================================

elif choice == "Reports & Export":

    st.subheader("📊 Reports & Export")
    st.write("Filter complaints by date and download the report.")

    try:
        df = load_complaints()

        if df.empty:
            st.info("No complaints available for reporting.")

        else:
            df["Date"] = pd.to_datetime(df["Date"]).dt.date

            min_date = min(df["Date"])
            max_date = max(df["Date"])

            col1, col2 = st.columns(2)

            with col1:
                start_date = st.date_input(
                    "Start Date",
                    value=min_date,
                    min_value=min_date,
                    max_value=max_date
                )

            with col2:
                end_date = st.date_input(
                    "End Date",
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date
                )

            if start_date > end_date:
                st.warning("Start Date cannot be after End Date.")

            else:
                report_df = df[
                    (df["Date"] >= start_date)
                    & (df["Date"] <= end_date)
                ].copy()

                st.caption(f"Total records in selected date range: {len(report_df)}")

                st.dataframe(
                    report_df.drop(columns=["Customer ID"]),
                    use_container_width=True,
                    hide_index=True
                )

                csv_data = report_df.drop(
                    columns=["Customer ID"]
                ).to_csv(index=False).encode("utf-8-sig")

                st.download_button(
                    "⬇️ Download CSV",
                    data=csv_data,
                    file_name="complaint_report.csv",
                    mime="text/csv",
                    use_container_width=True
                )

                excel_data = make_excel_file(
                    report_df.drop(columns=["Customer ID"])
                )

                st.download_button(
                    "⬇️ Download Excel",
                    data=excel_data,
                    file_name="complaint_report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

    except Exception as e:
        st.error("Unable to generate report.")
        st.write(e)
