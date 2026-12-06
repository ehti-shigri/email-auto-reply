"""
config.py - all the settings of the project live here.
Change a value here and the whole project follows.
"""
import os
from pathlib import Path

# Read the .env file (if there is one) so the API key stays out of the code.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ---- Data files ----------------------------------------------------------
BASE_DIR = Path(__file__).parent
PRODUCTS_CSV = BASE_DIR / "data" / "products_clean.csv"
EMAILS_CSV = BASE_DIR / "data" / "emails_clean.csv"

# ---- AI models -----------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
if not GEMINI_API_KEY:
    try:
        import streamlit as st
        GEMINI_API_KEY = str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")   # change here if Google renames it
EMBED_MODEL = "all-MiniLM-L6-v2"

# ---- Product search ------------------------------------------------------
# Similarity goes from 0 (nothing in common) to 1 (identical).
# Below this score we say "no product found" instead of guessing. 0.35 is a
# starting guess: test it with real emails and adjust.
MIN_MATCH_SCORE = 0.35

# ---- Store settings ------------------------------------------------------
STORE_NAME = os.getenv("STORE_NAME", "our outdoor gear store")
