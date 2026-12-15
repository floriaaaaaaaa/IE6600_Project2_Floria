
import streamlit as st
import pandas as pd
import boto3
from io import BytesIO
import plotly.express as px
import textwrap


# Page configuration
st.set_page_config(
    page_title="Weather Insights Dashboard",
    page_icon="☀️",
    layout="wide"
)


# AWS S3 Configuration
BUCKET_NAME = "ie6600-xinduo-2026"
FILE_KEY = "IE6600_Session06_Practice_Dataset.csv"
AWS_REGION = "us-east-1"


# Load data from S3 with caching
@st.cache_data
def load_data_from_s3():

    s3 = boto3.client(
        "s3",
        region_name=AWS_REGION
    )

    response = s3.get_object(
        Bucket=BUCKET_NAME,
        Key=FILE_KEY
    )

    df = pd.read_csv(
        BytesIO(response["Body"].read())
    )

    df["Date"] = pd.to_datetime(df["Date"])

    return df


# =====================================
# 1. Dashboard Introduction
# =====================================

st.title("Weather Insights Dashboard")

st.markdown("""
Explore daily weather conditions in **Boston**, **Seattle**, and **Austin** from **August 1** to **August 7, 2026**.

This dashboard uses the **IE6600 Session 06 Practice Dataset** to interactively explore and compare **temperature and humidity patterns** across the three cities.

""")

st.divider()


# =====================================
# 2. Load Dataset
# =====================================

