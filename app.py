import streamlit as st
import pandas as pd

filepath_0 = "td_activity/csvs/accountactivity_2024.csv"
filepath_1 = "td_activity/csvs/accountactivity_2025.csv"
filepath_2 = "td_activity/csvs/accountactivity_2026.csv"

"""
    how do I want to pass csvs to the program?

    

"""

df = pd.read_csv("td_activity/testInputFile.csv")
# st.write("Hello")
st.write(df)
