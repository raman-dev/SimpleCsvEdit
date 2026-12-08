import streamlit as st
import pandas as pd

filepath_0 = "td_activity/accountactivity_2024.csv"
filepath_1 = "td_activity/accountactivity_2025.csv"
filepath_2 = "td_activity/accountactivity_2026.csv"

df = pd.read_csv(filepath_2)
# st.write("Hello")
st.write(df)
