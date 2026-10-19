import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  Droplets,
  Thermometer,
  CloudRain,
  Sprout,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  TrendingDown,
  Activity,
  Layers
} from 'lucide-react';

/**
 * Screen 5: Crop Risk Analysis Page (/risk)
 * Matches reference mockup:
 * - Title: Crop Risk Analysis
 * - Subtitle: Predict disease risk, yield impact and get early warnings.
 * - Top Filter Card: Select Crop, Select Region, Season, and ANALYZE RISK button
 * - 3 Columns below:
 *   1. Risk Prediction (Semicircle Gauge: 35% Medium Risk)
 *   2. Risk Factors (High humidity, Temperature, Recent rainfall, Crop stage)
 *   3. Expected Impact (Yield Loss 10-25%, Disease Probability 35%, Recommended Actions)
 */
export const RiskDashboard = () => {
  const { showToast } = useApp();

  const [selectedCrop, setSelectedCrop] = useState('Tomato');
  const [selectedRegion, setSelectedRegion] = useState('Maharashtra');
  const [selectedSeason, setSelectedSeason] = useState('Kharif 2026');
  const [loading, setLoading] = useState(false);

  const [riskPercent, setRiskPercent] = useState(35);
  const [riskLabel, setRiskLabel] = useState('Medium');

  const handleAnalyze = () => {
    setLoading(true);
    setTimeout(() => {
      setLoading(false);
      showToast(`Risk recalculated for ${selectedCrop} in ${selectedRegion}`);
    }, 400);
  };

  // Semi-circle gauge calculation (radius 60, circumference ~188.5)
  const radius = 60;
  const circumference = Math.PI * radius;
  const strokeDashoffset = circumference - (riskPercent / 100) * circumference;

  return (
    <div className="page-container" style={{ maxWidth: '1180px' }}>
      {/* Page Header matching Screen 5 */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 className="text-page-title" style={{ marginBottom: '0.45rem' }}>
          Crop Risk Analysis
        </h1>
        <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)' }}>
          Predict disease risk, yield impact and get early warnings.
        </p>
      </div>

      {/* Top Filter Card (Screen 5) */}
      <div
        className="agri-card"
        style={{
          padding: '1.5rem 2rem',
          marginBottom: '2.5rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: '1.5rem',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', flexWrap: 'wrap', flex: 1 }}>
          {/* Select Crop */}
          <div style={{ minWidth: '160px', flex: 1 }}>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.35rem' }}>
              Select Crop
            </label>
            <select
              value={selectedCrop}
              onChange={(e) => setSelectedCrop(e.target.value)}
              className="agri-input"
              style={{ padding: '0.65rem 1rem' }}
            >
              <option value="Tomato">Tomato</option>
              <option value="Potato">Potato</option>
              <option value="Chilli">Chilli / Pepper</option>
              <option value="Rice">Rice</option>
              <option value="Cotton">Cotton</option>
            </select>
          </div>

          {/* Select Region */}
          <div style={{ minWidth: '160px', flex: 1 }}>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.35rem' }}>
              Select Region
            </label>
            <select
              value={selectedRegion}
              onChange={(e) => setSelectedRegion(e.target.value)}
              className="agri-input"
              style={{ padding: '0.65rem 1rem' }}
            >
              <option value="Maharashtra">Maharashtra (Pune / Nashik)</option>
              <option value="Karnataka">Karnataka (Belagavi / Hubli)</option>
              <option value="Gujarat">Gujarat (Surat / Anand)</option>
              <option value="Punjab">Punjab (Ludhiana / Bathinda)</option>
            </select>
          </div>

          {/* Season */}
          <div style={{ minWidth: '160px', flex: 1 }}>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.35rem' }}>
              Season
            </label>
            <select
              value={selectedSeason}
              onChange={(e) => setSelectedSeason(e.target.value)}
              className="agri-input"
              style={{ padding: '0.65rem 1rem' }}
            >
              <option value="Kharif 2026">Kharif 2026</option>
              <option value="Rabi 2025-26">Rabi 2025-26</option>
              <option value="Summer 2026">Summer 2026</option>
            </select>
          </div>
        </div>

        <button
          type="button"
          className="btn-agri-primary"
          onClick={handleAnalyze}
          style={{ height: '46px', alignSelf: 'flex-end', padding: '0.75rem 2rem' }}
        >
          {loading ? 'CALCULATING...' : 'ANALYZE RISK'}
        </button>
      </div>

      {/* 3-Column Risk Grid matching Screen 5 */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '2rem',
          alignItems: 'stretch',
        }}
      >
        {/* Column 1: Risk Prediction Gauge */}
        <div className="agri-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.5rem' }}>
              Risk Prediction
            </h3>

            {/* Semicircle Gauge Graphic (Screen 5) */}
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', marginTop: '1rem' }}>
              <svg width="180" height="100" viewBox="0 0 180 100">
                <path
                  d="M 30 90 A 60 60 0 0 1 150 90"
                  fill="none"
                  stroke="#e2e8d8"
                  strokeWidth="14"
                  strokeLinecap="round"
                />
                <path
                  d="M 30 90 A 60 60 0 0 1 150 90"
                  fill="none"
                  stroke="#f59e0b"
                  strokeWidth="14"
                  strokeLinecap="round"
                  strokeDasharray={circumference}
                  strokeDashoffset={strokeDashoffset}
                  style={{ transition: 'stroke-dashoffset 0.8s ease' }}
                />
              </svg>
              <div style={{ textAlign: 'center', marginTop: '-20px' }}>
                <div style={{ fontSize: '1.85rem', fontWeight: 900, color: 'var(--color-forest)', lineHeight: 1 }}>
                  {riskPercent}%
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: 800, color: '#d97706', marginTop: '0.2rem' }}>
                  Medium Risk
                </div>
              </div>
            </div>
          </div>

          <div style={{ marginTop: '2rem', paddingTop: '1rem', borderTop: '1px solid var(--color-card-border)', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            <strong>Risk Level:</strong> <span style={{ color: '#d97706', fontWeight: 700 }}>{riskLabel}</span>
          </div>
        </div>

        {/* Column 2: Risk Factors */}
        <div className="agri-card">
          <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
            Risk Factors
          </h3>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {/* Factor 1: Humidity */}
            <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#fee2e2', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                <Droplets size={16} color="#dc2626" />
              </div>
              <div>
                <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--color-forest)' }}>
                  High humidity
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  Increases fungal diseases
                </div>
              </div>
            </div>

            {/* Factor 2: Temperature */}
            <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#fef3c7', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                <Thermometer size={16} color="#d97706" />
              </div>
              <div>
                <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--color-forest)' }}>
                  Temperature: 24-28°C
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  Favorable for disease growth
                </div>
              </div>
            </div>

            {/* Factor 3: Rainfall */}
            <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#e0f2fe', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                <CloudRain size={16} color="#0284c7" />
              </div>
              <div>
                <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--color-forest)' }}>
                  Recent rainfall
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  May increase infection risk
                </div>
              </div>
            </div>

            {/* Factor 4: Crop stage */}
            <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#e8f5e9', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                <Sprout size={16} color="var(--color-accent-green)" />
              </div>
              <div>
                <div style={{ fontWeight: 800, fontSize: '0.875rem', color: 'var(--color-forest)' }}>
                  Crop stage
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  Vegetative stage - vulnerable
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Column 3: Expected Impact */}
        <div className="agri-card">
          <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
            Expected Impact
          </h3>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.75rem', marginBottom: '1.5rem' }}>
            <div style={{ backgroundColor: '#f8f9f3', padding: '0.75rem', borderRadius: '12px', border: '1px solid var(--color-card-border)' }}>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontWeight: 700 }}>
                Yield Loss
              </div>
              <div style={{ fontSize: '1.15rem', fontWeight: 900, color: '#dc2626', marginTop: '0.2rem' }}>
                10-25%
              </div>
            </div>
            <div style={{ backgroundColor: '#f8f9f3', padding: '0.75rem', borderRadius: '12px', border: '1px solid var(--color-card-border)' }}>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontWeight: 700 }}>
                Disease Probability
              </div>
              <div style={{ fontSize: '1.15rem', fontWeight: 900, color: '#d97706', marginTop: '0.2rem' }}>
                35%
              </div>
            </div>
          </div>

          <div>
            <h4 style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.65rem', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
              Recommended Actions
            </h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem', fontSize: '0.825rem', color: 'var(--text-secondary)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CheckCircle2 size={14} color="var(--color-accent-green)" />
                <span>Regular monitoring</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CheckCircle2 size={14} color="var(--color-accent-green)" />
                <span>Preventive spraying</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CheckCircle2 size={14} color="var(--color-accent-green)" />
                <span>Improve drainage</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CheckCircle2 size={14} color="var(--color-accent-green)" />
                <span>Use resistant varieties</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