try:
    df = load_data_from_s3()

    # st.success("Successfully loaded data from AWS S3!")


       # =====================================
    # 3. Weather Highlights
    # =====================================

    # Section title and temperature unit selector
    title_col, unit_col = st.columns([2.2, 1])

    with title_col:
        st.subheader("Weather Highlights")

    with unit_col:
        st.caption("Temperature Unit")
        temperature_unit = st.segmented_control(
            "Temperature Unit",
            options=["°F", "°C"],
            default="°F",
            key="temperature_unit",
            label_visibility="collapsed"
        )

    # Convert temperature based on selected unit
    if temperature_unit == "°C":
        df["TemperatureDisplay"] = (
            df["TemperatureF"] - 32
        ) * 5 / 9
    else:
        df["TemperatureDisplay"] = df["TemperatureF"]

    # Calculate average weather conditions by city
    city_summary = df.groupby("City").agg(
        avg_temperature=("TemperatureDisplay", "mean"),
        avg_humidity=("Humidity", "mean")
    )

    # Identify weather extremes
    warmest_city = city_summary["avg_temperature"].idxmax()
    coolest_city = city_summary["avg_temperature"].idxmin()

    most_humid_city = city_summary["avg_humidity"].idxmax()
    least_humid_city = city_summary["avg_humidity"].idxmin()


    # =====================================
    # Highlights Cards
    # =====================================

    # Create four KPI columns
    col1, col2, col3, col4 = st.columns(4)

    # Card 1: Warmest City
    with col1:
        st.markdown(
            f"""
            <div style="
                background-color: #FFF4E8;
                border: 1px solid #F3DFC5;
                border-radius: 12px;
                padding: 20px;
                min-height: 145px;
            ">
                <div style="font-size: 15px; font-weight: 600;">
                    🌡️ Warmest · {warmest_city}
                </div>
                <div style="
                    font-size: 30px;
                    font-weight: 650;
                    color: #B96A16;
                    margin-top: 16px;
                ">
                    {city_summary.loc[warmest_city, 'avg_temperature']:.1f}{temperature_unit}
                </div>
                <div style="font-size: 13px; color: #95652F;">
                    Average Temperature
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Card 2: Coolest City
    with col2:
        st.markdown(
            f"""
            <div style="
                background-color: #EDF4FF;
                border: 1px solid #D5E3F8;
                border-radius: 12px;
                padding: 20px;
                min-height: 145px;
            ">
                <div style="font-size: 15px; font-weight: 600;">
                    ❄️ Coolest · {coolest_city}
                </div>
                <div style="
                    font-size: 30px;
                    font-weight: 650;
                    color: #3673BD;
                    margin-top: 16px;
                ">
                    {city_summary.loc[coolest_city, 'avg_temperature']:.1f}{temperature_unit}
                </div>
                <div style="font-size: 13px; color: #5279A7;">
                    Average Temperature
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Card 3: Highest Humidity
    with col3:
        st.markdown(
            f"""
            <div style="
                background-color: #EAF7F2;
                border: 1px solid #D0EADF;
                border-radius: 12px;
                padding: 20px;
                min-height: 145px;
            ">
                <div style="font-size: 15px; font-weight: 600;">
                    💧 Highest · {most_humid_city}
                </div>
                <div style="
                    font-size: 30px;
                    font-weight: 650;
                    color: #168665;
                    margin-top: 16px;
                ">
                    {city_summary.loc[most_humid_city, 'avg_humidity']:.1f}%
                </div>
                <div style="font-size: 13px; color: #438B75;">
                    Average Humidity
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Card 4: Lowest Humidity
    with col4:
        st.markdown(
            f"""
            <div style="
                background-color: #FFF0F0;
                border: 1px solid #F2DADA;
                border-radius: 12px;
                padding: 20px;
                min-height: 145px;
            ">
                <div style="font-size: 15px; font-weight: 600;">
                    🌵 Lowest · {least_humid_city}
                </div>
                <div style="
                    font-size: 30px;
                    font-weight: 650;
                    color: #C05D5D;
                    margin-top: 16px;
                ">
                    {city_summary.loc[least_humid_city, 'avg_humidity']:.1f}%
                </div>
                <div style="font-size: 13px; color: #A56C6C;">
                    Average Humidity
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Add observation note
    st.caption(
        "Note: City averages are based on available observations. "
        "Austin has 6 observations, while Boston and Seattle have 7."
    )

    st.divider()
    
    # =====================================
    # Weather Analysis Tabs
    # =====================================

    # Custom styling for tabs
    st.markdown("""
    <style>

    /* Tab container */
    [data-testid="stTabs"] [data-baseweb="tab-list"] {
        display: flex !important;
        justify-content: center !important;
        gap: 14px !important;
        width: 100% !important;
        border-bottom: none !important;
        padding: 8px 0 !important;
    }

    /* Individual tabs */
    [data-testid="stTabs"] button[role="tab"] {

        flex: 1 1 0 !important;
        min-width: 0 !important;
        height: 65px !important;
        padding: 12px 18px !important;
        border: 1.5px solid #D9E0E8 !important;
        border-radius: 12px !important;
        background-color: #FFFFFF !important;
        color: #374151 !important;
        font-size: 19px !important;
        font-weight: 600 !important;
        justify-content: center !important;
        align-items: center !important;
        text-align: center !important;
        transition: all 0.2s ease !important;
    }

    /* Tab text */
    [data-testid="stTabs"] button[role="tab"] p {
        font-size: 19px !important;
        font-weight: 600 !important;
        color: inherit !important;
        text-align: center !important;
    }

    /* Selected tab */
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        background-color: #FFF5F5 !important;
        border: 1.5px solid #D83B4F !important;
        color: #D83B4F !important;
    }

    /* Hover effect */
    [data-testid="stTabs"] button[role="tab"]:hover {
        background-color: #FFF5F5 !important;
        border-color: #D83B4F !important;
        color: #D83B4F !important;
    }

    /* Hide default underline */
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    /* Hide default tab border */
    [data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
    }

    </style>
    """, unsafe_allow_html=True)

    # Create three tabs
    tab_trends, tab_deviation, tab_relationship = st.tabs([
        "Daily Weather Trends",
        "Weather Deviation",
        "Temperature vs. Humidity"
    ])


    # City Color Palette
    CITY_COLORS = {
            "Boston": "#0072B2",
            "Seattle": "#009E73",
            "Austin": "#E69F00"
        }

    # =====================================
    # 4. Line Chart: Daily Weather Trends
    # =====================================

    with tab_trends:
        st.subheader("📈 Daily Weather Trends")

        st.write(
            "Explore daily temperature and humidity changes "
            "across Boston, Seattle, and Austin."
        )

        # Select weather metric and temperature unit
        metric_col, unit_col = st.columns([2, 1])

        with metric_col:
            selected_metric = st.segmented_control(
                "Select Weather Metric",
                options=["🌡️ Temperature", "💧 Humidity"],
                default="🌡️ Temperature",
                key="daily_weather_metric"
            )

        with unit_col:
            if selected_metric == "🌡️ Temperature":
                temperature_unit = st.segmented_control(
                    "Temperature Unit",
                    options=["°F", "°C"],
                    default="°F",
                    key="daily_temperature_unit"
                )
            else:
                st.caption("Humidity is displayed in %")

        if selected_metric == "🌡️ Temperature":
            if temperature_unit == "°C":
                daily_weather = df.copy()
                daily_weather["TemperatureC"] = (
                    daily_weather["TemperatureF"] - 32
                ) * 5 / 9
                y_column = "TemperatureC"
            else:
                daily_weather = df.copy()
                y_column = "TemperatureF"

            y_label = f"Temperature ({temperature_unit})"
            chart_title = "Daily Temperature Trends by City"

        else:
            daily_weather = df.copy()
            y_column = "Humidity"
            y_label = "Humidity (%)"
            chart_title = "Daily Humidity Trends by City"

        # Sort data by date
        daily_weather = daily_weather.sort_values("Date")


        # Create interactive line chart
        fig_line = px.line(
            daily_weather,
            x="Date",
            y=y_column,
            color="City",
            markers=True,
            title=chart_title,
            color_discrete_map=CITY_COLORS
        )

        fig_line.update_layout(
            xaxis_title="Date",
            yaxis_title=y_label,
            hovermode="x unified",
            template="plotly_white",
            legend_title="City"
        )

        # Customize hover information
        fig_line.update_traces(
            hovertemplate=(
                "City: %{fullData.name}<br>"
                "Date: %{x|%b %d, %Y}<br>"
                f"{y_label}: %{{y:.1f}}"
                "<extra></extra>"
            )
        )
        st.plotly_chart(
            fig_line,
            use_container_width=True,
            key="daily_weather_trend"
        )


   
  
    # =====================================
    # 5. Bar Chart: Daily Weather (Z-Score) Comparison
    # =====================================
    with tab_deviation:
        st.subheader("📊 Daily Weather Deviation from City Average")

        st.caption(
            "Compare daily temperature and humidity variations "
            "using Z-score standardization across three cities."
        )

        # =====================================
        # City Weather Summary

        # Calculate city weather averages
        city_summary = df.groupby("City").agg(
            avg_temp_f=("TemperatureF", "mean"),
            avg_humidity=("Humidity", "mean")
        )

        # Convert Fahrenheit to Celsius
        city_summary["avg_temp_c"] = (
            city_summary["avg_temp_f"] - 32
        ) * 5 / 9

        col1, col2, col3 = st.columns(3)

        for col, city in zip(
            [col1, col2, col3],
            ["Boston", "Seattle", "Austin"]
        ):
            with col:
                temp_f = city_summary.loc[city, "avg_temp_f"]
                temp_c = city_summary.loc[city, "avg_temp_c"]
                humidity = city_summary.loc[city, "avg_humidity"]

                html = textwrap.dedent(f"""
                <div style="margin-bottom: 12px;">
                    <div style="font-size: 20px; font-weight: 700; margin-bottom: 12px;">
                        {city}
                    </div>
                    <div style="font-size: 12px; color: #808495; margin-bottom: 4px;">
                        Average Temperature
                    </div>
                    <div style="font-size: 17px; font-weight: 600; margin-bottom: 12px;">
                        {temp_f:.1f}°F / {temp_c:.1f}°C
                    </div>
                    <div style="font-size: 12px; color: #808495; margin-bottom: 4px;">
                        Average Humidity
                    </div>
                    <div style="font-size: 17px; font-weight: 600;">
                        {humidity:.1f}%
                    </div>
                </div>
                """)

                st.markdown(html, unsafe_allow_html=True)

        # =====================================
        # Select weather metric
        selected_deviation_metric = st.segmented_control(
            "Select Weather Metric",
            options=["🌡️ Temperature", "💧 Humidity"],
            default="🌡️ Temperature",
            key="deviation_metric"
        )
        if selected_deviation_metric == "🌡️ Temperature":
            metric_column = "TemperatureF"
        else:
            metric_column = "Humidity"

        # Calculate city-specific mean and standard deviation
        deviation_data = df.copy()

        deviation_data["City_Mean"] = (
            deviation_data.groupby("City")[metric_column]
            .transform("mean")
        )

        deviation_data["City_Std"] = (
            deviation_data.groupby("City")[metric_column]
            .transform(lambda x: x.std(ddof=0))
        )

        # Calculate Z-score
        deviation_data["Z_Score"] = (
            (deviation_data[metric_column] - deviation_data["City_Mean"])
            / deviation_data["City_Std"].replace(0, float("nan"))
        )

        # Sort observations by date
        deviation_data = deviation_data.sort_values("Date")

        # Create grouped bar chart
        fig_deviation = px.bar(
            deviation_data,
            x="Date",
            y="Z_Score",
            color="City",
            barmode="group",
            title=f"Daily {selected_deviation_metric.replace('🌡️ ', '').replace('💧 ', '')} Z-Score by City",
            color_discrete_map=CITY_COLORS,
            custom_data=[
                "City",
                metric_column,
                "City_Mean"
            ]
        )

        # Add zero reference line
        fig_deviation.add_hline(
            y=0,
            line_dash="solid",
            line_color="#B8BEC8",
            line_width=1.2,
            annotation_text="City Average (Z = 0)",
            annotation_position="top left",
            annotation_font_color="#808495"
        )
        
        if selected_deviation_metric == "🌡️ Temperature":
            actual_unit = "°F"
        else:
             actual_unit = "%"
        
        # Customize hover information
        fig_deviation.update_traces(
            hovertemplate=(
                "City: %{customdata[0]}<br>"
                "Date: %{x|%b %d, %Y}<br>"
                f"Actual Value: %{{customdata[1]:.1f}} {actual_unit}<br>"
                f"City Average: %{{customdata[2]:.1f}} {actual_unit}<br>"
                "Z-Score: %{y:.2f}"
                "<extra></extra>"
            )
        )

        # Customize chart layout
        fig_deviation.update_layout(
            xaxis_title="Date",
            yaxis_title="Z-Score (Standard Deviations)",
            legend_title="City",
            template="plotly_white",
            hovermode="x",
            barmode="group",
            bargap=0.5,
            bargroupgap=0,
            height=500
        )

        # Display chart
        st.plotly_chart(
            fig_deviation,
            use_container_width=True,
            key="weather_deviation_chart"
        )

        st.caption(
            "Note: Z-scores are calculated separately for each city. "
            "A positive value indicates above-average conditions, "
            "while a negative value indicates below-average conditions. "
            "Z = 0 represents the city's average."
        )

        ### Daily Weather Deviations from City Averages

        st.markdown("""
            These grouped bar charts illustrate daily temperature and humidity variations relative to each city's average conditions. 
            Z-scores are calculated separately for each city using the mean and standard deviation of its observations. 
            Positive values indicate above-average conditions, while negative values indicate below-average conditions.
            This standardization allows comparisons of relative weather fluctuations across the three cities.
            """)
    

    
    # =====================================
    # 6. scatter plot: Temperature vs. Humidity
    # =====================================
    with tab_relationship:
        st.subheader("🔍 Temperature vs. Humidity")

        st.markdown(
            "Explore the relationship between temperature "
            "and humidity across different cities."
        )

        # Interactive city filter
        selected_cities = st.pills(
            "Select Cities to Compare",
            options=sorted(df["City"].unique()),
            default=sorted(df["City"].unique()),
            selection_mode="multi",
            key="scatter_city_filter"
        )

        # Filter dataset
        scatter_data = df[
            df["City"].isin(selected_cities)
        ]

        # Handle empty selection
        if scatter_data.empty:
            st.warning("Please select at least one city.")

        else:
            # Create scatter plot
            fig_scatter = px.scatter(
                scatter_data,
                x="Humidity",
                y="TemperatureF",
                color="City",
                color_discrete_map=CITY_COLORS,
                hover_data=["Date"],
                labels={
                    "Humidity": "Humidity (%)",
                    "TemperatureF": "Temperature (°F)",
                    "City": "City"
                },
                title="Relationship Between Temperature and Humidity"
            )

            # Calculate overall trendline
            overall = px.scatter(
                scatter_data,
                x="Humidity",
                y="TemperatureF",
                trendline="ols"
            )

            # Add overall trendline (gray solid line)
            for trace in overall.data:
                if trace.mode == "lines":
                    trace.name = "Overall Trendline"
                    trace.line.color = "#9CA3AF"
                    trace.line.width = 1
                    trace.line.dash = "solid"
                    trace.showlegend = True
                    fig_scatter.add_trace(trace)

            # Calculate individual city trendlines
            individual = px.scatter(
                scatter_data,
                x="Humidity",
                y="TemperatureF",
                color="City",
                trendline="ols",
                trendline_scope="trace",
                color_discrete_map=CITY_COLORS
            )

            # Add individual city trendlines (solid lines)
            for trace in individual.data:
                if trace.mode == "lines":
                    trace.name = f"{trace.name} Trendline"
                    trace.line.color = CITY_COLORS.get(
                        trace.name.replace(" Trendline", ""),
                        trace.line.color
                    )
                    trace.line.width = 2
                    trace.line.dash = "solid"
                    trace.showlegend = True
                    fig_scatter.add_trace(trace)

            # Customize chart
            fig_scatter.update_layout(
                template="plotly_white",
                height=500,
                xaxis_title="Humidity (%)",
                yaxis_title="Temperature (°F)",
                font=dict(
                    family="Arial",
                    size=13,
                    color="#1F2937"
                ),
                legend_title="City / Trendline"
            )

            # Customize scatter markers only
            fig_scatter.update_traces(
                marker=dict(size=12, opacity=0.8),
                selector=dict(mode="markers")
            )
            
            # Customize scatter plot hover information
            fig_scatter.update_traces(
                hovertemplate=(
                    "City: %{fullData.name}<br>"
                    "Date: %{customdata[0]|%b %d, %Y}<br>"
                    "Humidity: %{x:.1f}%<br>"
                    "Temperature: %{y:.1f}°F"
                    "<extra></extra>"
                ),
                selector=dict(mode="markers"))

            
            # Customize trendline hover information
            fig_scatter.update_traces(
                hovertemplate=(
                    "Trendline: %{fullData.name}<br>"
                    "Humidity: %{x:.1f}%<br>"
                    "Temperature: %{y:.1f}°F"
                    "<extra></extra>"
                ),
                selector=dict(mode="lines")
            )
            
            # Display chart
            st.plotly_chart(
                fig_scatter,
                use_container_width=True,
                key="temperature_humidity_scatter"
            )

            st.markdown(
            """
            The scatter plot explores the relationship between 
            temperature and humidity across the three cities.

            The overall trendline summarizes the combined 
            relationship, while individual trendlines 
            highlight city-specific patterns.

            Differences between the overall and city-specific 
            trends suggest that the relationship may vary across 
            cities. However, the limited number of observations 
            means these patterns should be interpreted with 
            caution rather than as conclusive evidence of a strong relationship.
            """
    )


    st.divider()

    # =====================================
    # 7. Key Takeaways
    # =====================================

    st.subheader("Key Takeaways")

    st.markdown("""
    This dashboard highlights differences in daily weather
    conditions across Boston, Seattle, and Austin.

    The visualizations show how temperature and humidity
    vary over time, how daily conditions deviate from
    city-specific averages, and how temperature and
    humidity are related across locations.

    Together, these views demonstrate that weather patterns
    can be explored from multiple perspectives rather than
    relying on a single summary statistic.
    """)

    with st.expander("View Raw Dataset"):
        st.dataframe(df, use_container_width=True)

        st.caption(
            "Source: IE6600 Session 06 Practice Dataset, stored in AWS S3."
        )

except Exception as e:
    st.error(f"Unable to load data from S3: {e}")
