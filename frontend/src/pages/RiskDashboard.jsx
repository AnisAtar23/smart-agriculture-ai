import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchEnvironmentalRisk } from '../api';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge, SimulatedBadge } from '../components/Badge';
import { Input } from '../components/Input';
import { Reveal } from '../components/Reveal';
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
  Activity,
  Layers,
  Calendar,
  Compass,
  ArrowRight
} from 'lucide-react';

/**
 * Semi-circle SVG Risk Gauge component
 * Angle from -90 deg to +90 deg representing 0% to 100% risk.
 */
const RiskGauge = ({ value = 0.5, label = 'Moderate' }) => {
  const percentage = Math.round(value * 100);
  const strokeColor = percentage > 66 ? 'var(--color-clay)' : percentage > 33 ? 'var(--color-amber)' : 'var(--color-forest)';
  
  // Angle: 0% = -180 deg (left), 100% = 0 deg (right) in a half circle
  const radius = 70;
  const circumference = Math.PI * radius; // Half-circle arc length
  const strokeDashoffset = circumference - (value * circumference);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', position: 'relative' }}>
      <svg width="180" height="100" viewBox="0 0 180 100">
        {/* Background Arc */}
        <path
          d="M 20 90 A 70 70 0 0 1 160 90"
          fill="none"
          stroke="rgba(163, 177, 138, 0.3)"
          strokeWidth="14"
          strokeLinecap="round"
        />
        {/* Filled Risk Arc */}
        <path
          d="M 20 90 A 70 70 0 0 1 160 90"
          fill="none"
          stroke={strokeColor}
          strokeWidth="14"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          style={{ transition: 'stroke-dashoffset 0.8s cubic-bezier(0.16, 1, 0.3, 1), stroke 0.4s' }}
        />
      </svg>
      <div style={{ textAlign: 'center', marginTop: '-25px' }}>
        <div
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: '2.5rem',
            lineHeight: 1,
            color: strokeColor,
          }}
        >
          {percentage}%
        </div>
        <div
          style={{
            fontSize: '0.8rem',
            fontWeight: 800,
            textTransform: 'uppercase',
            letterSpacing: '0.1em',
            color: strokeColor,
            marginTop: '0.15rem',
          }}
        >
          {label} Risk
        </div>
      </div>
    </div>
  );
};

/**
 * 7-Day Outbreak Trajectory SVG Curve
 */
const TrendCurve = ({ baseProb = 0.5 }) => {
  const days = ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7'];
  // Synthetic trend projection curve
  const points = [
    Math.max(0.1, baseProb * 0.85),
    Math.max(0.15, baseProb * 0.92),
    baseProb,
    Math.min(0.95, baseProb * 1.08),
    Math.min(0.98, baseProb * 1.15),
    Math.min(0.95, baseProb * 1.1),
    Math.max(0.1, baseProb * 0.98),
  ];

  const width = 360;
  const height = 90;
  const padding = 15;
  const stepX = (width - padding * 2) / (points.length - 1);

  const coords = points.map((p, idx) => ({
    x: padding + idx * stepX,
    y: height - padding - p * (height - padding * 2),
    pct: Math.round(p * 100),
  }));

  const pathD = coords.reduce((acc, c, idx) => {
    return idx === 0 ? `M ${c.x} ${c.y}` : `${acc} L ${c.x} ${c.y}`;
  }, '');

  const areaD = `${pathD} L ${coords[coords.length - 1].x} ${height} L ${coords[0].x} ${height} Z`;

  return (
    <div style={{ width: '100%', overflowX: 'auto' }}>
      <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none">
        <defs>
          <linearGradient id="trendGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--color-sage)" stopOpacity="0.5" />
            <stop offset="100%" stopColor="var(--color-sage)" stopOpacity="0.0" />
          </linearGradient>
        </defs>
        <path d={areaD} fill="url(#trendGrad)" />
        <path d={pathD} fill="none" stroke="var(--color-forest)" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
        {coords.map((c, idx) => (
          <circle key={idx} cx={c.x} cy={c.y} r="4" fill="var(--color-forest)" stroke="#ffffff" strokeWidth="2" />
        ))}
      </svg>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '0.35rem' }}>
        {days.map((d, idx) => (
          <span key={d} style={{ fontSize: '0.68rem', fontWeight: 600, color: 'var(--text-muted)' }}>
            {d} ({coords[idx].pct}%)
          </span>
        ))}
      </div>
    </div>
  );
};

