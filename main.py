
import streamlit as st
import pandas as pd
import os
from streamlit_autorefresh import st_autorefresh

from agent.weather_agent import ask_weather_agent
from tools.weather_tools import get_weather_data
from utils.pdf_generator import generate_weather_pdf
from utils.report_history import save_report_history, load_report_history
from tools.news_tools import get_weather_news


# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="Weather AI Intelligence",
    page_icon="🌦️",
    layout="wide"
)


# ==========================================
# PROFESSIONAL DARK CYAN THEME
# ==========================================

st.markdown("""
<style>

/* Main Background */
.stApp {
    background: linear-gradient(
        135deg,
        #07111f 0%,
        #0b192b 50%,
        #10243a 100%
    );
    color: #e5f3ff;
}

/* Main Content */
.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1 {
    color: #ecfeff !important;
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2, h3 {
    color: #67e8f9 !important;
    font-weight: 700 !important;
}

/* General Text */
p, label, li {
    color: #d1e5f5;
}

/* Header Description */
.header-description {
    color: #94b8ce;
    font-size: 17px;
    margin-top: -10px;
    margin-bottom: 25px;
}

/* Weather Cards */
.weather-card {
    background: linear-gradient(
        145deg,
        rgba(19, 42, 65, 0.95),
        rgba(10, 28, 46, 0.95)
    );
    padding: 24px 15px;
    border-radius: 16px;
    border: 1px solid rgba(34, 211, 238, 0.25);
    text-align: center;
    min-height: 135px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.18);
    transition: all 0.3s ease;
}

.weather-card:hover {
    border-color: #22d3ee;
    transform: translateY(-4px);
    box-shadow: 0 8px 25px rgba(34,211,238,0.12);
}

.weather-value {
    font-size: 29px;
    font-weight: 800;
    color: #67e8f9;
    margin-top: 8px;
}

.weather-label {
    font-size: 14px;
    color: #9bb8ca;
}

/* Text Input */
.stTextInput input {
    background-color: #13263b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #28506b !important;
    border-radius: 10px !important;
}

/* AI Assistant Text Area - readable dark theme */
div[data-testid="stTextArea"] textarea,
div[data-baseweb="textarea"] textarea,
.stTextArea textarea {
    background-color: #13263b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #22d3ee !important;
    border: 1px solid #22d3ee !important;
    border-radius: 10px !important;
    opacity: 1 !important;
}

div[data-testid="stTextArea"] textarea::placeholder,
div[data-baseweb="textarea"] textarea::placeholder,
.stTextArea textarea::placeholder {
    color: #a8bdcf !important;
    -webkit-text-fill-color: #a8bdcf !important;
    opacity: 1 !important;
}

/* Text area focus */
div[data-testid="stTextArea"] textarea:focus,
div[data-baseweb="textarea"] textarea:focus {
    border: 1px solid #67e8f9 !important;
    box-shadow: 0 0 0 1px #22d3ee !important;
}

/* Buttons */
.stButton button,
.stDownloadButton button,
.stLinkButton a {
    background: linear-gradient(
        90deg,
        #0891b2,
        #06b6d4
    );
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    transition: all 0.2s ease;
}

.stButton button:hover,
.stDownloadButton button:hover,
.stLinkButton a:hover {
    background: linear-gradient(
        90deg,
        #06b6d4,
        #22d3ee
    );
    box-shadow: 0 0 18px rgba(34,211,238,0.3);
    transform: translateY(-2px);
}

/* Containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(16, 36, 58, 0.65);
    border: 1px solid rgba(56, 189, 248, 0.18);
    border-radius: 14px;
}

/* Expanders */
details {
    background: rgba(16, 36, 58, 0.65);
    border: 1px solid #24445e !important;
    border-radius: 12px !important;
}

/* Dataframes */
div[data-testid="stDataFrame"] {
    border: 1px solid #24506a;
    border-radius: 12px;
    overflow: hidden;
}

/* Dividers */
hr {
    border-color: #24445e !important;
}

/* Links */
a {
    color: #67e8f9 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #091625;
}

/* Metric Values */
div[data-testid="stMetricValue"] {
    color: #67e8f9;
}

/* Captions */
.stCaption {
    color: #8daec3 !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.title("🌦️ Weather AI Intelligence")

st.markdown(
    '<p class="header-description">'
    'Real-time weather monitoring | AI storm prediction | '
    'Weather intelligence reports'
    '</p>',
    unsafe_allow_html=True
)

st.caption(
    "🔄 Live weather and news automatically refresh every 15 minutes."
)

st.divider()


# ==========================================
# CITY SEARCH
# ==========================================

st.subheader("🌍 Explore Weather")

city = st.text_input(
    "Enter City Name",
    value=st.session_state.get("city", ""),
    placeholder="e.g. Lahore, London, New York"
)

col1, col2 = st.columns(2)

with col1:
    get_weather_clicked = st.button(
        "🔍 Get Weather Analysis",
        type="primary",
        use_container_width=True
    )

with col2:
    refresh_clicked = st.button(
        "🔄 Refresh Weather",
        use_container_width=True
    )

# AI Weather Assistant - User Prompt

st.divider()

st.subheader("🤖 Ask AI Weather Assistant")

user_prompt = st.text_area(
    "Enter your weather-related question",
    placeholder="e.g. Will it rain in Lahore tomorrow?",
    height=100
)

ask_ai_clicked = st.button(
    "✨ Ask AI Assistant",
    use_container_width=True,
    key="ask_ai_button"
)
# ==========================================
# WEATHER ANALYSIS
# ==========================================

if get_weather_clicked or refresh_clicked:

    if not city.strip():

        st.warning("Please enter a city name.")

    else:

        try:

            with st.spinner("🌍 Fetching live weather data..."):

                weather_data = get_weather_data(city.strip())

            with st.spinner("🤖 AI is analyzing weather and storm risk..."):

                question = (
                    f"Analyze the live weather and storm risk "
                    f"in {city.strip()} for the next 24 hours."
                )

                analysis = ask_weather_agent(question)

                if isinstance(analysis, list):

                    analysis = "\n".join(
                        block.get("text", "")
                        for block in analysis
                        if isinstance(block, dict)
                        and block.get("type") == "text"
                    )

                if not isinstance(analysis, str):
                    analysis = str(analysis)

                # Generate PDF
                pdf_path = generate_weather_pdf(
                    city.strip(),
                    analysis
                )

                # Save report history
                save_report_history(
                    city.strip(),
                    analysis,
                    pdf_path
                )

                # Save results in session
                st.session_state["weather_data"] = weather_data
                st.session_state["analysis"] = analysis
                st.session_state["pdf_path"] = pdf_path
                st.session_state["city"] = city.strip()

                # Fetch weather news
                try:

                    with st.spinner("📰 Fetching weather news..."):

                        weather_news = get_weather_news(city.strip())

                    st.session_state["weather_news"] = weather_news
                    st.session_state["news_error"] = None

                except Exception as news_error:

                    st.session_state["weather_news"] = []
                    st.session_state["news_error"] = str(news_error)

            st.success("Weather analysis completed successfully!")

        except Exception as error:

            st.error(f"Unable to complete weather analysis: {error}")
# Handle AI Assistant Question

if ask_ai_clicked:
    if not user_prompt.strip():
        st.warning("Please enter a question first.")
    else:
        try:
            with st.spinner("AI Agent is preparing your answer..."):
                prompt_answer = ask_weather_agent(user_prompt.strip())

                if isinstance(prompt_answer, list):
                    prompt_answer = "\n".join(
                        block.get("text", "")
                        for block in prompt_answer
                        if isinstance(block, dict)
                        and block.get("type") == "text"
                    )

                if not isinstance(prompt_answer, str):
                    prompt_answer = str(prompt_answer)

                st.session_state["prompt_answer"] = prompt_answer
                st.session_state["last_user_prompt"] = user_prompt.strip()

        except Exception as error:
            st.error(f"AI Assistant Error: {error}")

# Display AI Assistant Response
if "prompt_answer" in st.session_state:
    st.markdown("### 💬 AI Assistant Response")

    st.markdown(
        f"**Your Question:** {st.session_state['last_user_prompt']}"
    )

    st.markdown(st.session_state["prompt_answer"])

# ==========================================
# AUTOMATIC WEATHER REFRESH
# ==========================================

if "city" in st.session_state:

    auto_refresh_count = st_autorefresh(
        interval=15 * 60 * 1000,
        key="weather_auto_refresh"
    )

    last_count = st.session_state.get(
        "last_auto_refresh_count", 0
    )

    if auto_refresh_count > last_count:

        st.session_state["last_auto_refresh_count"] = auto_refresh_count

        try:

            saved_city = st.session_state["city"]

            st.session_state["weather_data"] = get_weather_data(
                saved_city
            )

            st.session_state["weather_news"] = get_weather_news(
                saved_city
            )

            st.session_state["news_error"] = None
            st.session_state["auto_refresh_error"] = None

        except Exception as error:

            st.session_state["auto_refresh_error"] = str(error)


# ==========================================
# AUTO REFRESH ERROR
# ==========================================

if st.session_state.get("auto_refresh_error"):

    st.warning(
        "Automatic refresh failed. Please use Refresh Weather to try again."
    )


# ==========================================
# CURRENT WEATHER DASHBOARD
# ==========================================

if "weather_data" in st.session_state:

    weather = st.session_state["weather_data"]
    current = weather["current_weather"]
    location = weather["location"]

    st.divider()

    st.subheader("📍 Current Weather")

    st.write(
        f"**{location['city']}, {location['country']}**"
        f" | Local Time: {location['local_time']}"
    )

    st.markdown(f"### {current['condition']}")

    # Weather Cards
    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.markdown(
            f'<div class="weather-card">'
            f'<div class="weather-label">🌡️ Temperature</div>'
            f'<div class="weather-value">'
            f'{current["temperature_c"]}°C</div>'
            f'<div class="weather-label">'
            f'Feels like {current["feels_like_c"]}°C'
            f'</div></div>',
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f'<div class="weather-card">'
            f'<div class="weather-label">💧 Humidity</div>'
            f'<div class="weather-value">'
            f'{current["humidity"]}%</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            f'<div class="weather-card">'
            f'<div class="weather-label">💨 Wind Speed</div>'
            f'<div class="weather-value">'
            f'{current["wind_kph"]}</div>'
            f'<div class="weather-label">km/h</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    with col4:

        st.markdown(
            f'<div class="weather-card">'
            f'<div class="weather-label">☀️ UV Index</div>'
            f'<div class="weather-value">'
            f'{current["uv_index"]}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.divider()


    # ======================================
    # HOURLY FORECAST
    # ======================================

    st.subheader("🕒 Next 24 Hours Forecast")

    forecast = weather["next_24_hours"]

    if forecast:

        df = pd.DataFrame(forecast)

        df["time"] = pd.to_datetime(df["time"])
        df["hour"] = df["time"].dt.strftime("%H:%M")

        st.markdown("#### 🌡️ Temperature Trend")

        chart_data = df.set_index("hour")[
            ["temperature_c"]
        ]

        st.line_chart(
            chart_data,
            x_label="Time",
            y_label="Temperature (°C)"
        )

        st.markdown("#### 🌧️ Rain Probability")

        rain_chart = df.set_index("hour")[
            ["rain_probability"]
        ]

        st.bar_chart(
            rain_chart,
            x_label="Time",
            y_label="Rain Probability (%)"
        )

        st.divider()

        st.subheader("📋 Hourly Weather Details")

        display_df = df[
            [
                "hour",
                "temperature_c",
                "condition",
                "humidity",
                "wind_kph",
                "precipitation_mm",
                "rain_probability"
            ]
        ].copy()

        display_df.columns = [
            "Time",
            "Temperature °C",
            "Condition",
            "Humidity %",
            "Wind km/h",
            "Precipitation mm",
            "Rain Chance %"
        ]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Hourly forecast is not available.")


# ==========================================
# STORM RISK ASSESSMENT
# ==========================================

st.divider()

st.subheader("⛈️ Storm Risk Assessment")

if "analysis" in st.session_state:

    analysis_text = st.session_state["analysis"].lower()

    if "high risk" in analysis_text:

        st.error(
            "🔴 HIGH RISK — Severe weather conditions may be possible."
        )

    elif "moderate risk" in analysis_text:

        st.warning(
            "🟡 MODERATE RISK — Monitor weather conditions."
        )

    elif "low risk" in analysis_text:

        st.success(
            "🟢 LOW RISK — No significant storm indicators detected."
        )

    else:

        st.info("Storm risk assessment is not available.")

else:

    st.info(
        "Enter a city and click Get Weather Analysis to see storm risk."
    )


# ==========================================
# AI WEATHER ANALYSIS
# ==========================================

st.divider()

st.subheader("🤖 AI Weather & Storm Analysis")

if "analysis" in st.session_state:

    st.markdown(st.session_state["analysis"])

else:

    st.info(
        "Enter a city and click Get Weather Analysis to view AI analysis."
    )


# ==========================================
# PDF REPORT DOWNLOAD
# ==========================================

st.divider()

st.subheader("📄 Download Weather Report")

if "pdf_path" in st.session_state:

    pdf_path = st.session_state["pdf_path"]

    if os.path.exists(pdf_path):

        with open(pdf_path, "rb") as pdf_file:

            st.download_button(
                label="⬇️ Download PDF Report",
                data=pdf_file,
                file_name=os.path.basename(pdf_path),
                mime="application/pdf",
                use_container_width=True
            )

    else:

        st.warning("PDF file could not be found. Generate a new report.")

else:

    st.info(
        "Generate a weather analysis first to download its PDF report."
    )


# ==========================================
# PREVIOUS WEATHER REPORTS
# ==========================================

st.divider()

st.subheader("📚 Previous Weather Reports")

history = load_report_history()

if history:

    for index, report in enumerate(history):

        with st.expander(
            f"🌦️ {report['city']} — {report['date']} ({report['time']})"
        ):

            st.markdown(report["analysis"])

            if os.path.exists(report["pdf_path"]):

                with open(report["pdf_path"], "rb") as file:

                    st.download_button(
                        label="⬇️ Download This Report",
                        data=file,
                        file_name=os.path.basename(report["pdf_path"]),
                        mime="application/pdf",
                        key=f"history_pdf_{index}"
                    )

            else:

                st.warning("This report's PDF file is unavailable.")

else:

    st.info("No previous weather reports available.")


# ==========================================
# WEATHER NEWS FEED
# ==========================================

st.divider()

st.subheader("📰 Weather News Feed")

if "weather_news" in st.session_state:

    if st.session_state["weather_news"]:

        for article in st.session_state["weather_news"]:

            with st.container(border=True):

                st.markdown(f"### {article['title']}")

                if article["description"]:

                    st.write(article["description"])

                st.caption(
                    f"Source: {article['source']} | "
                    f"Published: {article['published_at']}"
                )

                if article["url"]:

                    st.link_button(
                        "Read Full News ↗",
                        article["url"]
                    )

    else:

        st.info(
            "No relevant weather news available for this city right now."
        )

else:

    st.info("Search a city to view its weather news.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="
        text-align: center;
        color: #789bb3;
        padding: 15px;
        font-size: 13px;
    ">
        🌦️ Weather AI Intelligence Platform
        <br>
        Powered by WeatherAPI, Gemini AI and Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
