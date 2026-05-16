import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import sqlite3

import database
import weather_service
import soil_math
import mower_brain

# 1. Config for Mobile Layout
st.set_page_config(page_title="Smart Mower", page_icon="🌱", layout="centered")

st.title("🌱 St. James Mower Advisor")
st.caption("Data-driven cutting schedules tailored for Minnesota cool-season lawns.")

# Initialize the background database
database.init_database()

# 2. Fetch Data
@st.cache_data(ttl=900) # Caches data for 15 mins to keep app super snappy
def load_all_lawn_data():
    historical, live = weather_service.get_weather_data()
    dryness = soil_math.calculate_soil_dryness(historical)
    return historical, live, dryness

try:
    historical_weather, live_weather, dryness = load_all_lawn_data()
    
    # Get Current Cut Advice
    current_height, warning = mower_brain.calculate_cut_height(
        soil_dryness=dryness,
        time_of_day=live_weather['time_of_day'],
        current_temp=live_weather['current_temp'],
        cloud_cover=live_weather['cloud_cover'],
        is_raining=live_weather['is_raining']
    )
    
    # 3. Mobile KPI Cards
    col1, col2 = st.columns(2)
    col1.metric("Current Temp", f"{live_weather['current_temp']}°F")
    col2.metric("Soil Dryness", f"{dryness} / 10")
    
    if warning:
        st.warning(warning)
        
    st.subheader(f"Recommended Height: {current_height}\"")
    
    st.markdown("---")
    
    # 4. Interactive Timeframe Filter
    st.subheader("🔮 Cutting Forecast Timeline")
    timeframe = st.radio(
        "Choose Forecast View:",
        ["Next 12 Hours (Hourly)", "Next 36 Hours (Every 3 Hours)"],
        horizontal=True
    )
    
    # Build Forecast Dataframe
    forecast_list = live_weather['hourly_forecast']
    chart_data = []
    
    for idx, slot in enumerate(forecast_list):
        # Calculate predicted height for future hours
        pred_height, _ = mower_brain.calculate_cut_height(
            soil_dryness=dryness, # Using current computed rolling dryness baseline
            time_of_day=slot['time'].hour,
            current_temp=slot['temp'],
            cloud_cover=slot['cloud_cover'],
            is_raining=slot['is_raining']
        )
        chart_data.append({
            "Time": slot['time'].strftime("%I %p (%a)"),
            "Cut Height (in)": pred_height,
            "Temperature (°F)": slot['temp'],
            "Index": idx
        })
        
    df = pd.DataFrame(chart_data)
    
    # Apply user layout filters
    if timeframe == "Next 12 Hours (Hourly)":
        df = df.iloc[:12]
    else:
        df = df.iloc[::3].iloc[:12] # Grab every 3rd slot for 36 hours
        
    # 5. Dual Axis Combo Chart (Bars = Height, Line = Temp)
    fig = go.Figure()
    
    # Add Bars for Cut Height
    fig.add_trace(go.Bar(
        x=df["Time"],
        y=df["Cut Height (in)"],
        name="Cut Height",
        marker_color="#2ecc71",
        yaxis="y1",
        hovertemplate="%{y}\" Cut"
    ))
    
    # Add Line for Temp
    fig.add_trace(go.Scatter(
        x=df["Time"],
        y=df["Temperature (°F)"],
        name="Temp (°F)",
        mode="lines+markers",
        line=dict(color="#e74c3c", width=3),
        yaxis="y2",
        hovertemplate="%{y}°F"
    ))
    
    # Style Layout elegantly for mobile screens
    fig.update_layout(
        margin=dict(l=20, r=20, t=20, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis=dict(
            title="Cut Height (Inches)",
            titlefont=dict(color="#2ecc71"),
            tickfont=dict(color="#2ecc71"),
            range=[2.0, 5.0]
        ),
        yaxis2=dict(
            title="Temperature (°F)",
            titlefont=dict(color="#e74c3c"),
            tickfont=dict(color="#e74c3c"),
            overlaying="y",
            side="right"
        ),
        xaxis=dict(tickangle=-45),
        height=380
    )
    
    st.plotly_chart(fig, use_container_width=True)

except Exception as e:
    st.error(f"App connection delay or error: {e}")