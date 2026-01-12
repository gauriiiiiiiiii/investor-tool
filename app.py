import pandas as pd
import streamlit as st

# --- APP CONFIG ---
st.set_page_config(page_title="Investor Tool", layout="wide")

# --- USER AUTHENTICATION ---
USERS_SHEET_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQ9_EaUwVt8tsLXePjZ314RlWDwQKvR7yK2QCNK-7iUE1N0t8GjzpwH7wAT1LcSFo9J7Qqh0-Cz_rM7/pub?gid=0&single=true&output=csv"

@st.cache_data(ttl=300)
def load_users():
    try:
        users_df = pd.read_csv(USERS_SHEET_CSV)
        users_df.columns = [c.strip() for c in users_df.columns]  # clean column names
        users_df = users_df.fillna("")
        # Convert to dictionary: username -> password
        return dict(zip(users_df['username'], users_df['password']))
    except Exception as e:
        st.error("Failed to load user authentication data.")
        st.stop()

USERS = load_users()

st.title("Investor Tool Login")

username = st.text_input("Username")
password = st.text_input("Password", type="password")

if username not in USERS or USERS[username] != password:
    st.warning("Unauthorized access. Please enter valid credentials.")
    st.stop()  # Stop execution if login fails

st.success(f"Welcome, {username}!")

# --- SIDEBAR ---
st.sidebar.header("Company profile")
company_stage = st.sidebar.text_input("Company stage")
company_sector = st.sidebar.text_input("Company sector")
company_region = st.sidebar.text_input("Company region")

# --- INVESTOR DATABASE ---
SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTy_z97oUjwQH91InrHdzGCS6CGrAE3Wde9eruO4CTFVA0zdvJMCXVR2hr77uIwmbnRhkHACdJkMlFs/pub?gid=151653332&single=true&output=csv"

@st.cache_data(ttl=60)
def load_data():
    df = pd.read_csv(SHEET_CSV_URL)
    df.columns = [c.strip() for c in df.columns]  # clean column names
    df = df.fillna("")
    return df

# --- APP ---
st.title("Investor Database")

try:
    df = load_data()

    # SHOW ACTIVE FILTERS
    st.subheader("Active filters")
    st.write("Stage:", company_stage or "Any")
    st.write("Sector:", company_sector or "Any")
    st.write("Region:", company_region or "Any")

    # APPLY FILTERS
    filtered_df = df.copy()

    if company_stage:
        filtered_df = filtered_df[df["Stage"].str.contains(company_stage, case=False)]

    if company_sector:
        filtered_df = filtered_df[df["Sector"].str.contains(company_sector, case=False)]

    if company_region:
        filtered_df = filtered_df[df["Region"].str.contains(company_region, case=False)]

    st.write(f"Showing {len(filtered_df)} of {len(df)} rows")
    st.dataframe(filtered_df, use_container_width=True)

except Exception as e:
    st.error("Failed to load data.")
    st.code(str(e))
