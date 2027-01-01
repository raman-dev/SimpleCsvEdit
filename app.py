import streamlit as st
import altair as alt
import pandas as pd
import sys
from datetime import datetime

from pathlib import Path
from os import listdir, getcwd
from os.path import isfile, join

from enum import Enum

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


class TimeScale(Enum):
    """Docstring for TimeScale."""
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


@st.cache_data
def getNetDataFrameByTimeScale(dataframe, timeScale: TimeScale):
    # year,monthly,weekly
    groupFunc = None
    match timeScale:
        case TimeScale.MONTHLY:
            groupFunc = lambda x: datetime(x.year,x.month,1)
        case TimeScale.YEARLY:
            groupFunc = lambda x: datetime(x.year,12,31)

    net_df = dataframe[["date", "deposit", "withdraw"]].set_index("date")
    net_df = net_df.groupby(by=groupFunc).sum()  # add all deposits and withdraws for selected timescale
    net_df["net"] = net_df["deposit"] - net_df["withdraw"]
    return net_df


def showBarNetChart(df, chartTitle="",chartStretch=False):
    hover = alt.selection_point(
        fields=["date"], on="mouseover", nearest=True, empty=False
    )

    predicate = alt.datum.net > 0
    color = alt.when(predicate).then(alt.value("green")).otherwise(alt.value("darkred"))
    chart = (
        alt.Chart(df, title=chartTitle)
        .mark_bar(size=15)
        .encode(
            x=alt.X("date:T", axis=alt.Axis(title="Date")),
            y=alt.Y("net:Q", axis=alt.Axis(title="", format="$,.0f")),
            color=color,
        )
    )

    text = (
        alt.Chart(df)
        .mark_text(dy=alt.expr(alt.expr.if_(alt.datum.net >= 0, -7, 12)), color="white")
        .encode(
            x="date:T",
            y="net:Q",
            text=alt.Text("net:Q", format="$,.0f"),
        )
    )

    tooltips = (
        alt.Chart(df)
        .mark_rule()
        .encode(
            x=alt.X(
                "date:T",
                axis=alt.Axis(title="Date", format="%b %Y"),
            ),
            y="net:Q",
            opacity=alt.condition(hover, alt.value(0.3), alt.value(0)),
            tooltip=[
                alt.Tooltip("date:T", title="Date", format="%b %Y"),
                alt.Tooltip("net:Q", title="$"),
            ],
        )
        .add_params(hover)
    )

    data_layer = chart + text + tooltips

    st.altair_chart(data_layer, width="stretch" if chartStretch else "content")

def getGreenRedMarkdwonFromVal(val):
    if val >= 0:
        return f":green-badge[\u2191 ${val:.2f}]"
    return f":red-badge[\u2193 ${abs(val):.2f}]"

def showYearlyChange(df):
    
    yearlyNetRaw = getNetDataFrameByTimeScale(dataframe=df, timeScale=TimeScale.YEARLY)
    yearlyNet = yearlyNetRaw.reset_index(drop=True)
    yearlyNet["date"] = pd.to_datetime(yearlyNetRaw.index)

    graphCol, tableCol = st.columns(2)
    
    with graphCol.card(label="Overall Yearly Net"):
        showBarNetChart(yearlyNet,chartStretch=True)
    with tableCol:
        st.subheader("Overall Yearly Net Table")
        yearlyNet.columns = yearlyNet.columns.str.title()
        
        yearlyNet['Net'] = yearlyNet['Net'].apply(lambda x: getGreenRedMarkdwonFromVal(x))
        yearlyNet['Date'] = yearlyNet['Date'].apply(lambda x: x.strftime("%Y"))
        yearlyNet['Deposit'] = yearlyNet['Deposit'].apply(lambda x: f'+{x:.2f}')
        yearlyNet['Withdraw'] = yearlyNet['Withdraw'].apply(lambda x: f'-{x:.2f}')
        
        yearlyNet = yearlyNet[['Date','Deposit','Withdraw','Net']]
        st.table(yearlyNet)

