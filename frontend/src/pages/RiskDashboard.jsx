import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchEnvironmentalRisk } from '../api';
import {
  CloudSun,
  Thermometer,
  Droplets,
  CloudRain,
  Sun,
  Wind,
  AlertTriangle,
  CheckCircle,
  MapPin,
  RefreshCw,
  TrendingUp,
} from 'lucide-react';

export const RiskDashboard = () => {
  const { activeCrop, showToast } = useApp();
  const [loading, setLoading] = useState(false);
  const [riskData, setRiskData] = useState(null);

  // Preset farm locations
  const locations = [
    { label: 'Pune Agri Research Zone', lat: 18.5204, lon: 73.8567 },
    { label: 'Nashik Grape & Horticulture Belt', lat: 19.9975, lon: 73.7898 },
    { label: 'Baramati Agro Cluster', lat: 18.1517, lon: 74.5772 },
  ];

  const [selectedLocation, setSelectedLocation] = useState(locations[0]);
  const [customLat, setCustomLat] = useState(locations[0].lat);
  const [customLon, setCustomLon] = useState(locations[0].lon);

  const loadRisk = async (lat, lon) => {
    setLoading(true);
    try {
      const data = await fetchEnvironmentalRisk(lat, lon, activeCrop);
      setRiskData(data);
    } catch (err) {
      showToast('Could not fetch environmental risk data.', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRisk(selectedLocation.lat, selectedLocation.lon);
  }, [selectedLocation, activeCrop]);

  const handleLocationPreset = (loc) => {
    setSelectedLocation(loc);
    setCustomLat(loc.lat);
    setCustomLon(loc.lon);
  };

  const handleCustomApply = () => {
    setSelectedLocation({ label: 'Custom Coordinates', lat: parseFloat(customLat), lon: parseFloat(customLon) });
    loadRisk(parseFloat(customLat), parseFloat(customLon));
  };

  return (
    <div>
      {/* Page Header */}
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '1.85rem', marginBottom: '0.35rem' }}>Climatic Outbreak Risk Forecast</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
            NASA POWER satellite weather telemetry ingested through XGBoost microclimate risk models for 7-day disease risk projection.
          </p>
        </div>

        <button className="btn btn-secondary btn-sm" onClick={() => loadRisk(customLat, customLon)} disabled={loading}>
          <RefreshCw size={15} className={loading ? 'animate-spin' : ''} />
          <span>Refresh Weather Feeds</span>
        </button>
      </div>

      {/* Location Bar */}
      <div className="glass-card" style={{ padding: '1.25rem', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <MapPin size={20} color="var(--primary-600)" />
          <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>Preset Farm Belts:</span>
          <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
            {locations.map((loc, idx) => (
              <button
                key={idx}
                type="button"
                className={`btn btn-sm ${selectedLocation.label === loc.label ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => handleLocationPreset(loc)}
              >
                {loc.label}
              </button>
            ))}
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <input
            type="number"
            step="0.0001"
            className="form-input"
            value={customLat}
            onChange={(e) => setCustomLat(e.target.value)}
            style={{ width: '110px', padding: '0.35rem 0.5rem' }}
            placeholder="Lat"
          />
          <input
            type="number"
            step="0.0001"
            className="form-input"
            value={customLon}
            onChange={(e) => setCustomLon(e.target.value)}
            style={{ width: '110px', padding: '0.35rem 0.5rem' }}
            placeholder="Lon"
          />
          <button className="btn btn-secondary btn-sm" onClick={handleCustomApply}>
            Apply
          </button>
        </div>
      </div>

      {riskData && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Weather Telemetry Row */}
          <div className="grid-3">
            {/* Temperature */}
            <div className="glass-card" style={{ padding: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div style={{ background: '#fff7ed', padding: '0.85rem', borderRadius: '0.75rem', color: '#ea580c' }}>
                <Thermometer size={24} />
              </div>
              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>TEMPERATURE (2M)</div>
                <div style={{ fontSize: '1.4rem', fontWeight: 800 }}>
                  {riskData.weather_parameters.temperature_max_c}°C / {riskData.weather_parameters.temperature_min_c}°C
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Diurnal Max / Min Range</div>
              </div>
            </div>

            {/* Relative Humidity */}
            <div className="glass-card" style={{ padding: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div style={{ background: '#ecfdf5', padding: '0.85rem', borderRadius: '0.75rem', color: 'var(--primary-600)' }}>
                <Droplets size={24} />
              </div>
              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>RELATIVE HUMIDITY</div>
                <div style={{ fontSize: '1.4rem', fontWeight: 800 }}>
                  {riskData.weather_parameters.relative_humidity_pct}%
                </div>
                <div style={{ fontSize: '0.75rem', color: riskData.weather_parameters.relative_humidity_pct > 80 ? 'var(--danger-600)' : 'var(--text-muted)' }}>
                  {riskData.weather_parameters.relative_humidity_pct > 80 ? 'Spore Germination Critical' : 'Normal Baseline'}
                </div>
              </div>
            </div>

            {/* Precipitation & Solar */}
            <div className="glass-card" style={{ padding: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div style={{ background: '#eff6ff', padding: '0.85rem', borderRadius: '0.75rem', color: '#2563eb' }}>
                <CloudRain size={24} />
              </div>
              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>PRECIPITATION & INSOLATION</div>
                <div style={{ fontSize: '1.4rem', fontWeight: 800 }}>
                  {riskData.weather_parameters.precipitation_mm} mm
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  Solar: {riskData.weather_parameters.solar_radiation_mj} MJ/m² • Wind: {riskData.weather_parameters.wind_speed_ms} m/s
                </div>
              </div>
            </div>
          </div>

          {/* Disease Outbreak Predictions */}
          <div>
            <h3 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>
              Projected 7-Day Disease Outbreak Probabilities for {activeCrop}
            </h3>

            <div className="grid-2">
              {riskData.predictions.map((pred, idx) => (
                <div key={idx} className="glass-card" style={{ padding: '1.5rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
                    <div style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--primary-900)' }}>
                      {pred.disease_name}
                    </div>
                    <span
                      className={`badge ${
                        pred.risk_level === 'High'
                          ? 'badge-risk-high'
                          : pred.risk_level === 'Moderate'
                          ? 'badge-risk-moderate'
                          : 'badge-risk-low'
                      }`}
                    >
                      {pred.risk_level} Risk ({(pred.outbreak_probability * 100).toFixed(0)}%)
                    </span>
                  </div>

                  {/* Risk Progress Bar */}
                  <div style={{ background: 'var(--surface-subtle)', height: '10px', borderRadius: '9999px', overflow: 'hidden', marginBottom: '1rem' }}>
                    <div
                      style={{
                        height: '100%',
                        width: `${pred.outbreak_probability * 100}%`,
                        background:
                          pred.risk_level === 'High'
                            ? 'linear-gradient(90deg, #f59e0b, #ef4444)'
                            : pred.risk_level === 'Moderate'
                            ? 'linear-gradient(90deg, #10b981, #f59e0b)'
                            : 'var(--primary-500)',
                        borderRadius: '9999px',
                        transition: 'width 0.4s ease',
                      }}
                    />
                  </div>

                  {/* Primary Microclimate Risk Factors */}
                  <div>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.4rem' }}>
                      PRIMARY METEOROLOGICAL DRIVERS:
                    </div>
                    <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                      {pred.primary_risk_factors.map((factor, fIdx) => (
                        <li key={fIdx} style={{ fontSize: '0.825rem', display: 'flex', alignItems: 'flex-start', gap: '0.4rem', color: 'var(--text-main)' }}>
                          <span style={{ color: pred.risk_level === 'High' ? 'var(--danger-500)' : 'var(--primary-600)', marginTop: '2px' }}>
                            •
                          </span>
                          <span>{factor}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
