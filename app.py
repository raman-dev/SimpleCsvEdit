import streamlit as st
import pandas as pd
import sys 
from datetime import datetime

from pathlib import Path
from os import listdir,getcwd
from os.path import isfile,join


# st.set_page_config(layout="wide") 

def noInputEnd():
    st.warning('No files or folder specified')
    st.stop()

def validateInputs():
    argCount = len(sys.argv)
    fpath = sys.argv[1]
    #if one arg then check is file or dir
    #if more than one collect 
    # st.write(sys.argv)
    csvFiles = []
    p = Path(fpath)
    #check if fpath is parent directory
    isDirectory = (p.is_dir() or getcwd().split("\\")[-1] == fpath)
    if argCount > 1 and isDirectory:
        if p.is_dir() == False:#then it is curr directory with relative path
            fpath = getcwd()
        for fname in listdir(fpath):
            if isfile(fname) and fname[-3:] == 'csv':
                print(fname)
                csvFiles.append(join(fpath,fname))
    else:
        for i in range(1,argCount):
            if Path(sys.argv[i]).is_file() and sys.argv[i][-3:] == 'csv':
                csvFiles.append(sys.argv[i])
    
    if csvFiles == []:
        noInputEnd()

    return csvFiles

if len(sys.argv) > 1:
    #do what?
    #only support multi files or single path 
    #or take all csvs and join to a single df
    csvFiles = validateInputs()
    # st.write(csvFiles)
    #join the files in dataframes 
    csv_df = None
    for file in csvFiles:
        curr_df = pd.read_csv(file,header=0)
        curr_df.columns = curr_df.columns.str.lower()
        if csv_df is None:
            csv_df = curr_df
        else:
            csv_df = pd.concat([csv_df,curr_df],ignore_index=True)

    #grab all csvs 
    # csv_df = pd.read_csv(fpath,header=0)
    """
    Removed any deposits and withdraws more than 1000

        create a dataframe like this 
            date     deposit     withdraw
            2026 01    some_val   some_val
            2026 02     
            2026 03
    

    """

    csv_df = csv_df.query('deposit < 1000 | withdraw < 1000 ')
    # st.write(csv_df)
    # st.table(csv_df)
    # st.dataframe(csv_df.groupby(['date']))
    # deposits = csv_df[['date','deposit']].dropna()
    # withdraws = csv_df[['date','withdraw']].dropna()
    # deposits = deposits.set_index('date')
    # withdraws = withdraws.set_index('date')
    # st.table(deposits)
    # monthly_deposits = deposits.groupby(lambda x: x[:-3]).sum()#datetime.fromisoformat(x).strftime("%B"))#sum the deposits for each yyyy-mm
    # monthly_withdraws = withdraws.groupby(lambda x: x[:-3]).sum()
    
    both = csv_df[['date','deposit','withdraw']].set_index('date')
    monthly_net = both.groupby(lambda x: x[:-3]).sum()
    monthly_net['net'] = monthly_net['deposit'] - monthly_net['withdraw']
    # st.table(monthly_both)
        
    st.bar_chart(
        data=pd.DataFrame({
            'date': monthly_net.index,
            'net':monthly_net['net']
        }),
        x='date',
        color=["#3377dd"]
    )

    """
    Find the top 5 most frequent expenses overall
    """
    st.write(csv_df['vendor'].value_counts()[:5])
    net = csv_df[['vendor','withdraw','deposit']]
    net = net.set_index('vendor')
    net = net.groupby('vendor').sum()
    net['net'] = net['deposit'] - net['withdraw']
    st.write(net)

    st.write(net['net'].max())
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