def showMonthlyChange(df):
    monthly_net = getNetDataFrameByTimeScale(df, TimeScale.MONTHLY)

    monthlyNetBarChartInput = pd.DataFrame(monthly_net["net"]).reset_index(drop=True)
    monthlyNetBarChartInput["date"] = monthly_net["net"].index
    showBarNetChart(monthlyNetBarChartInput, "Overall Monthly Net",chartStretch=True)

@st.fragment
def showExpenseTables(df,n):
    """
    Purpose: n
    """
    
    net = df[["vendor", "withdraw", "deposit"]]
    net = net.set_index("vendor")
    net = net.groupby("vendor").sum()
    net["net"] = net["deposit"] - net["withdraw"]#net change
    net['count']=df['vendor'].value_counts()#frequency

    freqCol,maxExpCol = st.columns(2)

    netCount = net[['net','count']]
    nFrequent = netCount.nlargest(n,['count'])
    nLargestExpense = netCount.nsmallest(n,['net'])
    
    with freqCol.card(label="Overall Most Frequent Expenses"):
        st.table(nFrequent)

    with maxExpCol.card(label="Overall Largest Expenses"):
        st.table(nLargestExpense)
    

def showAvgCardByTimeFrame(col,yearDataFrame,timeScale: TimeScale,startDate:datetime=None,endDate:datetime=None):
    periods = 0
    periodName = timeScale.value.title()

    match timeScale:
        case TimeScale.MONTHLY:
            periods = 12 
        case TimeScale.WEEKLY:
            periods = 52

    if not startDate is None and not endDate is None and type(startDate) == datetime and type(endDate) == datetime:
        #change period calculation depending on time scale 
        #calculate months elapsed between startDate to endDate
        # ay-am-ad
        # by-bm-bd
        if startDate.year == endDate.year:
            if timeScale == TimeScale.MONTHLY:
                periods = endDate.month - startDate.month
            else:
                diff = endDate - startDate
                periods = diff.days // 7 
        else:
            if timeScale == TimeScale.MONTHLY:
                periods = endDate.month + (12 - startDate.month) + (endDate.year - startDate.year - 1) * 12
            else:
                #weekly is going to be what?
                diff = endDate - startDate
                #using datetime subtraction you need to do seconds to weeks and months conversion
                #better way?
                #
                periods = diff.days // 7
        periods = max(1,periods)
    with col.card(f"{periodName} Averages"):
        # t = getNetDataFrameByTimeScale(csv_df,TimeScale.MONTHLY)
        withdrawAvg = yearDataFrame['withdraw'].sum() // periods
        depositAvg = yearDataFrame['deposit'].sum() // periods
        netAvg = yearDataFrame['net'].sum() // periods

        # st.write(withdrawAvg)
        # st.write(depositAvg)
        # st.write(netAvg)

        a,b = st.columns(2)
        with a:
            with st.container(gap=None):
                st.write("Deposit ")
                st.write(getGreenRedMarkdwonFromVal(depositAvg))
        with b:
            with st.container(gap=None):
                st.write("Withdraw")
                st.write(getGreenRedMarkdwonFromVal(-withdrawAvg))
        st.divider(gap=None)
        a,b = st.columns(2)
        with a:
            st.write(f"{periodName} Net: ")
        with b:
            st.write(getGreenRedMarkdwonFromVal(netAvg))

