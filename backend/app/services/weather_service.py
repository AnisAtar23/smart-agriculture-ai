import os
import math
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import httpx
from app.services.nasa_service import nasa_power_service

logger = logging.getLogger("smart_agriculture.services.weather")


def compute_delta_t(temp_c: float, rh_pct: float) -> float:
    """
    Computes Delta-T (Wet Bulb Depression) in Celsius using Stull's empirical approximation.
    Delta-T between 2°C and 8°C is optimal for agricultural foliar spraying.
    < 2°C: excessive droplet survival / drift hazard.
    > 8°C: rapid evaporative loss / droplet shrinkage.
    """
    try:
        t = float(temp_c)
        rh = max(1.0, min(100.0, float(rh_pct)))
        tw = (
            t * math.atan(0.151977 * math.sqrt(rh + 8.313659))
            + math.atan(t + rh)
            - math.atan(rh - 1.676331)
            + 0.00391838 * (rh ** 1.5) * math.atan(0.023101 * rh)
            - 4.686035
        )
        return round(max(0.0, t - tw), 1)
    except Exception:
        return 4.5


class WeatherService:
    """
    Agrometeorological Intelligence Engine for Maharashtra Crops.
    Integrates:
    1. Open-Meteo High-Resolution 7-to-16 Day Forecast (Hourly + Daily)
    2. WeatherAPI.com Real-time Satellite Telemetry & Forecast (Key-backed)
    3. NASA POWER Recent Historical Agrometeorology
    4. Pathogen-Specific Disease Favorable Weather Scoring (0.0 to 1.0)
    5. CIB&RC & Bharat GAP Spray-Window Safety Calculator (Rain wash-off & wind drift)
    """

    OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
    WEATHERAPI_URL = "https://api.weatherapi.com/v1/forecast.json"

    # Default coordinates for Maharashtra agricultural heartland (Ahilyanagar / Pune central hub)
    DEFAULT_LAT = 19.0948
    DEFAULT_LON = 74.7480

    MAHARASHTRA_DISTRICT_COORDS = {
        "pune": (18.5204, 73.8567),
        "nashik": (19.9975, 73.7898),
        "nagpur": (21.1458, 79.0882),
        "chhatrapati sambhajinagar": (19.8762, 75.3433),
        "aurangabad": (19.8762, 75.3433),
        "solapur": (17.6599, 75.9064),
        "kolhapur": (16.7050, 74.2433),
        "amravati": (20.9374, 77.7796),
        "latur": (18.4088, 76.5604),
        "jalgaon": (21.0077, 75.5626),
        "akola": (20.7002, 77.0082),
        "ahmednagar": (19.0948, 74.7480),
        "ahilyanagar": (19.0948, 74.7480),
        "nanded": (19.1383, 77.3210),
        "satara": (17.6805, 74.0183),
        "sangli": (16.8524, 74.5815),
        "buldhana": (20.5293, 76.1843),
        "beed": (18.9891, 75.7601),
        "yavatmal": (20.3888, 78.1204),
        "wardha": (20.7453, 78.6022),
        "chandrapur": (19.9615, 79.2961),
        "parbhani": (19.2644, 76.7767),
        "dharashiv": (18.1861, 76.0419),
        "osmanabad": (18.1861, 76.0419),
        "ratnagiri": (16.9902, 73.3120),
        "sindhudurg": (16.1197, 73.6934),
        "raigad": (18.5158, 73.1822),
        "thane": (19.2183, 72.9781),
        "palghar": (19.6936, 72.7655),
        "dhule": (20.9042, 74.7749),
        "nandurbar": (21.3667, 74.2333),
        "jalna": (19.8410, 75.8864),
        "hingoli": (19.7198, 77.1472),
        "washim": (20.1110, 77.1352),
        "gondia": (21.4554, 80.1961),
        "bhandara": (21.1685, 79.6543),
        "gadchiroli": (20.1809, 80.0022),
    }

    async def get_comprehensive_weather(
        self,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        district: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Fetches current, recent, and 7-day forecast data.
        Primary: Open-Meteo (fast, live 7-day).
        Secondary: WeatherAPI.com (live key-backed telemetry).
        Fallback: NASA POWER API.
        """
        lat, lon = self.DEFAULT_LAT, self.DEFAULT_LON
        if district:
            d_clean = district.lower().strip()
            if d_clean in self.MAHARASHTRA_DISTRICT_COORDS:
                lat, lon = self.MAHARASHTRA_DISTRICT_COORDS[d_clean]

        if latitude is not None and -90 <= latitude <= 90 and longitude is not None and -180 <= longitude <= 180:
            lat, lon = latitude, longitude

        open_meteo_res = await self._fetch_open_meteo(lat, lon)
        if open_meteo_res:
            return open_meteo_res

        # Secondary: WeatherAPI.com
        weatherapi_res = await self._fetch_weatherapi(lat, lon)
        if weatherapi_res:
            return weatherapi_res

        # Fallback to NASA POWER
        logger.info("Falling back to NASA POWER agroclimatological service.")
        nasa_res = await nasa_power_service.fetch_weather_data(lat, lon)
        return self._format_nasa_fallback(nasa_res, lat, lon)

    async def _fetch_open_meteo(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max",
            "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,wind_speed_10m",
            "timezone": "auto",
            "forecast_days": 7,
        }

        try:
            async with httpx.AsyncClient(timeout=6.0) as client:
                resp = await client.get(self.OPEN_METEO_URL, params=params)
                if resp.status_code == 200:
                    data = resp.json()
                    daily = data.get("daily", {})
                    hourly = data.get("hourly", {})

                    # Extract current conditions from first 24 hours
                    temps = hourly.get("temperature_2m", [28.0])[:24]
                    rhs = hourly.get("relative_humidity_2m", [75.0])[:24]
                    precip_probs = hourly.get("precipitation_probability", [10.0])[:24]
                    winds = hourly.get("wind_speed_10m", [6.0])[:24]

                    curr_temp = round(float(temps[0]), 1) if temps else 28.0
                    curr_rh = round(float(rhs[0]), 1) if rhs else 75.0
                    max_rh = round(float(max(rhs)), 1) if rhs else 85.0
                    avg_rh = round(float(sum(rhs) / len(rhs)), 1) if rhs else 75.0
                    max_rain_prob_24h = float(max(precip_probs)) if precip_probs else 0.0
                    max_wind_kmh = float(max(winds)) if winds else 8.0

                    # Daily forecasts summary (next 7 days)
                    forecast_days = []
                    dates = daily.get("time", [])
                    t_maxs = daily.get("temperature_2m_max", [])
                    t_mins = daily.get("temperature_2m_min", [])
                    rain_sums = daily.get("precipitation_sum", [])
                    rain_probs = daily.get("precipitation_probability_max", [])
                    wind_maxs = daily.get("wind_speed_10m_max", [])

                    for i in range(len(dates)):
                        forecast_days.append({
                            "date": dates[i],
                            "temp_max_c": t_maxs[i] if i < len(t_maxs) else 30.0,
                            "temp_min_c": t_mins[i] if i < len(t_mins) else 20.0,
                            "precipitation_mm": rain_sums[i] if i < len(rain_sums) else 0.0,
                            "rain_probability_pct": rain_probs[i] if i < len(rain_probs) else 10.0,
                            "wind_max_kmh": wind_maxs[i] if i < len(wind_maxs) else 8.0,
                        })

                    return {
                        "source": "Open-Meteo High-Resolution Forecast",
                        "latitude": lat,
                        "longitude": lon,
                        "current_temp_c": curr_temp,
                        "current_humidity_pct": curr_rh,
                        "avg_humidity_24h_pct": avg_rh,
                        "max_humidity_24h_pct": max_rh,
                        "max_rain_probability_24h_pct": max_rain_prob_24h,
                        "max_wind_speed_24h_kmh": max_wind_kmh,
                        "forecast_days": forecast_days,
                        "is_live": True,
                    }
        except Exception as e:
            logger.warning(f"Open-Meteo weather fetch failed: {e}")
            return None

    async def _fetch_weatherapi(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        api_key = os.getenv("WEATHERAPI_KEY", "").strip()
        if not api_key:
            return None

        params = {
            "key": api_key,
            "q": f"{lat},{lon}",
            "days": 7,
            "aqi": "no",
            "alerts": "no",
        }

        try:
            async with httpx.AsyncClient(timeout=6.0) as client:
                resp = await client.get(self.WEATHERAPI_URL, params=params)
                if resp.status_code == 200:
                    data = resp.json()
                    curr = data.get("current", {})
                    forecast_obj = data.get("forecast", {})
                    forecast_days_raw = forecast_obj.get("forecastday", [])

                    curr_temp = float(curr.get("temp_c", 28.0))
                    curr_rh = float(curr.get("humidity", 70.0))
                    curr_wind_kmh = float(curr.get("wind_kph", 10.0))

                    # 24h metrics from hourly forecast of day 0
                    day0_hours = forecast_days_raw[0].get("hour", []) if forecast_days_raw else []
                    if day0_hours:
                        rh_list = [float(h.get("humidity", 70.0)) for h in day0_hours]
                        rain_probs = [float(h.get("chance_of_rain", 10.0)) for h in day0_hours]
                        wind_list = [float(h.get("wind_kph", 10.0)) for h in day0_hours]
                        avg_rh = round(sum(rh_list) / len(rh_list), 1)
                        max_rh = round(max(rh_list), 1)
                        max_rain_prob_24h = round(max(rain_probs), 1)
                        max_wind_kmh = round(max(wind_list), 1)
                    else:
                        avg_rh = curr_rh
                        max_rh = curr_rh + 5.0
                        max_rain_prob_24h = 15.0
                        max_wind_kmh = curr_wind_kmh

                    forecast_days = []
                    for fday in forecast_days_raw:
                        d_info = fday.get("day", {})
                        forecast_days.append({
                            "date": fday.get("date", ""),
                            "temp_max_c": float(d_info.get("maxtemp_c", 30.0)),
                            "temp_min_c": float(d_info.get("mintemp_c", 20.0)),
                            "precipitation_mm": float(d_info.get("totalprecip_mm", 0.0)),
                            "rain_probability_pct": float(d_info.get("daily_chance_of_rain", 10.0)),
                            "wind_max_kmh": float(d_info.get("maxwind_kph", 12.0)),
                        })

                    return {
                        "source": "WeatherAPI.com Live Telemetry & Forecast",
                        "latitude": lat,
                        "longitude": lon,
                        "current_temp_c": curr_temp,
                        "current_humidity_pct": curr_rh,
                        "avg_humidity_24h_pct": avg_rh,
                        "max_humidity_24h_pct": max_rh,
                        "max_rain_probability_24h_pct": max_rain_prob_24h,
                        "max_wind_speed_24h_kmh": max_wind_kmh,
                        "forecast_days": forecast_days,
                        "is_live": True,
                    }
                else:
                    logger.warning(f"WeatherAPI.com returned status {resp.status_code}")
                    return None
        except Exception as e:
            logger.warning(f"WeatherAPI.com fetch failed: {e}")
            return None

    def _format_nasa_fallback(self, nasa_data: Dict[str, Any], lat: float, lon: float) -> Dict[str, Any]:
        temp_max = float(nasa_data.get("temperature_max_c", 31.0))
        temp_min = float(nasa_data.get("temperature_min_c", 21.0))
        rh = float(nasa_data.get("relative_humidity_pct", 78.0))
        rain_mm = float(nasa_data.get("precipitation_mm", 2.0))
        wind_ms = float(nasa_data.get("wind_speed_ms", 2.5))
        wind_kmh = round(wind_ms * 3.6, 1)

        forecast_days = []
        today = datetime.now()
        for i in range(7):
            d = (today + timedelta(days=i)).strftime("%Y-%m-%d")
            forecast_days.append({
                "date": d,
                "temp_max_c": round(temp_max + (i * 0.2), 1),
                "temp_min_c": round(temp_min, 1),
                "precipitation_mm": round(rain_mm if i < 2 else 0.0, 1),
                "rain_probability_pct": 45.0 if rain_mm > 2.0 and i < 2 else 15.0,
                "wind_max_kmh": wind_kmh,
            })

        return {
            "source": "NASA POWER Agroclimatological Baseline",
            "latitude": lat,
            "longitude": lon,
            "current_temp_c": round((temp_max + temp_min) / 2, 1),
            "current_humidity_pct": rh,
            "avg_humidity_24h_pct": rh,
            "max_humidity_24h_pct": min(100.0, rh + 8.0),
            "max_rain_probability_24h_pct": 40.0 if rain_mm > 1.0 else 10.0,
            "max_wind_speed_24h_kmh": wind_kmh,
            "forecast_days": forecast_days,
            "is_live": nasa_data.get("is_live_nasa", False),
        }

    def compute_disease_favorable_score(
        self,
        weather: Dict[str, Any],
        disease_name: str,
    ) -> Dict[str, Any]:
        """
        Rule-based agrometeorological disease index (0.0 to 1.0).
        Calculates pathogen multiplication suitability from microclimate factors.
        """
        temp = float(weather.get("current_temp_c", 26.0))
        rh = float(weather.get("max_humidity_24h_pct", weather.get("current_humidity_pct", 75.0)))
        rain_prob = float(weather.get("max_rain_probability_24h_pct", 15.0))

        d_lower = disease_name.lower()
        score = 0.50
        favorable_reasons = []

        if "late blight" in d_lower or "phytophthora" in d_lower:
            # Phytophthora infestans thrives in cool (14-22°C) + highly humid (>85%) weather
            temp_fit = 1.0 if 14 <= temp <= 22 else (0.6 if 10 <= temp <= 25 else 0.2)
            rh_fit = 1.0 if rh >= 85 else (0.7 if rh >= 75 else 0.3)
            rain_fit = 1.0 if rain_prob >= 50 else 0.5
            score = round((temp_fit * 0.45) + (rh_fit * 0.40) + (rain_fit * 0.15), 2)
            if rh >= 80:
                favorable_reasons.append(f"Elevated relative humidity ({rh:.0f}%) provides free moisture essential for zoospore germination.")
            if 14 <= temp <= 22:
                favorable_reasons.append(f"Ambient temperature ({temp:.1f}°C) is in the optimal range for rapid Late Blight lesion expansion.")

        elif "early blight" in d_lower or "alternaria" in d_lower or "target spot" in d_lower:
            # Alternaria thrives in warm (22-30°C) with intermittent dew/rain
            temp_fit = 1.0 if 22 <= temp <= 30 else 0.5
            rh_fit = 0.9 if rh >= 70 else 0.4
            score = round((temp_fit * 0.55) + (rh_fit * 0.45), 2)
            if 22 <= temp <= 30:
                favorable_reasons.append(f"Warm daytime temperature ({temp:.1f}°C) accelerates fungal Alternaria conidial sporulation.")
            if rh >= 70:
                favorable_reasons.append(f"Humidity ({rh:.0f}%) maintains leaf wetness required for germ-tube penetration.")

        elif "bacterial" in d_lower or "xanthomonas" in d_lower:
            # Bacteria spread rapidly via water droplets and driving rains
            temp_fit = 1.0 if 25 <= temp <= 35 else 0.4
            rain_fit = 1.0 if rain_prob >= 40 else 0.3
            score = round((temp_fit * 0.50) + (rain_fit * 0.50), 2)
            if rain_prob >= 35:
                favorable_reasons.append("Rain splashing and foliar moisture facilitate rapid stomatal transmission of bacterial cells.")

        elif "rust" in d_lower or "puccinia" in d_lower:
            temp_fit = 1.0 if 18 <= temp <= 26 else 0.4
            rh_fit = 1.0 if rh >= 75 else 0.4
            score = round((temp_fit * 0.50) + (rh_fit * 0.50), 2)
            if rh >= 75 and 18 <= temp <= 26:
                favorable_reasons.append(f"Cool-moderate weather ({temp:.1f}°C, {rh:.0f}% RH) favors urediniospore germination and pustule eruption.")

        elif "powdery mildew" in d_lower:
            # Powdery mildew thrives in warm dry days with humid nights
            score = 0.70 if 20 <= temp <= 30 and rh >= 60 else 0.40
            favorable_reasons.append("Warm diurnal temperature fluctuations favor powdery mildew conidial dispersal.")

        else:
            # General foliar pathogen score
            score = 0.65 if rh >= 75 else 0.40
            if rh >= 75:
                favorable_reasons.append(f"High relative humidity ({rh:.0f}%) elevates general foliar fungal infection pressure.")

        # Assign risk category
        if score >= 0.75:
            risk_level = "High"
        elif score >= 0.50:
            risk_level = "Moderate"
        else:
            risk_level = "Low"

        return {
            "disease_favorable_score": score,
            "disease_favorable_level": risk_level,
            "favorable_weather_reasons": favorable_reasons,
        }

    def compute_spray_window(self, weather: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculates whether conditions are safe for foliar spraying.
        Checks:
        1. Rain wash-off risk within 24-48h (threshold: probability > 40%)
        2. Wind drift hazard (threshold: wind > 15 km/h)
        3. Thermal evaporation window (advises early morning or evening)
        """
        rain_prob = float(weather.get("max_rain_probability_24h_pct", 10.0))
        wind_kmh = float(weather.get("max_wind_speed_24h_kmh", 8.0))
        temp = float(weather.get("current_temp_c", 28.0))
        rh = float(weather.get("current_humidity_pct", 70.0))
        delta_t = compute_delta_t(temp, rh)

        # 1. Rain Wash-Off Check
        if rain_prob >= 40.0:
            return {
                "is_safe_to_spray": False,
                "delta_t_c": delta_t,
                "reason": (
                    f"High precipitation risk ({rain_prob:.0f}% in next 24h). Foliar chemicals or bio-agents "
                    f"will wash off before systemic absorption, causing chemical wastage and soil/groundwater runoff."
                ),
                "recommended_window": "Postpone foliar spraying until rain threat subsides and foliage is dry.",
                "rain_risk_next_24h_pct": rain_prob,
                "wind_speed_kmh": wind_kmh,
            }

        # 2. Wind Drift Check
        if wind_kmh > 15.0:
            return {
                "is_safe_to_spray": False,
                "delta_t_c": delta_t,
                "reason": (
                    f"Elevated wind velocity ({wind_kmh:.1f} km/h exceeds 15 km/h safety threshold). "
                    f"Causes severe chemical drift to neighboring non-target crops, pollinators, and operators."
                ),
                "recommended_window": "Spray during calm morning hours (6:30 AM - 9:00 AM) when wind is < 8 km/h.",
                "rain_risk_next_24h_pct": rain_prob,
                "wind_speed_kmh": wind_kmh,
            }

        # 3. Delta-T check & dynamic recommendation
        delta_t_status = "Optimal"
        if delta_t < 2.0:
            delta_t_status = "Low (Drift Risk)"
        elif delta_t > 8.0:
            delta_t_status = "High (Rapid Evaporation)"

        return {
            "is_safe_to_spray": True,
            "delta_t_c": delta_t,
            "delta_t_status": delta_t_status,
            "current_temp_c": temp,
            "current_humidity_pct": rh,
            "reason": (
                f"Favorable microclimate window: Rain risk is low ({rain_prob:.0f}%), wind velocity is gentle ({wind_kmh:.1f} km/h), "
                f"and Delta-T ({delta_t}°C) is {delta_t_status.lower()} for droplet retention."
            ),
            "recommended_window": (
                f"Best window: Tomorrow morning 6:30 AM - 9:30 AM (temp ~{max(18, round(temp-4, 1))}°C, RH ~{min(85, round(rh+10, 1))}%) or "
                f"late afternoon 4:30 PM - 6:30 PM. Avoid mid-day 11:30 AM - 3:30 PM when higher temperatures accelerate chemical evaporation."
            ),
            "rain_risk_next_24h_pct": rain_prob,
            "wind_speed_kmh": wind_kmh,
        }


weather_service = WeatherService()
