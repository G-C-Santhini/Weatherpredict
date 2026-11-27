import requests
import datetime
import streamlit as st

def get_weather_prediction(location, date):

    api_key = "62f3f8265b9db895307c137af7e7b9cf"
    geo_url = "https://api.openweathermap.org/geo/1.0/direct"

    geo_params = {
        "q": location,
        "limit": 1,
        "appid": api_key
    }

    try:
        geo_response = requests.get(
            geo_url,
            params=geo_params,
            timeout=10
        )

        geo_response.raise_for_status()

        geo_data = geo_response.json()

        if not geo_data:
            st.error(
                f"Could not find coordinates for location: '{location}'"
            )
            return None

        # Get latitude and longitude
        lat = geo_data[0]["lat"]
        lon = geo_data[0]["lon"]

        city_name = geo_data[0].get("name", location)
        country = geo_data[0].get("country", "")

        resolved_name = f"{city_name}, {country}"

    except requests.exceptions.RequestException as e:

        st.error(f"Geocoding error: {e}")
        return None

    forecast_url = (
        "https://api.openweathermap.org/data/2.5/forecast"
    )

    forecast_params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "metric"
    }

    try:

        response = requests.get(
            forecast_url,
            params=forecast_params,
            timeout=10
        )

        response.raise_for_status()

        forecast_data = response.json()

    except requests.exceptions.RequestException as e:

        st.error(f"Error fetching weather data: {e}")
        return None

    target_date_str = date.strftime("%Y-%m-%d")

    matched_forecast = None

    # OpenWeather 5-day forecast contains 3-hour intervals
    for item in forecast_data.get("list", []):

        dt_txt = item.get("dt_txt", "")

        if dt_txt.startswith(target_date_str):

            matched_forecast = item

            break

    if not matched_forecast:

        st.warning(
            f"No forecast available for {target_date_str}. "
            "Please select a date within the next 5 days."
        )

        return None

    custom_weather_payload = {
        "name": resolved_name,
        "main": matched_forecast["main"],
        "wind": matched_forecast["wind"],
        "weather": matched_forecast["weather"],
        "date": matched_forecast["dt_txt"]
    }

    return custom_weather_payload

st.set_page_config(
    page_title="Real-Time Weather App",
    page_icon="☀️"
)

st.title("☀️ Real-Time Weather Prediction")

st.write(
    "Enter a location and date to look up the weather."
)

col_loc, col_date = st.columns(2)

with col_loc:

    location_input = st.text_input(
        "Location / City Name",
        value="New York"
    )

with col_date:

    date_input = st.date_input(
        "Select Date",
        value=datetime.date.today()
    )



if st.button(
    "Weather Prediction",
    type="primary"
):

    if not location_input.strip():

        st.warning(
            "Please enter a valid location name."
        )

    else:

        with st.spinner(
            "Fetching live weather data..."
        ):

            weather_data = get_weather_prediction(
                location_input,
                date_input
            )

        if weather_data:

            location_name = weather_data.get(
                "name",
                "Unknown Location"
            )

            temp = weather_data["main"]["temp"]

            humidity = weather_data["main"]["humidity"]

            wind_speed = weather_data["wind"]["speed"]

            condition = (
                weather_data["weather"][0]["description"]
                .title()
            )

            forecast_time = weather_data.get(
                "date",
                ""
            )


            st.markdown(
                f"### 📍 Weather Metrics for **{location_name}**"
            )

            st.caption(
                f"Target Date: "
                f"{date_input.strftime('%B %d, %Y')}"
            )

            if forecast_time:

                st.caption(
                    f"Forecast Time: {forecast_time}"
                )


            m_col1, m_col2, m_col3 = st.columns(3)

            m_col1.metric(
                "Temperature",
                f"{temp} °C"
            )

            m_col2.metric(
                "Humidity",
                f"{humidity} %"
            )

            m_col3.metric(
                "Wind Speed",
                f"{wind_speed} m/s"
            )


            st.info(
                f"**Weather Condition:** {condition}"
            )