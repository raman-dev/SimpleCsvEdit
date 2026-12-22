import streamlit as st
import pandas as pd
import sys 

filepath_0 = "td_activity/csvs/accountactivity_2024.csv"
filepath_1 = "td_activity/csvs/accountactivity_2025.csv"
filepath_2 = "td_activity/csvs/accountactivity_2026.csv"

"""
    how do I want to pass csvs to the program?

    

"""

# df = pd.read_csv()
# st.write("Hello")
st.write(sys.argv[1:])
df = pd.DataFrame({
    'first':range(0,15),
    'second':range(0,15)
})

if len(sys.argv) >= 1:
    #do what?
    #only support multi files or single path 
    #or take all csvs and join to a single df
    
    fpath = sys.argv[0]
    csvDf = pd.read_csv(fpath,delimiter=",",header=0)


st.write(df)