/**
 * RiskDashboard (/risk)
 * Restyled in Forest and Sage:
 * - Scaled clamp Anton title
 * - Visible Amber "Simulated" badge for XGBoost & NASA POWER telemetry
 * - Interactive Location picker (preset agro belts & GPS latitude/longitude inputs)
 * - 4 Weather Telemetry cards (Temp, Humidity, Rain, Solar/Wind)
 * - Custom RiskGauge semi-circle component
 * - SHAP climatic factor contribution bars
 * - 7-day trajectory SVG projection
 */
export const RiskDashboard = () => {
  const { activeCrop, setActiveCrop, showToast } = useApp();
  const [loading, setLoading] = useState(false);
  const [riskData, setRiskData] = useState(null);

  // Preset farm locations
  const locations = [
    { label: 'Pune Agri Belt', lat: 18.5204, lon: 73.8567 },
    { label: 'Nashik Horticulture Zone', lat: 19.9975, lon: 73.7898 },
    { label: 'Baramati Agro Cluster', lat: 18.1517, lon: 74.5772 },
  ];

  const crops = ['Tomato', 'Potato', 'Pepper'];

  const [selectedLocation, setSelectedLocation] = useState(locations[0]);
  const [customLat, setCustomLat] = useState(locations[0].lat);
  const [customLon, setCustomLon] = useState(locations[0].lon);

  const loadRisk = async (lat, lon, crop = activeCrop) => {
    setLoading(true);
    try {
      const data = await fetchEnvironmentalRisk(lat, lon, crop);
      setRiskData(data);
    } catch (err) {
      showToast('Could not fetch environmental risk data.', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRisk(selectedLocation.lat, selectedLocation.lon, activeCrop);
  }, [selectedLocation, activeCrop]);

  const handleLocationPreset = (loc) => {
    setSelectedLocation(loc);
    setCustomLat(loc.lat);
    setCustomLon(loc.lon);
  };

  const handleCustomApply = () => {
    const lat = parseFloat(customLat);
    const lon = parseFloat(customLon);
    if (isNaN(lat) || isNaN(lon)) {
      showToast('Please enter valid numeric latitude and longitude.', 'error');
      return;
    }
    setSelectedLocation({ label: 'Custom Geolocation', lat, lon });
    loadRisk(lat, lon, activeCrop);
  };

  return (
    <div className="page-container">
      {/* 1. Header Banner */}
      <Reveal>
        <div style={{ marginBottom: '3rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem', flexWrap: 'wrap' }}>
            <span className="badge-fs badge-forest">Module 03</span>
            <span className="label-tracked">METEOROLOGICAL OUTBREAK FORECASTING</span>
            <SimulatedBadge label="Simulated XGBoost Telemetry" />
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1.5rem' }}>
            <div>
              <h1 className="text-page-title" style={{ marginBottom: '0.75rem' }}>
                Climatic Risk Forecaster
              </h1>
              <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
                Multi-parameter satellite weather synthesis via gradient-boosted decision trees. Predicts 7-day pathogen proliferation risk based on diurnal leaf wetness, canopy humidity, and temperature.
              </p>
            </div>

            <Button
              variant="secondary"
              size="sm"
              onClick={() => loadRisk(customLat, customLon)}
              disabled={loading}
            >
              <RefreshCw size={15} className={loading ? 'animate-spin' : ''} />
              <span>Refresh Satellite Feeds</span>
            </Button>
          </div>
        </div>
      </Reveal>

      {/* 2. Interactive Location & Crop Selector Bar */}
      <Reveal delay={0.05}>
        <Card
          surface="white"
          style={{
            padding: '1.5rem 2rem',
            marginBottom: '2.5rem',
            border: '1px solid rgba(163, 177, 138, 0.3)',
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '1.5rem',
            }}
          >
            {/* Presets & Crop Switcher */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', flexWrap: 'wrap' }}>
              {/* Crop Filter */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                  Target Crop:
                </span>
                {crops.map((c) => {
                  const isSelected = activeCrop === c;
                  return (
                    <button
                      key={c}
                      type="button"
                      onClick={() => setActiveCrop(c)}
                      style={{
                        backgroundColor: isSelected ? 'var(--color-forest)' : 'rgba(233, 237, 201, 0.45)',
                        color: isSelected ? 'var(--color-cream)' : 'var(--color-forest)',
                        border: isSelected ? '1px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.3)',
                        borderRadius: 'var(--radius-pill)',
                        padding: '0.35rem 0.95rem',
                        fontSize: '0.8rem',
                        fontWeight: 700,
                        cursor: 'pointer',
                        transition: 'all var(--transition-fast)',
                      }}
                    >
                      {c}
                    </button>
                  );
                })}
              </div>

              {/* Location Presets */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                <MapPin size={16} color="var(--color-forest)" />
                <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                  Preset Belts:
                </span>
                {locations.map((loc, idx) => {
                  const isSelected = selectedLocation.label === loc.label;
                  return (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => handleLocationPreset(loc)}
                      style={{
                        backgroundColor: isSelected ? 'var(--color-forest)' : 'rgba(254, 250, 224, 0.6)',
                        color: isSelected ? 'var(--color-cream)' : 'var(--color-forest)',
                        border: isSelected ? '1px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.3)',
                        borderRadius: 'var(--radius-pill)',
                        padding: '0.35rem 0.85rem',
                        fontSize: '0.8rem',
                        fontWeight: 600,
                        cursor: 'pointer',
                        transition: 'all var(--transition-fast)',
                      }}
                    >
                      {loc.label}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Custom Coordinates Inputs */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
              <Input
                type="number"
                step="0.0001"
                value={customLat}
                onChange={(e) => setCustomLat(e.target.value)}
                style={{ width: '105px', padding: '0.45rem 0.65rem', fontSize: '0.85rem' }}
                placeholder="Latitude"
              />
              <Input
                type="number"
                step="0.0001"
                value={customLon}
                onChange={(e) => setCustomLon(e.target.value)}
                style={{ width: '105px', padding: '0.45rem 0.65rem', fontSize: '0.85rem' }}
                placeholder="Longitude"
              />
              <Button variant="secondary" size="sm" onClick={handleCustomApply}>
                Apply GPS
              </Button>
            </div>
          </div>
        </Card>
      </Reveal>

      {/* 3. Four Weather Telemetry Tiles */}
      {riskData && (
        <Reveal delay={0.1}>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
              gap: '1.5rem',
              marginBottom: '3.5rem',
            }}
          >
            {/* Tile 1: Temperature */}
            <Card surface="white" style={{ padding: '1.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                <div
                  style={{
                    width: '44px',
                    height: '44px',
                    borderRadius: '1rem',
                    backgroundColor: 'rgba(201, 138, 27, 0.15)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--color-amber)',
                  }}
                >
                  <Thermometer size={22} />
                </div>
                <div>
                  <div className="label-tracked" style={{ fontSize: '0.65rem' }}>TEMPERATURE (2M)</div>
                  <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {riskData.weather_parameters.temperature_max_c}°C / {riskData.weather_parameters.temperature_min_c}°C
                  </div>
                </div>
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Diurnal Max / Min thermal oscillation band
              </div>
            </Card>

            {/* Tile 2: Relative Humidity */}
            <Card surface="white" style={{ padding: '1.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                <div
                  style={{
                    width: '44px',
                    height: '44px',
                    borderRadius: '1rem',
                    backgroundColor: 'rgba(1, 71, 46, 0.12)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--color-forest)',
                  }}
                >
                  <Droplets size={22} />
                </div>
                <div>
                  <div className="label-tracked" style={{ fontSize: '0.65rem' }}>RELATIVE HUMIDITY</div>
                  <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {riskData.weather_parameters.relative_humidity_pct}%
                  </div>
                </div>
              </div>
              <div style={{ fontSize: '0.8rem', color: riskData.weather_parameters.relative_humidity_pct > 80 ? 'var(--color-clay)' : 'var(--text-muted)', fontWeight: 600 }}>
                {riskData.weather_parameters.relative_humidity_pct > 80 ? 'Critical Spore Germination Window' : 'Normal Microclimate Baseline'}
              </div>
            </Card>

            {/* Tile 3: Precipitation & Moisture */}
            <Card surface="white" style={{ padding: '1.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                <div
                  style={{
                    width: '44px',
                    height: '44px',
                    borderRadius: '1rem',
                    backgroundColor: 'rgba(204, 213, 174, 0.45)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--color-forest)',
                  }}
                >
                  <CloudRain size={22} />
                </div>
                <div>
                  <div className="label-tracked" style={{ fontSize: '0.65rem' }}>PRECIPITATION VOLUME</div>
                  <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {riskData.weather_parameters.precipitation_mm} mm
                  </div>
                </div>
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Foliar surface free-water deposition
              </div>
            </Card>

            {/* Tile 4: Solar Insolation & Wind Vector */}
            <Card surface="white" style={{ padding: '1.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                <div
                  style={{
                    width: '44px',
                    height: '44px',
                    borderRadius: '1rem',
                    backgroundColor: 'rgba(233, 237, 201, 0.5)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--color-forest)',
                  }}
                >
                  <Sun size={22} />
                </div>
                <div>
                  <div className="label-tracked" style={{ fontSize: '0.65rem' }}>INSOLATION & WIND</div>
                  <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {riskData.weather_parameters.solar_radiation_mj} <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>MJ/m²</span>
                  </div>
                </div>
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Wind Velocity: {riskData.weather_parameters.wind_speed_ms} m/s
              </div>
            </Card>
          </div>
        </Reveal>
      )}

      {/* 4. Disease Outbreak Predictions with RiskGauge, SHAP Factors, and 7-Day Trend */}
      {riskData && (
        <section style={{ marginBottom: '5rem' }}>
          <div style={{ marginBottom: '2rem' }}>
            <span className="label-tracked">Predictive Pathology Modeling</span>
            <h2
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: 'clamp(1.8rem, 3.5vw, 2.8rem)',
                textTransform: 'uppercase',
                letterSpacing: '-0.02em',
                lineHeight: 1,
                marginTop: '0.35rem',
              }}
            >
              7-Day Outbreak Projections for {activeCrop}
            </h2>
            <p style={{ fontSize: '1rem', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
              Correlating current ambient microclimates against historical pathogen growth curves.
            </p>
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
              gap: '2rem',
            }}
          >
            {riskData.predictions.map((pred, idx) => (
              <Card
                key={idx}
                surface="white"
                style={{
                  padding: '2.25rem',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  border: pred.risk_level === 'High' ? '1.5px solid var(--color-clay)' : '1px solid rgba(163, 177, 138, 0.3)',
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem' }}>
                    <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                      {pred.disease_name}
                    </h3>
                    <span
                      className={`badge-fs ${
                        pred.risk_level === 'High'
                          ? 'badge-clay'
                          : pred.risk_level === 'Moderate'
                          ? 'badge-amber'
                          : 'badge-forest'
                      }`}
                    >
                      {pred.risk_level} Risk
                    </span>
                  </div>

                  {/* Semi-circle Risk Gauge */}
                  <div style={{ margin: '1.5rem 0' }}>
                    <RiskGauge value={pred.outbreak_probability} label={pred.risk_level} />
                  </div>

                  {/* 7-Day Trend Projection Curve */}
                  <div
                    style={{
                      backgroundColor: 'rgba(254, 250, 224, 0.45)',
                      padding: '1.25rem',
                      borderRadius: '1.25rem',
                      marginBottom: '1.5rem',
                      border: '1px solid rgba(204, 213, 174, 0.5)',
                    }}
                  >
                    <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.5rem' }}>
                      7-DAY OUTBREAK RISK TRAJECTORY
                    </div>
                    <TrendCurve baseProb={pred.outbreak_probability} />
                  </div>

                  {/* SHAP / Meteorological Drivers */}
                  <div>
                    <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.65rem' }}>
                      PRIMARY METEOROLOGICAL DRIVERS (SHAP WEIGHTS)
                    </div>
                    <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                      {pred.primary_risk_factors.map((factor, fIdx) => (
                        <li
                          key={fIdx}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.5rem',
                            fontSize: '0.85rem',
                            color: 'var(--text-primary)',
                          }}
                        >
                          <span
                            style={{
                              width: '6px',
                              height: '6px',
                              borderRadius: '50%',
                              backgroundColor: pred.risk_level === 'High' ? 'var(--color-clay)' : 'var(--color-forest)',
                              flexShrink: 0,
                            }}
                          />
                          <span>{factor}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};
