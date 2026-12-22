import streamlit as st
import pandas as pd
import sys 

st.set_page_config(layout="wide") 

# st.write(sys.argv)
if len(sys.argv) > 1:
    #do what?
    #only support multi files or single path 
    #or take all csvs and join to a single df
    
    fpath = sys.argv[1]
    st.write(f'Reading file: {fpath}')
    csv_df = pd.read_csv(fpath,header=0)
    """
    Removed any deposits and withdraws more than 1000

    create a dataframe like this 
        date     deposit     withdraw
        2026 01    some_val   some_val
        2026 02     
        2026 03
         .
         .
         .

    """
    csv_df = csv_df.query('deposit < 1000 | withdraw < 1000 ')
    # st.dataframe(csv_df.groupby(['date']))
    deposits = csv_df[['date','deposit']].dropna()
    withdraws = csv_df[['date','withdraw']].dropna()
    monthly_deposits = deposits#sum the deposits for each yyyy-mm
    st.table(deposits)
    
    st.bar_chart(
        
        data=pd.DataFrame({
            'date':csv_df['date'],
            'deposit':csv_df['deposit'],
            'withdraw':csv_df['withdraw']
        }),
        # width="stretch",
        x='date',
        color=["green","red"]
        # y='deposit'
    )
    """
    Net deposits\n
    Net withdrawals

        per month 
            deposits
            withdrawals 
            net change 
        
        per week
            deposits
            withdrawals 
            net change
    """
