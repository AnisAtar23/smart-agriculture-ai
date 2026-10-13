import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchRecommendations } from '../api';
import {
  ShieldCheck,
  CheckCircle2,
  FileText,
  Clock,
  FlaskConical,
  Award,
  ArrowRight,
  Filter,
} from 'lucide-react';

export const RecommendationsPage = () => {
  const { activeCrop, activeDiagnosis, setActiveTab } = useApp();
  const [selectedDisease, setSelectedDisease] = useState(
    activeDiagnosis?.detection?.disease_name || 'Early Blight'
  );
  const [selectedSeverity, setSelectedSeverity] = useState(
    activeDiagnosis?.detection?.severity_level || 'Moderate'
  );
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [loading, setLoading] = useState(false);
  const [recommendations, setRecommendations] = useState(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const data = await fetchRecommendations(activeCrop, selectedDisease, selectedSeverity);
      setRecommendations(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [activeCrop, selectedDisease, selectedSeverity]);

  const categories = ['ALL', 'Biological', 'Organic', 'Conventional Chemical', 'Cultural'];

  const filteredOptions = recommendations?.options?.filter((opt) => {
    if (categoryFilter === 'ALL') return true;
    return opt.category.toLowerCase().includes(categoryFilter.toLowerCase());
  }) || [];

  return (
    <div>
      {/* Header */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.85rem', marginBottom: '0.35rem' }}>
          Evidence-Ranked Management Guidance
        </h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
          Grounded in multi-location field trials and CIBRC approvals. Options are dynamically ranked by scientific efficacy grade and observed disease severity.
        </p>
      </div>

      {/* Filter Ribbon */}
      <div
        className="glass-card"
        style={{
          padding: '1.25rem',
          marginBottom: '1.5rem',
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '1rem',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>CROP</label>
            <div style={{ fontWeight: 800, fontSize: '1.05rem', color: 'var(--primary-800)' }}>{activeCrop}</div>
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>TARGET PATHOGEN</label>
            <select
              className="form-select"
              value={selectedDisease}
              onChange={(e) => setSelectedDisease(e.target.value)}
              style={{ padding: '0.35rem 0.6rem', fontSize: '0.85rem', minWidth: '160px' }}
            >
              <option value="Early Blight">Early Blight (Alternaria solani)</option>
              <option value="Late Blight">Late Blight (Phytophthora infestans)</option>
              <option value="Bacterial Spot">Bacterial Spot / Wilt</option>
            </select>
          </div>

          <div>
            <label style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>OBSERVED SEVERITY</label>
            <select
              className="form-select"
              value={selectedSeverity}
              onChange={(e) => setSelectedSeverity(e.target.value)}
              style={{ padding: '0.35rem 0.6rem', fontSize: '0.85rem' }}
            >
              <option value="Low">Low (&lt;5% leaf area)</option>
              <option value="Moderate">Moderate (5-20% leaf area)</option>
              <option value="High">High (20-40% leaf area)</option>
              <option value="Severe">Severe (&gt;40% defoliation)</option>
            </select>
          </div>
        </div>

        {/* Category Pills */}
        <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
          {categories.map((cat) => (
            <button
              key={cat}
              className={`btn btn-sm ${categoryFilter === cat ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setCategoryFilter(cat)}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Cards List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        {filteredOptions.map((opt) => (
          <div key={opt.id} className="glass-card glass-card-interactive" style={{ padding: '1.75rem' }}>
            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem', marginBottom: '0.85rem' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.35rem' }}>
                  <span
                    className={`badge ${
                      opt.category.includes('Biological')
                        ? 'badge-grade-a'
                        : opt.category.includes('Organic')
                        ? 'badge-grade-b'
                        : 'badge-risk-moderate'
                    }`}
                  >
                    {opt.category}
                  </span>
                  {opt.evidence && (
                    <span className="badge badge-grade-a" title={`Based on ${opt.evidence.trial_count} field trials`}>
                      <Award size={13} />
                      {opt.evidence.confidence_grade} ({opt.evidence.efficacy_rate_pct}% Efficacy)
                    </span>
                  )}
                </div>

                <h3 style={{ fontSize: '1.3rem', color: 'var(--text-main)' }}>{opt.title}</h3>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
                  <strong>Active Agent:</strong> {opt.active_ingredient_or_method}
                </div>
              </div>

              {/* Suitability Score Gauge */}
              <div style={{ textAlign: 'right' }}>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>SUITABILITY SCORE</div>
                <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--primary-700)' }}>
                  {(opt.suitability_score * 100).toFixed(0)}%
                </div>
              </div>
            </div>

            {/* Application & Dosage Grid */}
            <div
              style={{
                background: 'var(--surface-subtle)',
                borderRadius: '0.75rem',
                padding: '1rem 1.25rem',
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
                gap: '1rem',
                margin: '1rem 0',
                fontSize: '0.85rem',
              }}
            >
              <div>
                <strong style={{ display: 'block', color: 'var(--text-main)', marginBottom: '0.2rem' }}>
                  Dosage & Method:
                </strong>
                <span style={{ color: 'var(--text-muted)' }}>{opt.dosage_and_application}</span>
              </div>
              <div>
                <strong style={{ display: 'block', color: 'var(--text-main)', marginBottom: '0.2rem' }}>
                  Timing & Spray Guidance:
                </strong>
                <span style={{ color: 'var(--text-muted)' }}>{opt.timing_guidelines}</span>
              </div>
              <div>
                <strong style={{ display: 'block', color: 'var(--text-main)', marginBottom: '0.2rem' }}>
                  Pre-Harvest Interval (PHI):
                </strong>
                <span style={{ color: 'var(--text-muted)' }}>
                  {opt.safety_interval_days === 0 ? '0 Days (Zero Residue / Organic)' : `${opt.safety_interval_days} Days`}
                </span>
              </div>
            </div>

            {/* Evidence Citation & Action */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem', borderTop: '1px solid var(--surface-border)', paddingTop: '1rem' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <FileText size={16} />
                <span>
                  <strong>Scientific Source:</strong> {opt.evidence?.citation || 'State Agriculture Advisory'} ({opt.evidence?.source_type})
                </span>
              </div>

              <button
                className="btn btn-outline-primary btn-sm"
                onClick={() => setActiveTab('marketplace')}
              >
                <span>Find Commercial Products</span>
                <ArrowRight size={14} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
