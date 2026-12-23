import streamlit as st
import pandas as pd
import sys 
from datetime import datetime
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
    

    """
    csv_df = csv_df.query('deposit < 1000 | withdraw < 1000 ')
    # st.dataframe(csv_df.groupby(['date']))
    deposits = csv_df[['date','deposit']].dropna()
    withdraws = csv_df[['date','withdraw']].dropna()
    deposits = deposits.set_index('date')
    withdraws = withdraws.set_index('date')
    # st.table(deposits)
    monthly_deposits = deposits.groupby(lambda x: x[:-3]).sum()#datetime.fromisoformat(x).strftime("%B"))#sum the deposits for each yyyy-mm
    monthly_withdraws = withdraws.groupby(lambda x: x[:-3]).sum()
    
    both = csv_df[['date','deposit','withdraw']].set_index('date')
    monthly_both = both.groupby(lambda x: x[:-3]).sum()
    monthly_both['net'] = monthly_both['deposit'] - monthly_both['withdraw']
    st.table(monthly_both)
        
    st.bar_chart(
        data=pd.DataFrame({
            'date': monthly_both.index,
            'deposit':monthly_deposits['deposit'],
            'withdraw':monthly_withdraws['withdraw'],
            'net':monthly_both['net']
        }),
        x='date',
        color=["#3377dd","#ff0000","#00ff00"]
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
