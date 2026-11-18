import { useState, useEffect } from "react";
import { fetchEnvironmentalRisk, fetchMandiPrices } from "../../../api";

const DISTRICT_COORDS = {
  "Kolhapur": { lat: 16.7050, lon: 74.2433 },
  "Pune": { lat: 18.5204, lon: 73.8567 },
  "Nashik": { lat: 19.9975, lon: 73.7898 },
  "Nagpur": { lat: 21.1458, lon: 79.0882 },
  "Ahmednagar": { lat: 19.0952, lon: 74.7496 },
  "Solapur": { lat: 17.6599, lon: 75.9064 },
  "Satara": { lat: 17.6805, lon: 73.9997 },
  "Sangli": { lat: 16.8524, lon: 74.5815 },
  "Amravati": { lat: 20.9320, lon: 77.7523 },
  "Aurangabad": { lat: 19.8762, lon: 75.3433 },
  "Chhatrapati Sambhajinagar": { lat: 19.8762, lon: 75.3433 },
  "Jalgaon": { lat: 21.0077, lon: 75.5626 },
};

export function useHomeLiveStrip(savedDistrict = "Kolhapur", savedState = "Maharashtra") {
  const district = savedDistrict || "Kolhapur";
  const state = savedState || "Maharashtra";

  const [weatherData, setWeatherData] = useState(null);
  const [weatherLoading, setWeatherLoading] = useState(true);

  const [mandiPrices, setMandiPrices] = useState(null);
  const [mandiDate, setMandiDate] = useState("");
  const [mandiLoading, setMandiLoading] = useState(true);

  useEffect(() => {
    let isMounted = true;

    async function loadWeather() {
      setWeatherLoading(true);
      try {
        const coords = DISTRICT_COORDS[district] || DISTRICT_COORDS["Kolhapur"];
        const res = await fetchEnvironmentalRisk(coords.lat, coords.lon, "Tomato");
        if (isMounted && res && res.current_weather) {
          const cw = res.current_weather;
          const isFavorable = (cw.wind_speed_ms || 0) < 4.2 && (cw.precipitation_mm || 0) < 2.0;
          setWeatherData({
            district,
            recordedDate: res.recorded_date || new Date().toISOString().split("T")[0],
            tempMax: Math.round(cw.temperature_max_c || 30),
            tempMin: Math.round(cw.temperature_min_c || 20),
            humidity: Math.round(cw.relative_humidity_pct || 65),
            windSpeedKmh: Math.round((cw.wind_speed_ms || 2.5) * 3.6),
            precipitationMm: cw.precipitation_mm || 0,
            isFavorable,
          });
        }
      } catch (err) {
        console.warn("Live strip weather fetch failed:", err);
        if (isMounted) setWeatherData(null);
      } finally {
        if (isMounted) setWeatherLoading(false);
      }
    }

    async function loadMandi() {
      setMandiLoading(true);
      try {
        const res = await fetchMandiPrices({
          state,
          limit: 4,
          sort_by: "arrival_date",
          order: "desc",
        });
        const items = res?.items || res?.records || [];
        if (isMounted && items.length > 0) {
          setMandiPrices(items.slice(0, 4));
          setMandiDate(items[0].arrival_date || res?.latest_arrival_date || "");
        } else if (isMounted) {
          setMandiPrices(null);
        }
      } catch (err) {
        console.warn("Live strip mandi fetch failed:", err);
        if (isMounted) setMandiPrices(null);
      } finally {
        if (isMounted) setMandiLoading(false);
      }
    }

    loadWeather();
    loadMandi();

    return () => {
      isMounted = false;
    };
  }, [district, state]);

  return {
    weatherData,
    weatherLoading,
    mandiPrices,
    mandiDate,
    mandiLoading,
    district,
    state,
  };
}
