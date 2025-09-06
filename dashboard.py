import streamlit as st
import requests
import pandas as pd
import time

API_URL = "http://127.0.0.1:5000/logs"

st.title("Meter Telemetry Dashboard")

while True:
    r = requests.get(API_URL)
    data = r.json()
    
    if data:
        df = pd.DataFrame(data)
        st.dataframe(df) 
        st.line_chart(df["Reading"].apply(lambda x: x["energy_kwh"]))
    
    time.sleep(5)  
