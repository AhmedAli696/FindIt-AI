"""FindIt AI: a university lost-and-found web application."""

import streamlit as st

from ai_engine import find_matches
from database import add_item, get_items, initialize_database, update_status

st.set_page_config(page_title="FindIt AI", page_icon="🔎", layout="wide")
initialize_database()

st.title("🔎 FindIt AI")
st.caption("AI-powered university Lost & Found system")

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Choose a page",
        ["Dashboard", "Report an Item", "AI Matching", "All Reports"],
    )
    st.divider()
    st.caption("FindIt AI • Python + Streamlit + SQLite + NLP")


if page == "Dashboard":
    st.subheader("Dashboard")
    all_items = get_items()
    lost_count = sum(item["report_type"] == "Lost" for item in all_items)
    found_count = sum(item["report_type"] == "Found" for item in all_items)
    open_count = sum(item["status"] == "Open" for item in all_items)

    col1, col2, col3 = st.columns(3)
    col1.metric("Lost reports", lost_count)
    col2.metric("Found reports", found_count)
    col3.metric("Open reports", open_count)

    st.info("Start by submitting a lost or found item report. The AI Matching page compares open reports.")
    if all_items:
        st.subheader("Latest reports")
        for item in all_items[:5]:
            with st.container(border=True):
                st.write(f"**{item['report_type']}: {item['name']}**")
                st.write(item["description"])
                st.caption(f"{item['category']} • {item['location']} • {item['status']}")
    else:
        st.write("No reports yet. Add a sample report from **Report an Item** to get started.")


elif page == "Report an Item":
    st.subheader("Submit a lost or found report")
    with st.form("item_report_form", clear_on_submit=True):
        report_type = st.radio("Report type", ["Lost", "Found"], horizontal=True)
        name = st.text_input("Item name", placeholder="e.g. Black leather wallet")
        category = st.selectbox(
            "Category",
            ["Wallet", "Electronics", "ID / Documents", "Bag", "Keys", "Books", "Clothing", "Other"],
        )
        description = st.text_area(
            "Description",
            placeholder="Describe its colour, brand, features and any identifying details.",
        )
        location = st.text_input("Location", placeholder="e.g. Central library")
        contact = st.text_input("Contact information", placeholder="Use a university email or safe contact method")
        submitted = st.form_submit_button("Save report", type="primary")

    if submitted:
        if not all(value.strip() for value in [name, description, location, contact]):
            st.error("Please complete every field before submitting.")
        else:
            new_id = add_item(report_type, name, category, description, location, contact)
            st.success(f"Your {report_type.lower()} report was saved. Report ID: {new_id}")


elif page == "AI Matching":
    st.subheader("AI matching engine")
    lost_items = get_items(report_type="Lost", status="Open")
    found_items = get_items(report_type="Found", status="Open")

    if not lost_items:
        st.info("There are no open lost-item reports yet. Add a Lost report first.")
    elif not found_items:
        st.info("There are no open found-item reports yet. Add a Found report first.")
    else:
        lost_options = {
            f"#{item['id']} — {item['name']} ({item['location']})": item
            for item in lost_items
        }
        selected_label = st.selectbox("Select a lost-item report", list(lost_options))
        selected_lost = lost_options[selected_label]

        if st.button("Find possible matches", type="primary"):
            ranked = find_matches(selected_lost, found_items)
            st.write("Results are ranked by textual similarity. A high score is not proof that two reports refer to the same physical item.")
            if not ranked:
                st.warning("No results could be calculated.")
            else:
                for match in ranked:
                    with st.container(border=True):
                        left, right = st.columns([3, 1])
                        left.subheader(f"#{match['id']} — {match['name']}")
                        right.metric("Text similarity", f"{match['similarity']}%")
                        st.write(match["description"])
                        st.caption(f"{match['category']} • {match['location']}")
                        st.write(f"Contact: {match['contact']}")


elif page == "All Reports":
    st.subheader("All reports")
    filter_type = st.selectbox("Filter by type", ["All", "Lost", "Found"])
    filter_status = st.selectbox("Filter by status", ["All", "Open", "Resolved"])
    reports = get_items(
        report_type=None if filter_type == "All" else filter_type,
        status=None if filter_status == "All" else filter_status,
    )

    if not reports:
        st.info("No reports match these filters.")
    else:
        for item in reports:
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                col1.write(f"**#{item['id']} — {item['report_type']}: {item['name']}**")
                col1.write(item["description"])
                col1.caption(f"{item['category']} • {item['location']} • {item['created_at']}")
                col2.write(f"**Status:** {item['status']}")
                col2.write(f"**Contact:** {item['contact']}")
                if item["status"] == "Open":
                    if col2.button("Mark resolved", key=f"resolve_{item['id']}"):
                        update_status(item["id"], "Resolved")
                        st.rerun()

st.divider()
st.caption("FindIt AI is a student project. Similarity scores are suggestions; verify ownership before returning an item.")
