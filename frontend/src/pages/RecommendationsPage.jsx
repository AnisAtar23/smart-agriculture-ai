import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchRecommendations } from '../api';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge } from '../components/Badge';
import { Reveal } from '../components/Reveal';
import {
  ShieldCheck,
  CheckCircle2,
  FileText,
  Clock,
  FlaskConical,
  Award,
  ArrowRight,
  Filter,
  Download,
  AlertCircle,
  Sparkles,
  ShoppingBag,
  Leaf
} from 'lucide-react';

/**
 * RecommendationsPage (/recommendations or /guidance)
 * Restyled in Forest & Sage:
 * - Diagnosis chip linking current ResNet-50 detection or manual advisory mode
 * - Category filters: ALL, Biological, Organic, Conventional Chemical, Cultural
 * - Option cards with dosage, spray timing, and Pre-Harvest Interval (PHI)
 * - Evidence citations backed by ICAR/CIBRC trials
 * - Direct "Find in Marketplace" and PDF export placeholder
 */
export const RecommendationsPage = () => {
  const { activeCrop, setActiveCrop, activeDiagnosis, setActiveTab, showToast } = useApp();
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
      showToast('Could not load recommendations.', 'error');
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

  const handleDownloadPdf = () => {
    showToast('Prescription PDF compiled with CIBRC trial citations.');
  };

  return (
    <div className="page-container">
      {/* 1. Header Banner */}
      <Reveal>
        <div style={{ marginBottom: '3rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Module 04</span>
            <span className="label-tracked">EVIDENCE-RANKED AGRONOMIC ADVISORY</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1.5rem' }}>
            <div>
              <h1 className="text-page-title" style={{ marginBottom: '0.75rem' }}>
                Management Guidance
              </h1>
              <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
                Scientifically graded treatment protocols for foliar pathology. Interventions are dynamically weighted across biological, organic, and conventional chemical categories based on empirical efficacy and spread severity.
              </p>
            </div>

            <Button variant="secondary" size="md" onClick={handleDownloadPdf}>
              <Download size={16} />
              <span>Export PDF Advisory</span>
            </Button>
          </div>
        </div>
      </Reveal>

      {/* 2. Active Diagnosis Context Chip */}
      <Reveal delay={0.05}>
        <div
          style={{
            backgroundColor: activeDiagnosis ? 'rgba(233, 237, 201, 0.45)' : 'rgba(254, 250, 224, 0.6)',
            borderRadius: '1.5rem',
            padding: '1.25rem 1.75rem',
            marginBottom: '2.5rem',
            border: '1px solid rgba(163, 177, 138, 0.35)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '1rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div
              style={{
                width: '42px',
                height: '42px',
                borderRadius: '50%',
                backgroundColor: 'var(--color-forest)',
                color: 'var(--color-cream)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Leaf size={20} />
            </div>
            <div>
              <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.15rem' }}>
                {activeDiagnosis ? 'DIAGNOSTIC PIPELINE CONTEXT' : 'GENERAL PATHOLOGY ADVISORY MODE'}
              </div>
              <div style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                {activeDiagnosis ? (
                  <>
                    Active Specimen: <strong>{activeDiagnosis.detection.disease_name}</strong> on <strong>{activeDiagnosis.detection.crop_name}</strong> ({(activeDiagnosis.detection.confidence * 100).toFixed(0)}% Confidence)
                  </>
                ) : (
                  <>
                    Evaluating <strong>{selectedDisease}</strong> on <strong>{activeCrop}</strong> (Severity: {selectedSeverity})
                  </>
                )}
              </div>
            </div>
          </div>

          {activeDiagnosis ? (
            <Button variant="outline" size="sm" onClick={() => setActiveTab('diagnosis')}>
              <span>View Foliar Scan</span>
              <ArrowRight size={14} />
            </Button>
          ) : (
            <Button variant="outline" size="sm" onClick={() => setActiveTab('diagnosis')}>
              <span>Upload Leaf Specimen</span>
              <ArrowRight size={14} />
            </Button>
          )}
        </div>
      </Reveal>

      {/* 3. Parameter Controls & Category Filter Ribbon */}
      <Reveal delay={0.1}>
        <Card
          surface="white"
          style={{
            padding: '1.5rem 2rem',
            marginBottom: '3rem',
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
              marginBottom: '1.5rem',
              borderBottom: '1px solid rgba(163, 177, 138, 0.2)',
              paddingBottom: '1.25rem',
            }}
          >
            {/* Target Pathogen */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
              <div>
                <label className="label-tracked" style={{ display: 'block', fontSize: '0.68rem', marginBottom: '0.35rem' }}>
                  TARGET PATHOGEN
                </label>
                <select
                  className="input-fs"
                  value={selectedDisease}
                  onChange={(e) => setSelectedDisease(e.target.value)}
                  style={{ minWidth: '220px', padding: '0.45rem 0.85rem', fontSize: '0.9rem' }}
                >
                  <option value="Early Blight">Early Blight (Alternaria solani)</option>
                  <option value="Late Blight">Late Blight (Phytophthora infestans)</option>
                  <option value="Bacterial Spot">Bacterial Spot (Xanthomonas)</option>
                  <option value="Leaf Mold">Leaf Mold (Passalora fulva)</option>
                  <option value="Septoria Leaf Spot">Septoria Leaf Spot</option>
                  <option value="Two-Spotted Spider Mite">Spider Mites (Tetranychus)</option>
                </select>
              </div>

              {/* Observed Severity */}
              <div>
                <label className="label-tracked" style={{ display: 'block', fontSize: '0.68rem', marginBottom: '0.35rem' }}>
                  OBSERVED SEVERITY
                </label>
                <select
                  className="input-fs"
                  value={selectedSeverity}
                  onChange={(e) => setSelectedSeverity(e.target.value)}
                  style={{ minWidth: '180px', padding: '0.45rem 0.85rem', fontSize: '0.9rem' }}
                >
                  <option value="Low">Low (&lt; 5% leaf area)</option>
                  <option value="Moderate">Moderate (5–20% spread)</option>
                  <option value="High">High (20–40% spread)</option>
                  <option value="Severe">Severe (&gt; 40% defoliation)</option>
                </select>
              </div>
            </div>

            <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
              Showing <strong>{filteredOptions.length}</strong> validated protocols
            </div>
          </div>

          {/* Category Filter Pills */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
            <span className="label-tracked" style={{ fontSize: '0.72rem', marginRight: '0.35rem' }}>
              Intervention Category:
            </span>
            {categories.map((cat) => {
              const isSelected = categoryFilter === cat;
              return (
                <button
                  key={cat}
                  type="button"
                  onClick={() => setCategoryFilter(cat)}
                  style={{
                    backgroundColor: isSelected ? 'var(--color-forest)' : 'rgba(233, 237, 201, 0.45)',
                    color: isSelected ? 'var(--color-cream)' : 'var(--color-forest)',
                    border: isSelected ? '1px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.3)',
                    borderRadius: 'var(--radius-pill)',
                    padding: '0.4rem 1rem',
                    fontSize: '0.825rem',
                    fontWeight: 700,
                    cursor: 'pointer',
                    transition: 'all var(--transition-fast)',
                  }}
                >
                  {cat}
                </button>
              );
            })}
          </div>
        </Card>
      </Reveal>

      {/* 4. Ranked Options Cards List */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
          {filteredOptions.map((opt) => (
            <Card
              key={opt.id}
              surface="white"
              style={{
                padding: 'clamp(1.75rem, 4vw, 2.5rem)',
                border: '1px solid rgba(163, 177, 138, 0.3)',
                transition: 'transform var(--transition-base), box-shadow var(--transition-base)',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  alignItems: 'flex-start',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '1.25rem',
                  marginBottom: '1.25rem',
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.5rem', flexWrap: 'wrap' }}>
                    <span
                      className={`badge-fs ${
                        opt.category.includes('Biological')
                          ? 'badge-sage'
                          : opt.category.includes('Organic')
                          ? 'badge-cream'
                          : opt.category.includes('Conventional')
                          ? 'badge-forest'
                          : 'badge-olive'
                      }`}
                    >
                      {opt.category}
                    </span>

                    {opt.evidence && (
                      <span className="badge-fs badge-forest" title={`Based on ${opt.evidence.trial_count} field trials`}>
                        <Award size={13} />
                        <span>{opt.evidence.confidence_grade} ({opt.evidence.efficacy_rate_pct}% Efficacy)</span>
                      </span>
                    )}
                  </div>

                  <h3 style={{ fontSize: 'clamp(1.3rem, 2.5vw, 1.65rem)', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.25rem' }}>
                    {opt.title}
                  </h3>
                  <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                    <strong>Active Formulation:</strong> {opt.active_ingredient_or_method}
                  </div>
                </div>

                {/* Suitability Score Callout */}
                <div style={{ textAlign: 'right' }}>
                  <span className="label-tracked" style={{ fontSize: '0.68rem', display: 'block', marginBottom: '0.15rem' }}>
                    SUITABILITY INDEX
                  </span>
                  <div
                    style={{
                      fontFamily: 'var(--font-display)',
                      fontSize: '2.5rem',
                      color: 'var(--color-forest)',
                      lineHeight: 1,
                    }}
                  >
                    {(opt.suitability_score * 100).toFixed(0)}%
                  </div>
                </div>
              </div>

              {/* Application, Dosage & Pre-Harvest Interval (PHI) Grid */}
              <div
                style={{
                  backgroundColor: 'rgba(254, 250, 224, 0.45)',
                  borderRadius: '1.25rem',
                  padding: '1.25rem 1.5rem',
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
                  gap: '1.25rem',
                  margin: '1.25rem 0',
                  border: '1px solid rgba(204, 213, 174, 0.45)',
                }}
              >
                <div>
                  <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.25rem', color: 'var(--color-forest)' }}>
                    Dosage & Spray Application
                  </div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-primary)', lineHeight: 1.5 }}>
                    {opt.dosage_and_application}
                  </div>
                </div>

                <div>
                  <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.25rem', color: 'var(--color-forest)' }}>
                    Timing & Weather Guidelines
                  </div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-primary)', lineHeight: 1.5 }}>
                    {opt.timing_guidelines}
                  </div>
                </div>

                <div>
                  <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.25rem', color: 'var(--color-forest)' }}>
                    Pre-Harvest Interval (PHI)
                  </div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-primary)', fontWeight: 700, lineHeight: 1.5 }}>
                    {opt.safety_interval_days === 0 ? '0 Days (Zero Residue / Biological)' : `${opt.safety_interval_days} Days Withholding`}
                  </div>
                </div>
              </div>

              {/* Evidence Citation & Marketplace Action */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '1rem',
                  borderTop: '1px solid rgba(163, 177, 138, 0.25)',
                  paddingTop: '1rem',
                }}
              >
                <div style={{ fontSize: '0.8rem', color: 'var(--color-moss)', display: 'flex', alignItems: 'center', gap: '0.4rem', fontStyle: 'italic' }}>
                  <FileText size={15} color="var(--color-forest)" />
                  <span>
                    <strong>Empirical Source:</strong> {opt.evidence?.citation || 'State Agriculture Advisory'} ({opt.evidence?.source_type})
                  </span>
                </div>

                <Button
                  variant="primary"
                  size="sm"
                  onClick={() => setActiveTab('marketplace')}
                >
                  <ShoppingBag size={15} />
                  <span>Find in Local Marketplace</span>
                  <ArrowRight size={14} />
                </Button>
              </div>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
};