def summaryByTimeRange(dfIn,startDate: datetime,endDate: datetime):
    #filter the df by startDate,endDate
    #how do i want to parse dates?
    if startDate is None or type(startDate) != datetime:
        raise ValueError("startDate must be of type datetime and must not be None")
    if endDate is None or type(endDate) != datetime:
        raise ValueError("endDate must be of type datetime and must not be None")

    df = dfIn[(dfIn['date'] >= startDate) & (dfIn['date'] <= endDate)]

    title = ""
    if endDate.year == startDate.year:
        title = f"Year {endDate.year}"
    else:
        title = f"Overall from {startDate.year} to {endDate.year}"
    with st.card(title):
        #this year
        yearly,monthly,weekly= st.columns(3)
        #yearly metric does what
        #total deposit total withdraw on the year
        #net if positve should be green if negative red
        with yearly.card(f"Yearly"):
            lydf = getNetDataFrameByTimeScale(df,TimeScale.YEARLY)
            yearDataFrame = lydf[(lydf.index >= startDate) & (lydf.index <= max(endDate,lydf.index.max()))]
            # st.write(lydf)
            # yearDataFrame = lydf.loc[lydf.index.max()]
            st.metric("Net",f"${yearDataFrame['net'].mean():.2f}")
        
        showAvgCardByTimeFrame(monthly,yearDataFrame,TimeScale.MONTHLY,startDate,endDate)
        showAvgCardByTimeFrame(weekly,yearDataFrame,TimeScale.WEEKLY,startDate,endDate)
        
        ratio = yearDataFrame['deposit'].mean() / yearDataFrame['withdraw'].mean()
        st.metric("Deposit : Withdraw Ratio",f"$1 : ${(1/ratio):.2f}",
                    border=True,
                    width="content")
    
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
    #Removed any deposits and withdraws more than 1000
    """
    Notes   

        create a dataframe like this 
        date     deposit     withdraw
        2026 01    some_val   some_val
        2026 02     
        2026 03

        ----------------- 
        year(most recent submitted)   | monthly avg      | weekly avg
        deposit | withdraw            | deposit  exp     | deposit  exp 
        net: + $some_dollar amount    | avg_m    avg_m   | avg_w    avg_w

        overall(from submitted data)                       
        avg yearly                    |monthly avg       |weekly avg
        deposit withdraw              |deposit exp       |avg_w  avg_w
        net:                                              

        graph of what?

        this year monthly net if positive green bar 
                            if negative  red   bar

        weekly, yearly


        startDate, endDate 


    """

    csv_df = csv_df[(csv_df['deposit'] < 1000) | (csv_df['withdraw'] < 1000)]
    csv_df["date"] = pd.to_datetime(csv_df["date"])  # convert str to datetime objects

    mostRecentYear = csv_df["date"].max().to_pydatetime()
    leastRecentYear = csv_df["date"].min().to_pydatetime()
    st.write(leastRecentYear)
    st.write(mostRecentYear)
    """
        get lowest date with mostRecentYear 

    """
    # csv_df["date"].
    mostRecentYearEarliestDate = csv_df['date'].where(
            cond=lambda x: x.dt.year == mostRecentYear.year
        ).dropna().min().to_pydatetime()

    summaryByTimeRange(csv_df,mostRecentYearEarliestDate,mostRecentYear)
    summaryByTimeRange(csv_df,leastRecentYear,mostRecentYear)
    # with st.card(f"{mostRecentYear.year}"):
    #     #this year
    #     yearly,monthly,weekly= st.columns(3)
    #     #yearly metric does what
    #     #total deposit total withdraw on the year
    #     #net if positve should be green if negative red
    #     with yearly.card(f"Yearly"):
    #         # latestYearDF = csv_df.query(f"date.dt.year >= {mostRecentYear.year}")
    #         lydf = getNetDataFrameByTimeScale(csv_df,TimeScale.YEARLY)
    #         yearDataFrame = lydf.loc[lydf.index.max()]

    #         st.metric("Net",f"${yearDataFrame['net']}",yearDataFrame['deposit']-yearDataFrame['withdraw'])
    #     showAvgCardByTimeFrame(monthly,yearDataFrame,TimeScale.MONTHLY)
    #     showAvgCardByTimeFrame(weekly,yearDataFrame,TimeScale.WEEKLY)
    #     ratio = yearDataFrame['deposit'] / yearDataFrame['withdraw']
    #     st.metric("Deposit : Withdraw Ratio",f"$1 : ${(1/ratio):.2f}",
    #               border=True,
    #               width="content")
        
    #overall

    showMonthlyChange(csv_df)
    showYearlyChange(csv_df)
    dateRange = st.date_input("Date Range",value=(leastRecentYear,mostRecentYear),min_value=leastRecentYear,max_value=mostRecentYear)
    st.write(dateRange)
    st.divider()
    #Find the top 5 most frequent expenses overall
    nMost = st.slider("N Most Frequent/Largest",
                      width=320,
                      min_value=3,
                      max_value=10,
                      value=5)
    showExpenseTables(csv_df,nMost)
    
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
