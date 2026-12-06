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

import config

st.set_page_config(page_title="AI Email Auto-Reply", page_icon="📧", layout="wide")

# Load the pipeline. If something is wrong (missing CSV, missing package...) show it nicely.
try:
    import email_engine as engine
except Exception as error:
    st.error(f"Could not start the pipeline: {error}")
    st.stop()

# Sidebar: the API key can be typed here, so no .env file is needed to try the app.
st.sidebar.title("⚙️ Settings")
api_key = st.sidebar.text_input("Gemini API key", value=config.GEMINI_API_KEY, type="password",
                                help="Free key: aistudio.google.com/app/apikey")
engine.set_api_key(api_key)
st.sidebar.caption(f"Model: {config.GEMINI_MODEL}")

# session_state remembers values between button clicks
if "history" not in st.session_state:
    st.session_state.history = []

st.title("📧 AI Email Auto-Reply")
st.caption(f"{len(engine.emails)} emails  •  {len(engine.products)} products  •  "
           "every reply is a DRAFT: read and edit it before sending")


def generate(key, email_text):
    """Run the pipeline and remember the result under `key`."""
    try:
        with st.spinner("Thinking..."):
            result = engine.process_email(email_text)
    except Exception as error:
        st.error(f"The AI call failed: {error}")
        return
    st.session_state[f"result_{key}"] = result
    st.session_state[f"reply_{key}"] = result["reply"]      # fills the text box


def products_table(product_list):
    return pd.DataFrame([
        {"ID": p["product_id"], "Product": p["name"], "Price ($)": p["price"], "In stock": p["stock"]}
        for p in product_list
    ])


def show_result(key, email_id):
    """Show the analysis and the editable reply for the result stored under `key`."""
    result = st.session_state.get(f"result_{key}")
    if result is None:
        return

    # Streamlit forgets a text box while it is not on screen (for example when you look
    # at another email). If that happened, fill the box again with the generated reply.
    if f"reply_{key}" not in st.session_state:
        st.session_state[f"reply_{key}"] = result["reply"]

    st.divider()
    st.markdown(f"**Email type:** {result['category']}")

    if result["products"]:
        st.dataframe(products_table(result["products"]), hide_index=True)
        how = result["found_by"]
        if how == "similarity search":
            how += f" (score {result['score']:.2f}, check it is the right product)"
        st.caption(f"Found by: {how}")
        for p in result["products"]:
            wanted = result["quantities"].get(p["product_id"])
            if wanted and wanted > p["stock"]:
                st.warning(f"Customer wants {wanted} x {p['name']} but only {p['stock']} in stock.")
            elif p["stock"] <= config.LOW_STOCK_LIMIT:
                st.info(f"{p['name']}: low stock ({p['stock']} left).")
    else:
        st.caption("No product named in this email.")

    if result["related"]:
        with st.expander("Related products the AI could suggest"):
            st.dataframe(products_table(result["related"]), hide_index=True)

    for warning in result["warnings"]:
        st.error(warning)

    st.markdown("**Reply (edit before saving):**")
    reply = st.text_area("Reply", key=f"reply_{key}", height=280, label_visibility="collapsed")

    col1, col2 = st.columns(2)
    if col1.button("💾 Save to history", key=f"save_{key}"):
        st.session_state.history.append({
            "Time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Email ID": email_id,
            "Customer email": result["email_text"],      # the email the reply was made from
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
    choices = [f"{row.email_id} - {row.subject}" for row in engine.emails.itertuples()]
    chosen = st.selectbox("Choose an email", choices)
    row = engine.emails.iloc[choices.index(chosen)]
    email_text = f"{row['subject']}\n{row['message']}"

    st.text_area("Customer message", value=email_text, height=170, disabled=True,
                 key=f"message_{row['email_id']}")

    if st.button("✨ Generate reply", type="primary", key=f"generate_{row['email_id']}"):
        generate(row["email_id"], email_text)
    show_result(row["email_id"], row["email_id"])

# ---------------- Tab 2: Write an email ----------------
with tab_write:
    new_email = st.text_area("Paste or type a customer email", height=200, key="new_email",
                             placeholder="Hi, I would like to order 2 Rain Shell Jackets ...")
    if st.button("✨ Generate reply", type="primary", key="generate_new"):
        if new_email.strip():
            generate("new", new_email.strip())
        else:
            st.warning("Please write an email first.")
    show_result("new", "NEW")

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
