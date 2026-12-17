
import streamlit as st
import mysql.connector
import pandas as pd

st.set_page_config(
    page_title="Complaint Management System",
    page_icon="📋"
)
# Database Connection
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

# Main Heading
st.title("📋 Complaint Management System")
st.write("Welcome to Complaint Management System.")
st.divider()

# Sidebar Menu
st.sidebar.title("Menu")

choice = st.sidebar.radio(
    "Select an Option",
    ["Home", "Register Complaint", "View Complaints", "Search Complaint"]
)

# Home Dashboard
if choice == "Home":

    st.subheader("Complaint Dashboard")

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM Complaints")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Complaints WHERE status='Pending'")
        pending = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Complaints WHERE status='In Progress'")
        progress = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Complaints WHERE status='Resolved'")
        resolved = cursor.fetchone()[0]

        col1, col2 = st.columns(2)
        col1.metric("Total Complaints", total)
        col2.metric("Pending Complaints", pending)

        col3, col4 = st.columns(2)
        col3.metric("In Progress", progress)
        col4.metric("Resolved", resolved)

        st.success("Database Connected Successfully!")

        cursor.close()
        conn.close()

    except Exception as e:
        st.error("Database Connection Failed!")
        st.write(e)

# Register Complaint
elif choice == "Register Complaint":

    st.subheader("Register a New Complaint")

    with st.form("complaint_form"):

        name = st.text_input("Customer Name")
        email = st.text_input("Email")
        phone = st.text_input("Phone Number")

        title = st.text_input("Complaint Title")
        description = st.text_area("Complaint Description")

        submit = st.form_submit_button("Submit Complaint")

        if submit:

            if name and title and description:

                try:
                    conn = connect_db()
                    cursor = conn.cursor()

                    cursor.execute(
                        "INSERT INTO Customers (customer_name, email, phone) VALUES (%s, %s, %s)",
                        (name, email, phone)
                    )

                    customer_id = cursor.lastrowid

                    cursor.execute(
                        """INSERT INTO Complaints
                        (customer_id, complaint_title, complaint_description, complaint_date)
                        VALUES (%s, %s, %s, CURDATE())""",
                        (customer_id, title, description)
                    )

                    conn.commit()

                    st.success("Complaint Registered Successfully!")

                    cursor.close()
                    conn.close()

                except Exception as e:
                    st.error("Error!")
                    st.write(e)

            else:
                st.warning("Please fill all required fields.")

# View Complaints
elif choice == "View Complaints":

    st.subheader("All Registered Complaints")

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

        if not df.empty:
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No complaints found.")

        conn.close()

    except Exception as e:
        st.error("Error loading complaints!")
        st.write(e)

# Search Complaint
elif choice == "Search Complaint":

    st.subheader("Search Complaint")

    complaint_id = st.number_input(
        "Enter Complaint ID",
        min_value=1,
        step=1
    )

    if st.button("Search Complaint"):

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
                st.success("Complaint Found!")

                st.write("**Complaint ID:**", record[0])
                st.write("**Customer Name:**", record[1])
                st.write("**Email:**", record[2])
                st.write("**Phone:**", record[3])
                st.write("**Title:**", record[4])
                st.write("**Description:**", record[5])
                st.write("**Date:**", record[6])
                st.write("**Status:**", record[7])

            else:
                st.warning("No Complaint Found!")

            cursor.close()
            conn.close()

        except Exception as e:
            st.error("Error!")
            st.write(e)
