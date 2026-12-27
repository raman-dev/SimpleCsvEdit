import streamlit as st
import altair as alt
import pandas as pd
import sys
from datetime import datetime

from pathlib import Path
from os import listdir, getcwd
from os.path import isfile, join

st.set_page_config(layout="wide")


def noInputEnd():
    st.warning("No files or folder specified")
    st.stop()


def validateInputs():
    argCount = len(sys.argv)
    fpath = sys.argv[1]
    # if one arg then check is file or dir
    # if more than one collect
    # st.write(sys.argv)
    csvFiles = []
    p = Path(fpath)
    # check if fpath is parent directory
    isDirectory = p.is_dir() or getcwd().split("\\")[-1] == fpath or fpath == "."
    if argCount > 1 and isDirectory:
        if (
            p.is_dir() == False or fpath == "."
        ):  # then it is curr directory with relative path
            fpath = getcwd()
        print("------CSV FILES------")
        for fname in listdir(fpath):
            if isfile(fname) and fname[-3:] == "csv":
                print(fname)
                csvFiles.append(join(fpath, fname))

        print("------END------------")
    else:
        for i in range(1, argCount):
            if Path(sys.argv[i]).is_file() and sys.argv[i][-3:] == "csv":
                csvFiles.append(sys.argv[i])

    if csvFiles == []:
        noInputEnd()

    return csvFiles


def getYearlyNet(dataframe, year):
    # get yearly deposit withdraw and net for this year
    df = dataframe.set_index("date")
    yearGroup = df.groupby(lambda x: x[:4])
    # get the group that equals year
    maxYear,maxGroup = (max(yearGroup))#yeargroup impplements iterable

    # net = maxYearGroup['deposit'] - maxYearGroup['withdraw']
    # st.write(maxYearGroup)

from enum import Enum


class TimeScale(Enum):
    """Docstring for TimeScale."""
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"

@st.cache_data
def getNetDataFrameByTimeScale(dataframe,timeScale: TimeScale):
    #year,monthly,weekly
    groupFunc = None 
    match timeScale:
        case TimeScale.MONTHLY:
            groupFunc = lambda x: x[:7]
        case TimeScale.YEARLY:
            groupFunc = lambda x: x[:4]

    
    net_df = csv_df[["date", "deposit", "withdraw"]].set_index("date")
    net_df = net_df.groupby(groupFunc).sum()#add all deposits and withdraws for selected timescale
    net_df['net'] = net_df['deposit'] - net_df['withdraw']
    return net_df

def showBarNetChart(df):
    hover = alt.selection_point(
        fields=["date"], 
        on="mouseover",
        nearest=True,
        empty=False
    )

    predicate = alt.datum.net > 0
    color = alt.when(predicate).then(alt.value("green")).otherwise(alt.value("darkred"))
    chart = (
        alt.Chart(df, title="Monthly Net Change")
        .mark_bar(size=15)
        .encode(
            x=alt.X(
                "date:T",
                axis=alt.Axis(title="Date")
            ), 
            y=alt.Y("net:Q",axis=alt.Axis(title="Net",format="$,.0f")),
            color=color
        )
    )

    
    text= (
        alt.Chart(
            df
        ).mark_text(
            dy=alt.expr(alt.expr.if_(alt.datum.net >= 0, -7, 12)),
            color="white"
        ).encode(
            x="date:T",
            y="net:Q",
            text=alt.Text("net:Q",format='$,.0f'),
        )
    )

    tooltips = (
        alt.Chart(df)
        .mark_rule()
        .encode(
            x="yearmonthdate(date)",
            y="net",
            opacity=alt.condition(hover, alt.value(0.3), alt.value(0)),
            tooltip=[
                alt.Tooltip("date", title="Date"),
                alt.Tooltip("net", title="$")
            ],
        )
        .add_params(hover)
    )

    data_layer = chart + text +tooltips

    st.altair_chart(data_layer, width="stretch")


if len(sys.argv) > 1:
    # do what?
    # only support multi files or single path
    # or take all csvs and join to a single df
    csvFiles = validateInputs()
    # st.write(csvFiles)
    # join the files in dataframes
    csv_df = None
    for file in csvFiles:
        curr_df = pd.read_csv(file, header=0)
        curr_df.columns = curr_df.columns.str.lower()
        curr_df.columns = curr_df.columns.str.strip()
        # st.write(file)
        # st.write(curr_df)
        if csv_df is None:
            csv_df = curr_df
        else:
            csv_df = pd.concat([csv_df, curr_df], ignore_index=True)
        # st.write(csv_df.columns)
        # st.write(csv_df)

    # grab all csvs
    # csv_df = pd.read_csv(fpath,header=0)
    """
    Removed any deposits and withdraws more than 1000

        create a dataframe like this 
            date     deposit     withdraw
            2026 01    some_val   some_val
            2026 02     
            2026 03
    

          ----------------- 
          year(most recent submitted)   | monthly avg      | weekly avg
        | deposit | withdraw            | deposit  exp     | deposit  exp 
          net: + $some_dollar amount    | avg_m    avg_m   | avg_w    avg_w

          overall(from submitted data)                       
          avg yearly                    |monthly avg       |weekly avg
          deposit withdraw              |deposit exp       |avg_w  avg_w
          net:                                              

          graph of what?

          this year monthly net if positive green bar 
                                if negative  red   bar

          weekly, yearly
    """

    csv_df = csv_df.query("deposit < 1000 | withdraw < 1000 ")

    mostRecentYear = csv_df["date"].max().split("-")[0]
    leastRecentYear = csv_df["date"].min().split("-")[0]
    getYearlyNet(csv_df, mostRecentYear)

    monthly_net = getNetDataFrameByTimeScale(csv_df,TimeScale.MONTHLY)
    
    monthlyNetBarChartInput = pd.DataFrame(monthly_net["net"]).reset_index(drop=True)
    monthlyNetBarChartInput["date"] = pd.to_datetime(monthly_net["net"].index)
    showBarNetChart(monthlyNetBarChartInput)
    """
    Find the top 5 most frequent expenses overall
    """
    st.write(csv_df["vendor"].value_counts()[:5])
    net = csv_df[["vendor", "withdraw", "deposit"]]
    net = net.set_index("vendor")
    net = net.groupby("vendor").sum()
    net["net"] = net["deposit"] - net["withdraw"]
    # st.write(net)

    # st.write(net["net"].max())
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
