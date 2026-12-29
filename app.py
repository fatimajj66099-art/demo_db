import sqlite3
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

DB_PATH = Path("library.db")
BASE_DIR = Path(__file__).parent

st.set_page_config(page_title="Library DB Demo", layout="wide")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript((BASE_DIR / "schema.sql").read_text())
        conn.executescript((BASE_DIR / "seed.sql").read_text())


def read_df(query, params=()):
    with get_conn() as conn:
        return pd.read_sql_query(query, conn, params=params)


init_db()

st.title("📚 Library Management Database")
st.caption("Interactive demo with relational schema, constraints, JOINs, and reporting charts.")

tab_overview, tab_borrow, tab_constraint = st.tabs(
    ["Dashboard & Reports", "Borrow / Return", "Constraint Test"]
)

# ---------------- TAB 1: DASHBOARD & REPORTS ----------------
with tab_overview:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Members", read_df("SELECT COUNT(*) AS n FROM members")["n"][0])
    col2.metric("Total Books", read_df("SELECT COUNT(*) AS n FROM books")["n"][0])
    col3.metric(
        "Active Loans",
        read_df("SELECT COUNT(*) AS n FROM loans WHERE returned_on IS NULL")["n"][0],
    )

    st.subheader("Active & Past Loans (3-Table JOIN)")
    loans_df = read_df(
        """
        SELECT
            l.loan_id,
            m.full_name AS member,
            b.title AS book,
            b.category,
            l.borrowed_on,
            l.due_on,
            COALESCE(l.returned_on, 'Not Returned') AS returned_on
        FROM loans l
        JOIN members m ON m.member_id = l.member_id
        JOIN books b   ON b.book_id   = l.book_id
        ORDER BY l.loan_id DESC;
        """
    )
    st.dataframe(loans_df, use_container_width=True, hide_index=True)

    st.subheader("Books by Category (GROUP BY)")
    cat_df = read_df(
        """
        SELECT category, SUM(total_copies) AS copies
        FROM books
        GROUP BY category
        ORDER BY copies DESC;
        """
    )
    st.bar_chart(cat_df.set_index("category"))

# ---------------- TAB 2: BORROW / RETURN ----------------
with tab_borrow:
    left, right = st.columns(2)

    with left:
        st.subheader("Issue New Loan (INSERT)")
        members_df = read_df("SELECT member_id, full_name FROM members")
        books_df = read_df("SELECT book_id, title FROM books")

        member_choice = st.selectbox(
            "Member",
            options=members_df["member_id"].tolist(),
            format_func=lambda x: members_df.loc[members_df["member_id"] == x, "full_name"].values[0],
        )
        book_choice = st.selectbox(
            "Book",
            options=books_df["book_id"].tolist(),
            format_func=lambda x: books_df.loc[books_df["book_id"] == x, "title"].values[0],
        )
        borrowed_on = st.date_input("Borrowed On", value=date.today())
        due_on = st.date_input("Due On", value=date.today() + timedelta(days=14))

        if st.button("Create Loan", type="primary"):
            try:
                with get_conn() as conn:
                    conn.execute(
                        "INSERT INTO loans (member_id, book_id, borrowed_on, due_on) VALUES (?, ?, ?, ?)",
                        (member_choice, book_choice, borrowed_on.isoformat(), due_on.isoformat()),
                    )
                st.success("Loan recorded successfully.")
                st.rerun()
            except sqlite3.IntegrityError as e:
                st.error(f"Database rejected the insert: {e}")

    with right:
        st.subheader("Mark Book Returned (UPDATE)")
        open_loans = read_df(
            """
            SELECT l.loan_id, m.full_name || ' — ' || b.title AS label
            FROM loans l
            JOIN members m ON m.member_id = l.member_id
            JOIN books b   ON b.book_id   = l.book_id
            WHERE l.returned_on IS NULL;
            """
        )
        if open_loans.empty:
            st.info("No active loans to return.")
        else:
            loan_to_return = st.selectbox(
                "Active Loan",
                options=open_loans["loan_id"].tolist(),
                format_func=lambda x: open_loans.loc[open_loans["loan_id"] == x, "label"].values[0],
            )
            if st.button("Mark Returned"):
                with get_conn() as conn:
                    conn.execute(
                        "UPDATE loans SET returned_on = ? WHERE loan_id = ?",
                        (date.today().isoformat(), loan_to_return),
                    )
                st.success("Book marked as returned.")
                st.rerun()

# ---------------- TAB 3: CONSTRAINT TEST ----------------
with tab_constraint:
    st.subheader("Prove Integrity Rules Work")
    st.write("Click below to intentionally violate a database rule during your presentation:")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Test UNIQUE (Duplicate Email)"):
            try:
                with get_conn() as conn:
                    conn.execute(
                        "INSERT INTO members (full_name, email) VALUES (?, ?)",
                        ("Duplicate User", "ayesha@example.com"),
                    )
            except sqlite3.IntegrityError as e:
                st.error(f"Blocked by DB constraint: {e}")

    with c2:
        if st.button("Test CHECK (Negative Stock)"):
            try:
                with get_conn() as conn:
                    conn.execute(
                        "INSERT INTO books (title, author, category, total_copies) VALUES (?, ?, ?, ?)",
                        ("Bad Book", "Unknown", "CS", -5),
                    )
            except sqlite3.IntegrityError as e:
                st.error(f"Blocked by DB constraint: {e}")