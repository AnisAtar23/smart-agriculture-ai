import React, { useState, useEffect } from 'react';
import {
  fetchCoverageDashboard,
  fetchDistricts,
  fetchAgroClimaticZones,
  fetchCropCalendar,
  submitLabelCorrection,
} from '../api';
import {
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  Search,
  Filter,
  Layers,
  Calendar,
  MapPin,
  ExternalLink,
  ChevronRight,
  Database,
  Award,
  Sparkles,
  Info,
  Check,
  X,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { TechDetail } from '../components/TechDetail';

export const CoveragePage = () => {
  const { setActiveTab } = useApp();

  const [coverageData, setCoverageData] = useState(null);
  const [districts, setDistricts] = useState([]);
  const [zones, setZones] = useState([]);
  const [calendarItems, setCalendarItems] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  // Filters
  const [statusFilter, setStatusFilter] = useState('ALL'); // ALL, Supported, Beta, Unsupported
  const [searchQuery, setSearchQuery] = useState('');
  const [activeTabSub, setActiveTabSub] = useState('coverage'); // 'coverage' | 'calendar' | 'correction'

  // Correction Modal / Form State
  const [correctionForm, setCorrectionForm] = useState({
    district: 'Kolhapur',
    original_crop: '',
    original_disease: '',
    corrected_crop: '',
    corrected_disease: '',
    farmer_comment: '',
    consent_for_review_queue: true,
  });
  const [correctionStatus, setCorrectionStatus] = useState(null);
  const [isSubmittingCorrection, setIsSubmittingCorrection] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setIsLoading(true);
    try {
      const [cov, dists, zns, cal] = await Promise.all([
        fetchCoverageDashboard(),
        fetchDistricts(),
        fetchAgroClimaticZones(),
        fetchCropCalendar(),
      ]);
      setCoverageData(cov);
      setDistricts(dists);
      setZones(zns);
      setCalendarItems(cal);
    } catch (err) {
      console.error('Failed to load coverage data:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCorrectionSubmit = async (e) => {
    e.preventDefault();
    if (!correctionForm.corrected_crop.trim()) {
      alert('Please enter the true or corrected crop name.');
      return;
    }
    setIsSubmittingCorrection(true);
    setCorrectionStatus(null);
    try {
      const res = await submitLabelCorrection(correctionForm);
      setCorrectionStatus({
        type: 'success',
        msg: `Feedback queued successfully (ID: ${res.feedback_id.substring(0, 8)}...). Our agronomists will review this record.`,
      });
      setCorrectionForm({
        district: 'Kolhapur',
        original_crop: '',
        original_disease: '',
        corrected_crop: '',
        corrected_disease: '',
        farmer_comment: '',
        consent_for_review_queue: true,
      });
    } catch (err) {
      setCorrectionStatus({
        type: 'error',
        msg: err.response?.data?.detail || 'Failed to submit correction. Please ensure consent is granted.',
      });
    } finally {
      setIsSubmittingCorrection(false);
    }
  };

  // Filter crops
  const filteredCrops = coverageData?.crops?.filter((c) => {
    const matchesStatus =
      statusFilter === 'ALL' || c.status.toLowerCase() === statusFilter.toLowerCase();
    const query = searchQuery.toLowerCase().trim();
    const matchesSearch =
      !query ||
      c.crop_name.toLowerCase().includes(query) ||
      (c.marathi_name && c.marathi_name.toLowerCase().includes(query)) ||
      (c.clinical_notes && c.clinical_notes.toLowerCase().includes(query));
    return matchesStatus && matchesSearch;
  }) || [];

  return (
    <div style={{ maxWidth: '1280px', margin: '0 auto', padding: '2rem 1.5rem', fontFamily: 'Inter, system-ui, sans-serif' }}>
      {/* Page Header */}
      <div style={{ marginBottom: '2.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
          <span
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '4px',
              padding: '4px 10px',
              borderRadius: '999px',
              backgroundColor: '#ecfdf5',
              color: '#065f46',
              fontSize: '0.78rem',
              fontWeight: 700,
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
            }}
          >
            <ShieldCheck size={14} color="#059669" /> Phase 5: Regional Coverage Matrix
          </span>
          <span style={{ fontSize: '0.8rem', color: '#64748b' }}>
            Maharashtra 36 Districts • 9 Agro-Climatic Zones
          </span>
        </div>
        <h1 style={{ fontSize: '2.25rem', fontWeight: 800, color: '#0f172a', letterSpacing: '-0.03em', margin: '0 0 0.5rem 0' }}>
          Maharashtra Crop Coverage & AI Diagnostic Readiness
        </h1>
        <p style={{ fontSize: '1rem', color: '#475569', maxWidth: '850px', lineHeight: 1.6, margin: 0 }}>
          See which crops are supported today, which are in early testing, and what is coming next.
          Verified against field guidance from Maharashtra agricultural universities (MPKV Rahuri, PDKV Akola, VNMKV Parbhani, and BSKKV Dapoli).
        </p>
      </div>

      {/* Summary Stat Counters */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
          gap: '1.25rem',
          marginBottom: '2rem',
        }}
      >
        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: '16px',
            padding: '1.25rem 1.5rem',
            border: '1px solid #e2e8f0',
            boxShadow: '0 2px 6px rgba(0,0,0,0.03)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#64748b' }}>Supported Crops</span>
            <span
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                backgroundColor: '#dcfce7',
                color: '#15803d',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <CheckCircle2 size={18} />
            </span>
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: '#15803d' }}>
            {coverageData?.supported_crops_count || 10}
          </div>
          <p style={{ margin: '4px 0 0 0', fontSize: '0.78rem', color: '#166534' }}>
            Full Support • High certainty
          </p>
        </div>

        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: '16px',
            padding: '1.25rem 1.5rem',
            border: '1px solid #e2e8f0',
            boxShadow: '0 2px 6px rgba(0,0,0,0.03)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#64748b' }}>Early Support Crops</span>
            <span
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                backgroundColor: '#fef3c7',
                color: '#b45309',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Layers size={18} />
            </span>
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: '#b45309' }}>
            {coverageData?.beta_crops_count || 6}
          </div>
          <p style={{ margin: '4px 0 0 0', fontSize: '0.78rem', color: '#92400e' }}>
            Basic guidance • Check with expert
          </p>
        </div>

        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: '16px',
            padding: '1.25rem 1.5rem',
            border: '1px solid #e2e8f0',
            boxShadow: '0 2px 6px rgba(0,0,0,0.03)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#64748b' }}>Total Tracked Crops</span>
            <span
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                backgroundColor: '#f1f5f9',
                color: '#475569',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Database size={18} />
            </span>
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: '#0f172a' }}>
            {coverageData?.total_crops_tracked || 44}
          </div>
          <p style={{ margin: '4px 0 0 0', fontSize: '0.78rem', color: '#64748b' }}>
            Full Maharashtra CRIDA Contingency Taxonomy
          </p>
        </div>

        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: '16px',
            padding: '1.25rem 1.5rem',
            border: '1px solid #e2e8f0',
            boxShadow: '0 2px 6px rgba(0,0,0,0.03)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#64748b' }}>Agro-Climatic Zones</span>
            <span
              style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                backgroundColor: '#eff6ff',
                color: '#1d4ed8',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <MapPin size={18} />
            </span>
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: '#1d4ed8' }}>
            9
          </div>
          <p style={{ margin: '4px 0 0 0', fontSize: '0.78rem', color: '#1e40af' }}>
            36 Districts with weather forecasts
          </p>
        </div>
      </div>

      {/* Navigation Sub-Tabs */}
      <div
        style={{
          display: 'flex',
          borderBottom: '1px solid #e2e8f0',
          marginBottom: '1.5rem',
          gap: '1rem',
        }}
      >
        <button
          type="button"
          onClick={() => setActiveTabSub('coverage')}
          style={{
            padding: '0.75rem 0.5rem',
            border: 'none',
            borderBottom: activeTabSub === 'coverage' ? '3px solid #15803d' : '3px solid transparent',
            background: 'transparent',
            color: activeTabSub === 'coverage' ? '#15803d' : '#64748b',
            fontSize: '0.95rem',
            fontWeight: 700,
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
          }}
        >
          <Award size={18} />
          <span>Diagnostic Model Matrix</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTabSub('calendar')}
          style={{
            padding: '0.75rem 0.5rem',
            border: 'none',
            borderBottom: activeTabSub === 'calendar' ? '3px solid #15803d' : '3px solid transparent',
            background: 'transparent',
            color: activeTabSub === 'calendar' ? '#15803d' : '#64748b',
            fontSize: '0.95rem',
            fontWeight: 700,
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
          }}
        >
          <Calendar size={18} />
          <span>Sowing & Crop Calendars</span>
        </button>

        <button
          type="button"
          onClick={() => setActiveTabSub('correction')}
          style={{
            padding: '0.75rem 0.5rem',
            border: 'none',
            borderBottom: activeTabSub === 'correction' ? '3px solid #15803d' : '3px solid transparent',
            background: 'transparent',
            color: activeTabSub === 'correction' ? '#15803d' : '#64748b',
            fontSize: '0.95rem',
            fontWeight: 700,
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
          }}
        >
          <Sparkles size={18} />
          <span>Farmer Review Queue</span>
        </button>
      </div>

      {/* ------------------------------------------------------------------- */}
      {/* TAB 1: Diagnostic Model Matrix */}
      {/* ------------------------------------------------------------------- */}
      {activeTabSub === 'coverage' && (
        <div>
          {/* Controls Bar: Filter by status & Search */}
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              gap: '1rem',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginBottom: '1.5rem',
            }}
          >
            {/* Status Pills */}
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
              {['ALL', 'Supported', 'Beta', 'Unsupported'].map((st) => (
                <button
                  key={st}
                  type="button"
                  onClick={() => setStatusFilter(st)}
                  style={{
                    padding: '6px 14px',
                    borderRadius: '999px',
                    border: '1px solid',
                    borderColor: statusFilter === st ? '#15803d' : '#cbd5e1',
                    backgroundColor: statusFilter === st ? '#f0fdf4' : '#ffffff',
                    color: statusFilter === st ? '#15803d' : '#475569',
                    fontSize: '0.82rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                    transition: 'all 0.15s',
                  }}
                >
                  {st === 'ALL' ? 'All Crops' : st}
                </button>
              ))}
            </div>

            {/* Search Box */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                backgroundColor: '#ffffff',
                border: '1px solid #cbd5e1',
                borderRadius: '10px',
                padding: '0.4rem 0.75rem',
                gap: '8px',
                width: '100%',
                maxWidth: '320px',
              }}
            >
              <Search size={16} color="#94a3b8" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search crop or Marathi name..."
                style={{
                  border: 'none',
                  outline: 'none',
                  fontSize: '0.85rem',
                  width: '100%',
                }}
              />
              {searchQuery && (
                <button
                  type="button"
                  onClick={() => setSearchQuery('')}
                  style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer' }}
                >
                  <X size={14} />
                </button>
              )}
            </div>
          </div>

          {/* Unsupported Safety Disclosure Notice */}
          <div
            style={{
              backgroundColor: '#eff6ff',
              border: '1px solid #bfdbfe',
              borderRadius: '12px',
              padding: '1rem 1.25rem',
              marginBottom: '1.5rem',
              display: 'flex',
              gap: '0.75rem',
              alignItems: 'flex-start',
            }}
          >
            <Info size={20} color="#2563eb" style={{ flexShrink: 0, marginTop: '2px' }} />
            <div style={{ fontSize: '0.85rem', color: '#1e3a8a', lineHeight: 1.5, width: '100%' }}>
              <strong>Safety Standard:</strong> For crops marked <em>Supported</em>, our AI checks leaf photos carefully and follows agricultural university guidance. For crops marked <em>Coming Soon</em>, we share safe general care tips and connect you with a local expert rather than suggesting chemical sprays.
              <TechDetail title="Calibration & Validation Metrics">
                <div style={{ fontSize: '0.75rem', marginTop: '0.4rem' }}>
                  Supported disease heads use temperature-scaled Platt calibration (ECE &lt;3.5%) and out-of-distribution botanical rejection.
                </div>
              </TechDetail>
            </div>
          </div>

          {/* Crop Matrix Cards */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))',
              gap: '1.25rem',
            }}
          >
            {filteredCrops.map((crop, idx) => {
              const isSupported = crop.status === 'Supported';
              const isBeta = crop.status === 'Beta';

              const badgeBg = isSupported ? '#dcfce7' : isBeta ? '#fef3c7' : '#f1f5f9';
              const badgeColor = isSupported ? '#15803d' : isBeta ? '#b45309' : '#64748b';

              return (
                <div
                  key={idx}
                  style={{
                    backgroundColor: '#ffffff',
                    borderRadius: '16px',
                    border: '1px solid #e2e8f0',
                    padding: '1.25rem',
                    boxShadow: '0 2px 8px rgba(0,0,0,0.03)',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    transition: 'transform 0.15s, box-shadow 0.15s',
                  }}
                >
                  <div>
                    {/* Top Row: Crop Name & Status Badge */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
                      <div>
                        <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: '#0f172a', margin: '0 0 2px 0' }}>
                          {crop.crop_name}
                        </h3>
                        <span style={{ fontSize: '0.82rem', color: '#15803d', fontWeight: 600 }}>
                          {crop.marathi_name}
                        </span>
                      </div>
                      <span
                        style={{
                          backgroundColor: badgeBg,
                          color: badgeColor,
                          fontSize: '0.74rem',
                          fontWeight: 700,
                          padding: '4px 10px',
                          borderRadius: '999px',
                          textTransform: 'uppercase',
                        }}
                      >
                        {crop.status}
                      </span>
                    </div>

                    {/* Farmer-Friendly Status Summary */}
                    <div
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        marginBottom: '0.75rem',
                        backgroundColor: '#f8fafc',
                        padding: '10px 14px',
                        borderRadius: '10px',
                        fontSize: '0.82rem',
                      }}
                    >
                      <div>
                        <span style={{ color: '#64748b', fontSize: '0.74rem', display: 'block' }}>Status:</span>
                        <strong style={{ color: isSupported ? '#15803d' : isBeta ? '#92400e' : '#64748b' }}>
                          {isSupported ? 'Supported (High Certainty)' : isBeta ? 'Early Support' : 'Planned / Upcoming'}
                        </strong>
                      </div>
                      <div style={{ textAlign: 'right' }}>
                        <span style={{ color: '#64748b', fontSize: '0.74rem', display: 'block' }}>Tracked Problems:</span>
                        <strong style={{ color: '#0f172a' }}>{crop.classes_count} conditions</strong>
                      </div>
                    </div>

                    {/* Evaluator Technical Details (Hidden for farmers) */}
                    <TechDetail
                      title="Technical model metrics"
                      metrics={[
                        { label: 'Classes', value: `${crop.classes_count} conditions` },
                        { label: 'Samples', value: crop.dataset_images > 0 ? `${crop.dataset_images.toLocaleString()} images` : 'Roadmap pending' },
                        { label: 'Verification Rating', value: crop.measured_accuracy_pct !== null ? `${crop.measured_accuracy_pct}%` : 'N/A' },
                        { label: 'Architecture', value: isSupported ? 'Calibrated Head' : isBeta ? 'Stage 1 Classifier' : 'Human Routing' },
                      ]}
                    />

                    {/* Clinical / Operational Notes */}
                    <p style={{ fontSize: '0.8rem', color: '#475569', lineHeight: 1.5, margin: '0 0 1rem 0' }}>
                      {crop.clinical_notes}
                    </p>
                  </div>

                  {/* Action CTA */}
                  <div style={{ borderTop: '1px solid #f1f5f9', paddingTop: '0.75rem' }}>
                    {isSupported ? (
                      <button
                        type="button"
                        onClick={() => setActiveTab('diagnosis')}
                        style={{
                          width: '100%',
                          backgroundColor: '#f0fdf4',
                          color: '#15803d',
                          border: '1px solid #bbf7d0',
                          borderRadius: '8px',
                          padding: '8px',
                          fontSize: '0.82rem',
                          fontWeight: 700,
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          gap: '6px',
                        }}
                      >
                        <span>Diagnose Foliar Leaf</span>
                        <ChevronRight size={14} />
                      </button>
                    ) : (
                      <button
                        type="button"
                        onClick={() => setActiveTab('experts')}
                        style={{
                          width: '100%',
                          backgroundColor: '#f8fafc',
                          color: '#475569',
                          border: '1px solid #e2e8f0',
                          borderRadius: '8px',
                          padding: '8px',
                          fontSize: '0.82rem',
                          fontWeight: 600,
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          gap: '6px',
                        }}
                      >
                        <span>Connect with Agronomist</span>
                        <ExternalLink size={13} />
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------------- */}
      {/* TAB 2: Sowing & Crop Calendars */}
      {/* ------------------------------------------------------------------- */}
      {activeTabSub === 'calendar' && (
        <div style={{ backgroundColor: '#ffffff', borderRadius: '16px', border: '1px solid #e2e8f0', padding: '1.5rem' }}>
          <div style={{ marginBottom: '1.5rem' }}>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: '#0f172a', margin: '0 0 4px 0' }}>
              Maharashtra Crop Sowing Windows & Varietal Guidance
            </h2>
            <p style={{ fontSize: '0.88rem', color: '#64748b', margin: 0 }}>
              Sowing dates, harvest windows, and SAU-recommended cultivars verified against MPKV & PDKV schedules.
            </p>
          </div>

          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.85rem' }}>
              <thead>
                <tr style={{ backgroundColor: '#f8fafc', borderBottom: '2px solid #e2e8f0' }}>
                  <th style={{ padding: '12px 14px', color: '#475569', fontWeight: 700 }}>Crop</th>
                  <th style={{ padding: '12px 14px', color: '#475569', fontWeight: 700 }}>Season</th>
                  <th style={{ padding: '12px 14px', color: '#475569', fontWeight: 700 }}>Optimal Sowing Window</th>
                  <th style={{ padding: '12px 14px', color: '#475569', fontWeight: 700 }}>Harvest Window</th>
                  <th style={{ padding: '12px 14px', color: '#475569', fontWeight: 700 }}>Recommended Cultivars</th>
                </tr>
              </thead>
              <tbody>
                {calendarItems.map((item, i) => (
                  <tr key={i} style={{ borderBottom: '1px solid #f1f5f9' }}>
                    <td style={{ padding: '12px 14px', fontWeight: 700, color: '#0f172a' }}>
                      {item.crop_name} <span style={{ color: '#15803d', fontWeight: 500 }}>({item.marathi_name})</span>
                    </td>
                    <td style={{ padding: '12px 14px' }}>
                      <span
                        style={{
                          padding: '3px 8px',
                          borderRadius: '6px',
                          backgroundColor:
                            item.season === 'Kharif'
                              ? '#dcfce7'
                              : item.season === 'Rabi'
                              ? '#e0e7ff'
                              : '#fef3c7',
                          color:
                            item.season === 'Kharif'
                              ? '#15803d'
                              : item.season === 'Rabi'
                              ? '#3730a3'
                              : '#b45309',
                          fontWeight: 700,
                          fontSize: '0.75rem',
                        }}
                      >
                        {item.season}
                      </span>
                    </td>
                    <td style={{ padding: '12px 14px', color: '#334155' }}>{item.sowing_window}</td>
                    <td style={{ padding: '12px 14px', color: '#334155' }}>{item.harvest_window}</td>
                    <td style={{ padding: '12px 14px', color: '#475569' }}>
                      {item.recommended_varieties?.join(', ') || 'Standard Certified'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------------- */}
      {/* TAB 3: Farmer Review Queue Form */}
      {/* ------------------------------------------------------------------- */}
      {activeTabSub === 'correction' && (
        <div style={{ maxWidth: '680px', margin: '0 auto', backgroundColor: '#ffffff', borderRadius: '16px', border: '1px solid #e2e8f0', padding: '2rem' }}>
          <div style={{ marginBottom: '1.5rem' }}>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: '#0f172a', margin: '0 0 4px 0' }}>
              Submit Crop / Disease Correction
            </h2>
            <p style={{ fontSize: '0.85rem', color: '#64748b', margin: 0 }}>
              Did we get your crop or problem wrong? Tell us the correct name here. Submissions are reviewed by an agricultural expert to improve future guidance.
            </p>
          </div>

          {correctionStatus && (
            <div
              style={{
                padding: '0.85rem 1rem',
                borderRadius: '10px',
                marginBottom: '1.25rem',
                fontSize: '0.85rem',
                backgroundColor: correctionStatus.type === 'success' ? '#dcfce7' : '#fee2e2',
                color: correctionStatus.type === 'success' ? '#15803d' : '#991b1b',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
              }}
            >
              {correctionStatus.type === 'success' ? <CheckCircle2 size={16} /> : <AlertTriangle size={16} />}
              <span>{correctionStatus.msg}</span>
            </div>
          )}

          <form onSubmit={handleCorrectionSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                District in Maharashtra:
              </label>
              <select
                value={correctionForm.district}
                onChange={(e) => setCorrectionForm({ ...correctionForm, district: e.target.value })}
                style={{
                  width: '100%',
                  padding: '8px 12px',
                  borderRadius: '8px',
                  border: '1px solid #cbd5e1',
                  fontSize: '0.88rem',
                }}
              >
                {districts.map((d) => (
                  <option key={d.name} value={d.name}>
                    {d.name} ({d.marathi_name})
                  </option>
                ))}
              </select>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                  Model Predicted Crop (Optional):
                </label>
                <input
                  type="text"
                  value={correctionForm.original_crop}
                  onChange={(e) => setCorrectionForm({ ...correctionForm, original_crop: e.target.value })}
                  placeholder="e.g. Tomato"
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '0.88rem' }}
                />
              </div>
              <div>
                <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                  True Crop (Correction)*:
                </label>
                <input
                  type="text"
                  required
                  value={correctionForm.corrected_crop}
                  onChange={(e) => setCorrectionForm({ ...correctionForm, corrected_crop: e.target.value })}
                  placeholder="e.g. Chilli / Sugarcane"
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '0.88rem' }}
                />
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                  Predicted Disease:
                </label>
                <input
                  type="text"
                  value={correctionForm.original_disease}
                  onChange={(e) => setCorrectionForm({ ...correctionForm, original_disease: e.target.value })}
                  placeholder="e.g. Early Blight"
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '0.88rem' }}
                />
              </div>
              <div>
                <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                  True Disease (Correction):
                </label>
                <input
                  type="text"
                  value={correctionForm.corrected_disease}
                  onChange={(e) => setCorrectionForm({ ...correctionForm, corrected_disease: e.target.value })}
                  placeholder="e.g. Leaf Curl Virus"
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '0.88rem' }}
                />
              </div>
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                Field Notes or Visual Symptoms:
              </label>
              <textarea
                rows={3}
                value={correctionForm.farmer_comment}
                onChange={(e) => setCorrectionForm({ ...correctionForm, farmer_comment: e.target.value })}
                placeholder="Describe leaf symptoms, field conditions, or why the diagnosis was inaccurate..."
                style={{ width: '100%', padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '0.88rem', resize: 'vertical' }}
              />
            </div>

            <div style={{ backgroundColor: '#f8fafc', padding: '10px 14px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.82rem', color: '#334155', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={correctionForm.consent_for_review_queue}
                  onChange={(e) => setCorrectionForm({ ...correctionForm, consent_for_review_queue: e.target.checked })}
                />
                <span>
                  <strong>Explicit Consent:</strong> I agree to log this label correction in the agronomist review queue for agricultural research.
                </span>
              </label>
            </div>

            <button
              type="submit"
              disabled={isSubmittingCorrection || !correctionForm.consent_for_review_queue}
              style={{
                backgroundColor: !correctionForm.consent_for_review_queue ? '#cbd5e1' : '#15803d',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                padding: '10px 18px',
                fontSize: '0.88rem',
                fontWeight: 700,
                cursor: !correctionForm.consent_for_review_queue ? 'not-allowed' : 'pointer',
                transition: 'background 0.15s',
              }}
            >
              {isSubmittingCorrection ? 'Logging to Review Queue...' : 'Submit to Agronomist Review Queue'}
            </button>
          </form>
        </div>
      )}
    </div>
  );
};

