"""
app.py - the Streamlit website.      Start it with:   streamlit run app.py

Tabs:
  1. Inbox          -> pick an email from the CSV, generate a reply
  2. Write an email -> type any new email, generate a reply
  3. History        -> saved replies, download as CSV
"""
from datetime import datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="AI Email Auto-Reply", page_icon="📧", layout="wide")

# Load the pipeline. If something is wrong (no API key, missing CSV...) show it nicely.
try:
    import main
except Exception as error:
    st.error(f"Could not start the pipeline: {error}")
    st.stop()

# session_state remembers values between button clicks
if "history" not in st.session_state:
    st.session_state.history = []

st.title("📧 AI Email Auto-Reply")
st.caption(f"{len(main.emails)} emails  •  {len(main.products)} products  •  "
           "every reply is a DRAFT: read and edit it before sending")


def generate(key, email_text):
    """Run the pipeline and remember the result under `key`."""
    try:
        with st.spinner("Thinking..."):
            result = main.process_email(email_text)
    except Exception as error:
        st.error(f"The AI call failed: {error}")
        return
    st.session_state[f"result_{key}"] = result
    st.session_state[f"reply_{key}"] = result["reply"]      # fills the text box


def show_result(key, email_id, email_text):
    """Show the analysis and the editable reply for the result stored under `key`."""
    result = st.session_state.get(f"result_{key}")
    if result is None:
        return

    st.divider()
    st.markdown(f"**Email type:** {result['category']}")

    if result["products"]:
        table = pd.DataFrame([
            {"ID": p["product_id"], "Product": p["name"], "Price ($)": p["price"], "In stock": p["stock"]}
            for p in result["products"]
        ])
        st.dataframe(table, hide_index=True)
        how = result["found_by"]
        if how == "similarity search":
            how += f" (score {result['score']:.2f}, check it is the right product)"
        st.caption(f"Found by: {how}")
    else:
        st.caption("No product found in this email.")

    for warning in result["warnings"]:
        st.error(warning)

    st.markdown("**Reply (edit before saving):**")
    reply = st.text_area("Reply", key=f"reply_{key}", height=280, label_visibility="collapsed")

    col1, col2 = st.columns(2)
    if col1.button("💾 Save to history", key=f"save_{key}"):
        st.session_state.history.append({
            "Time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Email ID": email_id,
            "Customer email": email_text,
            "Type": result["category"],
            "Warnings": " | ".join(result["warnings"]),
            "Reply": reply,
        })
        st.success("Saved! See the History tab.")
    col2.download_button("⬇️ Download reply (.txt)", data=reply,
                         file_name=f"reply_{email_id}.txt", key=f"download_{key}")


tab_inbox, tab_write, tab_history = st.tabs(["📥 Inbox", "✍️ Write an email", "📜 History"])

# ---------------- Tab 1: Inbox ----------------
with tab_inbox:
    choices = [f"{row.email_id} - {row.subject}" for row in main.emails.itertuples()]
    chosen = st.selectbox("Choose an email", choices)
    row = main.emails.iloc[choices.index(chosen)]
    email_text = f"{row['subject']}\n{row['message']}"

    st.text_area("Customer message", value=email_text, height=170, disabled=True,
                 key=f"message_{row['email_id']}")

    if st.button("✨ Generate reply", type="primary", key=f"generate_{row['email_id']}"):
        generate(row["email_id"], email_text)
    show_result(row["email_id"], row["email_id"], email_text)

# ---------------- Tab 2: Write an email ----------------
with tab_write:
    new_email = st.text_area("Paste or type a customer email", height=200, key="new_email",
                             placeholder="Hi, I would like to order 2 Rain Shell Jackets ...")
    if st.button("✨ Generate reply", type="primary", key="generate_new"):
        if new_email.strip():
            generate("new", new_email.strip())
        else:
            st.warning("Please write an email first.")
    show_result("new", "NEW", new_email.strip())

# ---------------- Tab 3: History ----------------
with tab_history:
    if not st.session_state.history:
        st.info("Nothing saved yet. Generate a reply and click 'Save to history'.")
    else:
        history_df = pd.DataFrame(st.session_state.history)
        st.dataframe(history_df, hide_index=True)
        c1, c2 = st.columns(2)
        c1.download_button("⬇️ Download all as CSV",
                           data=history_df.to_csv(index=False).encode("utf-8-sig"),
                           file_name="saved_replies.csv", mime="text/csv")
        if c2.button("🗑️ Clear history"):
            st.session_state.history = []
            st.rerun()
