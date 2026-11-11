import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge, SimulatedBadge } from '../components/Badge';
import { Reveal } from '../components/Reveal';
import { Input } from '../components/Input';
import { TechDetail } from '../components/TechDetail';
import {
  BarChart3,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  MapPin,
  Calendar,
  Layers,
  Thermometer,
  Droplets,
  Activity,
  ArrowUpRight,
  Download,
  Filter,
  RefreshCw,
  Search,
  ExternalLink,
  ShieldAlert,
  Info,
  Clock,
  ChevronRight,
  Database,
  SlidersHorizontal,
  CloudRain
} from 'lucide-react';

/**
 * InsightsPage (/insights)
 * Comprehensive Regional Agro-Pathology & Microclimate Surveillance Dashboard:
 * - 15vw Anton display header
 * - District & Crop filter controls
 * - Key telemetry KPIs
 * - Regional crop pathology distribution (interactive SVG bar & donut)
 * - Seasonal microclimate outbreak risk heatmap (district vs period)
 * - Embedded analytics dashboard container (Metabase / Tableau style with SQL query viewer)
 * - Live clinical pathology surveillance log
 * - Extension agronomist advisory directives
 */
export const InsightsPage = () => {
  const { setActiveTab, showTechnicalDetails } = useApp();

  // Filter States
  const [selectedDistrict, setSelectedDistrict] = useState('All');
  const [selectedCrop, setSelectedCrop] = useState('All');
  const [selectedSeason, setSelectedSeason] = useState('Kharif 2026');
  const [searchLog, setSearchLog] = useState('');
  const [selectedPathogen, setSelectedPathogen] = useState(null);
  const [showSqlModal, setShowSqlModal] = useState(false);
  const [distributionView, setDistributionView] = useState('species'); // 'species' | 'severity'

  // Districts
  const districts = [
    { id: 'All', name: 'All Maharashtra Zones', code: 'MH-ALL', activeRisk: 'Moderate' },
    { id: 'Pune', name: 'Pune Agro Cluster', code: 'MH-PUN', activeRisk: 'High' },
    { id: 'Nashik', name: 'Nashik Horticulture Zone', code: 'MH-NSK', activeRisk: 'High' },
    { id: 'Kolhapur', name: 'Kolhapur Solanaceous Basin', code: 'MH-KOP', activeRisk: 'High' },
    { id: 'Sangli', name: 'Sangli Flora Zone', code: 'MH-SGL', activeRisk: 'Moderate' },
    { id: 'Solapur', name: 'Solapur Semi-Arid Belt', code: 'MH-SLP', activeRisk: 'Low' },
  ];

  const crops = ['All', 'Tomato', 'Potato', 'Pepper'];

  // Pathology Distribution Data (Mapped to the 15 ResNet50 classes + solanaceous diseases)
  const pathologyData = [
    {
      id: 'tomato-late-blight',
      crop: 'Tomato',
      name: 'Tomato Late Blight',
      pathogen: 'Phytophthora infestans',
      share: 34.2,
      samples: 5068,
      severity: 'Severe',
      avgConfidence: 96.8,
      color: 'var(--color-clay)',
      riskLevel: 'Critical',
      action: 'Apply Mancozeb + Metalaxyl or Trichoderma preventative shield before continuous rains.'
    },
    {
      id: 'tomato-early-blight',
      crop: 'Tomato',
      name: 'Tomato Early Blight',
      pathogen: 'Alternaria solani',
      share: 22.8,
      samples: 3378,
      severity: 'Moderate',
      avgConfidence: 94.2,
      color: 'var(--color-amber)',
      riskLevel: 'Moderate',
      action: 'Prune lower senescing foliar tiers; spray 5% NSKE Neem extract or Azoxystrobin.'
    },
    {
      id: 'tomato-yellow-curl',
      crop: 'Tomato',
      name: 'Tomato Yellow Leaf Curl',
      pathogen: 'TYLCV Begomovirus (Whitefly vector)',
      share: 14.1,
      samples: 2089,
      severity: 'Severe',
      avgConfidence: 93.5,
      color: '#8b4513',
      riskLevel: 'High',
      action: 'Erect yellow sticky cards at 1 per 100 sqm; spray Verticillium lecanii for vector containment.'
    },
    {
      id: 'tomato-bacterial-spot',
      crop: 'Tomato',
      name: 'Tomato Bacterial Spot',
      pathogen: 'Xanthomonas campestris',
      share: 11.5,
      samples: 1704,
      severity: 'Moderate',
      avgConfidence: 92.1,
      color: 'var(--color-moss)',
      riskLevel: 'Moderate',
      action: 'Bactericide dip with Streptocycline 100ppm and Copper Hydroxide preventive foliar wash.'
    },
    {
      id: 'tomato-leaf-mold',
      crop: 'Tomato',
      name: 'Tomato Leaf Mold',
      pathogen: 'Passalora fulva',
      share: 6.7,
      samples: 993,
      severity: 'Low',
      avgConfidence: 91.8,
      color: 'var(--color-sage)',
      riskLevel: 'Low',
      action: 'Improve protected polyhouse ventilation; reduce nighttime relative humidity below 80%.'
    },
    {
      id: 'potato-late-blight',
      crop: 'Potato',
      name: 'Potato Late Blight',
      pathogen: 'Phytophthora infestans',
      share: 5.4,
      samples: 800,
      severity: 'Severe',
      avgConfidence: 95.3,
      color: '#a0522d',
      riskLevel: 'Critical',
      action: 'Mandatory tuber inspection; spray Cymoxanil + Mancozeb within 24h of cool drizzle.'
    },
    {
      id: 'pepper-bacterial-spot',
      crop: 'Pepper',
      name: 'Bell Pepper Bacterial Spot',
      pathogen: 'Xanthomonas vesicatoria',
      share: 3.2,
      samples: 474,
      severity: 'Moderate',
      avgConfidence: 90.7,
      color: '#556b2f',
      riskLevel: 'Moderate',
      action: 'Copper Oxychloride 50% WP spray (2.5g/L) during morning hours; avoid overhead irrigation.'
    },
    {
      id: 'healthy-crops',
      crop: 'All',
      name: 'Healthy Asymptomatic Foliage',
      pathogen: 'Non-pathological tissue',
      share: 2.1,
      samples: 314,
      severity: 'Healthy',
      avgConfidence: 98.4,
      color: 'var(--color-forest)',
      riskLevel: 'Safe',
      action: 'Maintain prophylactic Trichoderma harzianum soil inoculation and balanced NPK nutrition.'
    }
  ];

  // Filtered Pathology Data
  const filteredPathology = pathologyData.filter((item) => {
    const matchesCrop = selectedCrop === 'All' || item.crop === selectedCrop || item.crop === 'All';
    return matchesCrop;
  });

  // Calculate total share percentage for filtered data
  const totalFilteredSamples = filteredPathology.reduce((sum, item) => sum + item.samples, 0);

  // Microclimate Outbreak Risk Matrix (5 Districts x 6 Weekly Intervals)
  const heatmapData = [
    {
      district: 'Pune Agro Cluster',
      code: 'MH-PUN',
      avgTemp: '24.2°C',
      avgHumidity: '86%',
      riskScores: [
        { week: 'W1', score: 42, label: 'Moderate', temp: '25.1°C', rh: '81%', wetness: '4.2h' },
        { week: 'W2', score: 68, label: 'High', temp: '24.0°C', rh: '88%', wetness: '6.5h' },
        { week: 'W3', score: 85, label: 'Critical', temp: '23.4°C', rh: '92%', wetness: '9.1h' },
        { week: 'W4', score: 76, label: 'High', temp: '23.8°C', rh: '89%', wetness: '7.8h' },
        { week: 'W5', score: 54, label: 'Moderate', temp: '25.6°C', rh: '82%', wetness: '5.0h' },
        { week: 'W6', score: 38, label: 'Low', temp: '26.8°C', rh: '76%', wetness: '3.1h' },
      ],
    },
    {
      district: 'Nashik Horticulture Zone',
      code: 'MH-NSK',
      avgTemp: '22.8°C',
      avgHumidity: '89%',
      riskScores: [
        { week: 'W1', score: 55, label: 'Moderate', temp: '23.5°C', rh: '84%', wetness: '5.6h' },
        { week: 'W2', score: 79, label: 'High', temp: '22.6°C', rh: '90%', wetness: '8.2h' },
        { week: 'W3', score: 92, label: 'Critical', temp: '21.9°C', rh: '94%', wetness: '11.0h' },
        { week: 'W4', score: 88, label: 'Critical', temp: '22.1°C', rh: '93%', wetness: '10.2h' },
        { week: 'W5', score: 71, label: 'High', temp: '23.2°C', rh: '87%', wetness: '7.1h' },
        { week: 'W6', score: 49, label: 'Moderate', temp: '24.8°C', rh: '80%', wetness: '4.5h' },
      ],
    },
    {
      district: 'Kolhapur Solanaceous Basin',
      code: 'MH-KOP',
      avgTemp: '25.0°C',
      avgHumidity: '91%',
      riskScores: [
        { week: 'W1', score: 62, label: 'High', temp: '25.8°C', rh: '88%', wetness: '6.8h' },
        { week: 'W2', score: 84, label: 'Critical', temp: '24.7°C', rh: '93%', wetness: '9.5h' },
        { week: 'W3', score: 89, label: 'Critical', temp: '24.2°C', rh: '95%', wetness: '10.4h' },
        { week: 'W4', score: 81, label: 'Critical', temp: '24.5°C', rh: '92%', wetness: '8.9h' },
        { week: 'W5', score: 63, label: 'High', temp: '25.2°C', rh: '86%', wetness: '6.2h' },
        { week: 'W6', score: 44, label: 'Moderate', temp: '26.4°C', rh: '79%', wetness: '3.9h' },
      ],
    },
    {
      district: 'Sangli Protected Flora Zone',
      code: 'MH-SGL',
      avgTemp: '26.5°C',
      avgHumidity: '79%',
      riskScores: [
        { week: 'W1', score: 28, label: 'Low', temp: '27.4°C', rh: '75%', wetness: '2.5h' },
        { week: 'W2', score: 45, label: 'Moderate', temp: '26.8°C', rh: '80%', wetness: '4.8h' },
        { week: 'W3', score: 64, label: 'High', temp: '25.9°C', rh: '84%', wetness: '6.6h' },
        { week: 'W4', score: 58, label: 'Moderate', temp: '26.2°C', rh: '82%', wetness: '5.9h' },
        { week: 'W5', score: 39, label: 'Low', temp: '27.1°C', rh: '77%', wetness: '3.4h' },
        { week: 'W6', score: 26, label: 'Low', temp: '28.2°C', rh: '71%', wetness: '2.0h' },
      ],
    },
    {
      district: 'Solapur Semi-Arid Belt',
      code: 'MH-SLP',
      avgTemp: '29.1°C',
      avgHumidity: '68%',
      riskScores: [
        { week: 'W1', score: 18, label: 'Low', temp: '30.2°C', rh: '64%', wetness: '1.2h' },
        { week: 'W2', score: 24, label: 'Low', temp: '29.5°C', rh: '69%', wetness: '2.0h' },
        { week: 'W3', score: 37, label: 'Low', temp: '28.6°C', rh: '72%', wetness: '3.4h' },
        { week: 'W4', score: 31, label: 'Low', temp: '29.0°C', rh: '70%', wetness: '2.8h' },
        { week: 'W5', score: 22, label: 'Low', temp: '29.8°C', rh: '66%', wetness: '1.8h' },
        { week: 'W6', score: 15, label: 'Low', temp: '31.0°C', rh: '60%', wetness: '0.9h' },
      ],
    },
  ];

  // Clinical Pathology Surveillance Field Records
  const surveillanceLogs = [
    {
      id: 'LOG-8841',
      date: '2026-10-14 09:42',
      district: 'Nashik (Niphad Taluka)',
      crop: 'Tomato',
      diagnosis: 'Tomato Late Blight',
      confidence: '97.8%',
      riskScore: '89%',
      status: 'Advisory Dispatched',
      badgeClass: 'badge-clay',
      action: 'Foliar Cymoxanil + Mancozeb prescribed; KVK officer alerted.'
    },
    {
      id: 'LOG-8840',
      date: '2026-10-14 08:15',
      district: 'Pune (Haveli Taluka)',
      crop: 'Tomato',
      diagnosis: 'Tomato Early Blight',
      confidence: '95.4%',
      riskScore: '74%',
      status: 'Bio-Shield Active',
      badgeClass: 'badge-amber',
      action: 'Biological Trichoderma viride applied; leaf wetness monitoring.'
    },
    {
      id: 'LOG-8839',
      date: '2026-10-13 16:30',
      district: 'Kolhapur (Shirol Taluka)',
      crop: 'Potato',
      diagnosis: 'Potato Late Blight',
      confidence: '98.2%',
      riskScore: '92%',
      status: 'Quarantine Advisory',
      badgeClass: 'badge-clay',
      action: 'Emergency tuber isolation; foliar copper spray initiated.'
    },
    {
      id: 'LOG-8838',
      date: '2026-10-13 14:02',
      district: 'Sangli (Miraj Taluka)',
      crop: 'Pepper',
      diagnosis: 'Bell Pepper Bacterial Spot',
      confidence: '91.6%',
      riskScore: '58%',
      status: 'Under Field Review',
      badgeClass: 'badge-olive',
      action: 'Streptocycline bactericide dip scheduled for nursery seedlings.'
    },
    {
      id: 'LOG-8837',
      date: '2026-10-13 11:24',
      district: 'Pune (Baramati Taluka)',
      crop: 'Tomato',
      diagnosis: 'Tomato Yellow Leaf Curl',
      confidence: '93.7%',
      riskScore: '65%',
      status: 'Vector Suppression',
      badgeClass: 'badge-amber',
      action: 'Sticky trap installation verified; entomology advisory dispatched.'
    },
    {
      id: 'LOG-8836',
      date: '2026-10-12 17:50',
      district: 'Solapur (Barshi Taluka)',
      crop: 'Tomato',
      diagnosis: 'Healthy Asymptomatic',
      confidence: '99.1%',
      riskScore: '22%',
      status: 'Clean Record',
      badgeClass: 'badge-forest',
      action: 'Baseline health confirmed; scheduled next routine foliar check.'
    },
  ];

  const filteredLogs = surveillanceLogs.filter((log) => {
    const matchesDistrict = selectedDistrict === 'All' || log.district.toLowerCase().includes(selectedDistrict.toLowerCase());
    const matchesCrop = selectedCrop === 'All' || log.crop.toLowerCase() === selectedCrop.toLowerCase();
    const matchesSearch =
      log.diagnosis.toLowerCase().includes(searchLog.toLowerCase()) ||
      log.district.toLowerCase().includes(searchLog.toLowerCase()) ||
      log.id.toLowerCase().includes(searchLog.toLowerCase());
    return matchesDistrict && matchesCrop && matchesSearch;
  });

  const getHeatmapColor = (score) => {
    if (score >= 75) return 'var(--color-clay)';
    if (score >= 50) return 'var(--color-amber)';
    return 'var(--color-forest)';
  };

  const getHeatmapBg = (score) => {
    if (score >= 75) return 'rgba(181, 83, 47, 0.22)';
    if (score >= 50) return 'rgba(201, 138, 27, 0.18)';
    return 'rgba(1, 71, 46, 0.12)';
  };

  return (
    <div className="page-container" style={{ paddingBottom: '6rem' }}>
      {/* 1. Header with Breadcrumb & Simulated Badge */}
      <Reveal>
        <div style={{ marginBottom: '3.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem', marginBottom: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
              <span className="badge-fs badge-forest">Regional Crop Health</span>
              <span className="label-tracked">CROP & WEATHER ALERTS</span>
            </div>
            <SimulatedBadge label="Estimated (Demo Data)" />
          </div>

          <h1 className="text-page-title" style={{ marginBottom: '1.25rem' }}>
            Regional Insights
          </h1>

          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '860px', lineHeight: 1.6 }}>
            Tracking common crop problems and local weather across Maharashtra districts to warn farmers early before outbreaks spread.
          </p>
        </div>
      </Reveal>

      {/* 2. Filter & Zone Selection Ribbon */}
      <Reveal delay={0.05}>
        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: '2rem',
            padding: '1.5rem 2rem',
            marginBottom: '3rem',
            border: 'var(--border-moss)',
            boxShadow: 'var(--shadow-sm)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '1.5rem',
          }}
        >
          {/* District Selector */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
            <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
              Region:
            </span>
            <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
              {districts.map((d) => {
                const isSelected = selectedDistrict === d.id;
                return (
                  <button
                    key={d.id}
                    type="button"
                    onClick={() => setSelectedDistrict(d.id)}
                    style={{
                      backgroundColor: isSelected ? 'var(--color-forest)' : 'rgba(233, 237, 201, 0.45)',
                      color: isSelected ? 'var(--color-cream)' : 'var(--color-forest)',
                      border: isSelected ? '1px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.35)',
                      borderRadius: 'var(--radius-pill)',
                      padding: '0.45rem 1rem',
                      fontSize: '0.825rem',
                      fontWeight: 700,
                      cursor: 'pointer',
                      transition: 'all var(--transition-fast)',
                    }}
                  >
                    {d.name}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Crop & Season Dropdowns */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                Crop:
              </span>
              <select
                value={selectedCrop}
                onChange={(e) => setSelectedCrop(e.target.value)}
                style={{
                  padding: '0.45rem 1rem',
                  borderRadius: 'var(--radius-pill)',
                  border: '1px solid var(--color-moss)',
                  backgroundColor: 'var(--surface-cream)',
                  color: 'var(--color-forest)',
                  fontWeight: 600,
                  fontSize: '0.85rem',
                  cursor: 'pointer',
                  outline: 'none',
                }}
              >
                {crops.map((c) => (
                  <option key={c} value={c}>
                    {c === 'All' ? 'All Solanaceous' : c}
                  </option>
                ))}
              </select>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                Horizon:
              </span>
              <select
                value={selectedSeason}
                onChange={(e) => setSelectedSeason(e.target.value)}
                style={{
                  padding: '0.45rem 1rem',
                  borderRadius: 'var(--radius-pill)',
                  border: '1px solid var(--color-moss)',
                  backgroundColor: 'var(--surface-cream)',
                  color: 'var(--color-forest)',
                  fontWeight: 600,
                  fontSize: '0.85rem',
                  cursor: 'pointer',
                  outline: 'none',
                }}
              >
                <option value="Kharif 2026">Kharif 2026 (Live)</option>
                <option value="Rabi 2025-26">Rabi 2025-26 (Archive)</option>
                <option value="Summer 2026">Summer 2026 (Forecast)</option>
              </select>
            </div>
          </div>
        </div>
      </Reveal>

      {/* 3. Executive KPI Metric Tiles */}
      <Reveal delay={0.1}>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
            gap: '1.5rem',
            marginBottom: '3.5rem',
          }}
        >
          {/* KPI 1 */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: 'var(--radius-card)',
              padding: '1.75rem',
              border: 'var(--border-moss)',
              boxShadow: 'var(--shadow-sm)',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
              <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                Total Verified Scans
              </span>
              <Activity size={18} color="var(--color-forest)" />
            </div>
            <div style={{ fontFamily: 'var(--font-display)', fontSize: '2.75rem', color: 'var(--color-forest)', lineHeight: 1 }}>
              14,820
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', marginTop: '0.75rem', fontSize: '0.85rem', color: 'var(--color-forest)', fontWeight: 600 }}>
              <TrendingUp size={15} />
              <span>+18.4% from last month</span>
            </div>
          </div>

          {/* KPI 2 */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: 'var(--radius-card)',
              padding: '1.75rem',
              border: '1px solid rgba(181, 83, 47, 0.4)',
              boxShadow: 'var(--shadow-sm)',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
              <span className="label-tracked" style={{ fontSize: '0.72rem', color: 'var(--color-clay)' }}>
                Dominant Pathogen
              </span>
              <AlertTriangle size={18} color="var(--color-clay)" />
            </div>
            <div style={{ fontFamily: 'var(--font-display)', fontSize: '2.5rem', color: 'var(--color-clay)', lineHeight: 1 }}>
              Late Blight
            </div>
            <div style={{ marginTop: '0.75rem', fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              34.2% of symptomatic samples (P. infestans)
            </div>
          </div>

          {/* KPI 3 */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: 'var(--radius-card)',
              padding: '1.75rem',
              border: 'var(--border-moss)',
              boxShadow: 'var(--shadow-sm)',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
              <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                Critical Outbreak Zones
              </span>
              <ShieldAlert size={18} color="var(--color-amber)" />
            </div>
            <div style={{ fontFamily: 'var(--font-display)', fontSize: '2.75rem', color: 'var(--color-amber)', lineHeight: 1 }}>
              3 Zones
            </div>
            <div style={{ marginTop: '0.75rem', fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              Nashik-Niphad, Pune-Haveli, Kolhapur
            </div>
          </div>

          {/* KPI 4 */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: 'var(--radius-card)',
              padding: '1.75rem',
              border: 'var(--border-moss)',
              boxShadow: 'var(--shadow-sm)',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
              <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                Triage Resolution
              </span>
              <CheckCircle2 size={18} color="var(--color-forest)" />
            </div>
            <div style={{ fontFamily: 'var(--font-display)', fontSize: '2.75rem', color: 'var(--color-forest)', lineHeight: 1 }}>
              94.6%
            </div>
            <div style={{ marginTop: '0.75rem', fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              Resolved via Agronomist & ICAR protocols
            </div>
          </div>
        </div>
      </Reveal>

      {/* 4. Regional Crop Pathology Distribution Section */}
      <Reveal delay={0.15}>
        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: 'var(--radius-card)',
            padding: 'clamp(2rem, 4vw, 3rem)',
            border: 'var(--border-moss)',
            boxShadow: 'var(--shadow-card)',
            marginBottom: '3.5rem',
          }}
        >
          {/* Section Header with Toggle */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '2.5rem' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                <span className="badge-fs badge-olive">Incidence Breakdown</span>
                <span className="label-tracked">VISION MODEL DIAGNOSTIC FREQUENCY</span>
              </div>
              <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 'clamp(1.75rem, 3vw, 2.5rem)', color: 'var(--color-forest)', textTransform: 'uppercase' }}>
                Crop Pathology Distribution
              </h2>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem', backgroundColor: 'var(--surface-cream)', padding: '0.35rem', borderRadius: 'var(--radius-pill)', border: 'var(--border-moss)' }}>
              <button
                type="button"
                onClick={() => setDistributionView('species')}
                style={{
                  backgroundColor: distributionView === 'species' ? 'var(--color-forest)' : 'transparent',
                  color: distributionView === 'species' ? 'var(--color-cream)' : 'var(--color-forest)',
                  border: 'none',
                  borderRadius: 'var(--radius-pill)',
                  padding: '0.45rem 1rem',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                }}
              >
                By Pathogen Species
              </button>
              <button
                type="button"
                onClick={() => setDistributionView('severity')}
                style={{
                  backgroundColor: distributionView === 'severity' ? 'var(--color-forest)' : 'transparent',
                  color: distributionView === 'severity' ? 'var(--color-cream)' : 'var(--color-forest)',
                  border: 'none',
                  borderRadius: 'var(--radius-pill)',
                  padding: '0.45rem 1rem',
                  fontSize: '0.8rem',
                  fontWeight: 700,
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                }}
              >
                By Risk Severity
              </button>
            </div>
          </div>

          {/* Interactive Visual Distribution Grid */}
          <div style={{ display: 'grid', gridTemplateColumns: 'minmax(320px, 1.4fr) minmax(280px, 1fr)', gap: '3rem', alignItems: 'start' }}>
            {/* Left: Interactive Progress Bars */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {filteredPathology.map((item) => {
                const isSelected = selectedPathogen?.id === item.id;
                const percentage = totalFilteredSamples > 0 ? ((item.samples / totalFilteredSamples) * 100).toFixed(1) : item.share;

                return (
                  <div
                    key={item.id}
                    onClick={() => setSelectedPathogen(item)}
                    style={{
                      padding: '1rem 1.25rem',
                      borderRadius: '1.25rem',
                      backgroundColor: isSelected ? 'rgba(233, 237, 201, 0.45)' : 'rgba(254, 250, 224, 0.25)',
                      border: isSelected ? '2px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.25)',
                      cursor: 'pointer',
                      transition: 'all 0.2s ease',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                        <span
                          style={{
                            width: '10px',
                            height: '10px',
                            borderRadius: '50%',
                            backgroundColor: item.color,
                            display: 'inline-block',
                          }}
                        />
                        <span style={{ fontWeight: 700, fontSize: '0.95rem', color: 'var(--color-forest)' }}>
                          {item.name}
                        </span>
                        <span style={{ fontSize: '0.75rem', fontStyle: 'italic', color: 'var(--text-muted)' }}>
                          ({item.pathogen})
                        </span>
                      </div>

                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                        <span style={{ fontWeight: 800, fontSize: '1rem', color: 'var(--color-forest)' }}>
                          {percentage}%
                        </span>
                        <span
                          className={`badge-fs ${
                            item.severity === 'Severe'
                              ? 'badge-clay'
                              : item.severity === 'Moderate'
                              ? 'badge-amber'
                              : item.severity === 'Healthy'
                              ? 'badge-forest'
                              : 'badge-olive'
                          }`}
                          style={{ fontSize: '0.68rem', padding: '0.2rem 0.55rem' }}
                        >
                          {item.severity}
                        </span>
                      </div>
                    </div>

                    {/* Progress Track */}
                    <div
                      style={{
                        height: '8px',
                        backgroundColor: 'rgba(163, 177, 138, 0.2)',
                        borderRadius: 'var(--radius-pill)',
                        overflow: 'hidden',
                        position: 'relative',
                      }}
                    >
                      <div
                        style={{
                          height: '100%',
                          width: `${percentage}%`,
                          backgroundColor: item.color,
                          borderRadius: 'var(--radius-pill)',
                          transition: 'width 0.8s cubic-bezier(0.16, 1, 0.3, 1)',
                        }}
                      />
                    </div>

                    <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '0.45rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      <span>{item.samples.toLocaleString()} farmer photos</span>
                      <span>Certainty: {item.avgConfidence >= 85 ? 'High' : 'Medium'}</span>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Right: Pathogen Detail / Proportional Donut View */}
            <div
              style={{
                backgroundColor: 'var(--surface-cream)',
                borderRadius: '1.75rem',
                padding: '2rem',
                border: 'var(--border-moss)',
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
              }}
            >
              {selectedPathogen ? (
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.65rem' }}>
                    <span className="badge-fs badge-forest">Clinical Focus</span>
                    <span className="label-tracked">{selectedPathogen.riskLevel} RISK ADVISORY</span>
                  </div>

                  <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.75rem', color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                    {selectedPathogen.name}
                  </h3>
                  <div style={{ fontSize: '0.85rem', fontStyle: 'italic', color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
                    Pathogen agent: {selectedPathogen.pathogen}
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
                    <div style={{ backgroundColor: '#ffffff', padding: '1rem', borderRadius: '1rem', border: '1px solid rgba(163, 177, 138, 0.3)' }}>
                      <span className="label-tracked" style={{ fontSize: '0.65rem' }}>
                        Field Prevalance
                      </span>
                      <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', color: 'var(--color-forest)' }}>
                        {selectedPathogen.share}%
                      </div>
                      <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                        {selectedPathogen.samples.toLocaleString()} total scans
                      </span>
                    </div>

                    <div style={{ backgroundColor: '#ffffff', padding: '1rem', borderRadius: '1rem', border: '1px solid rgba(163, 177, 138, 0.3)' }}>
                      <span className="label-tracked" style={{ fontSize: '0.65rem' }}>
                        How Sure We Are
                      </span>
                      <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', color: 'var(--color-forest)' }}>
                        {selectedPathogen.avgConfidence >= 85 ? 'High' : 'Medium'}
                      </div>
                      <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                        Field verified checks
                      </span>
                    </div>
                  </div>

                  <TechDetail
                    title="Model Precision Metrics"
                    metrics={[
                      { label: 'Average Confidence', value: `${selectedPathogen.avgConfidence}%` },
                      { label: 'Evaluation Metric', value: 'ResNet-50 test macro-F1' },
                    ]}
                  />

                  <div style={{ marginBottom: '1.5rem' }}>
                    <span className="label-tracked" style={{ fontSize: '0.7rem', display: 'block', marginBottom: '0.35rem' }}>
                      Immediate Care Steps:
                    </span>
                    <p style={{ fontSize: '0.875rem', color: 'var(--color-forest)', lineHeight: 1.5, backgroundColor: '#ffffff', padding: '1rem', borderRadius: '1rem', border: '1px solid rgba(163, 177, 138, 0.3)' }}>
                      {selectedPathogen.action}
                    </p>
                  </div>

                  <div style={{ display: 'flex', gap: '0.75rem', marginTop: 'auto' }}>
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={() => setActiveTab('knowledge')}
                      style={{ flex: 1 }}
                    >
                      View in Guide
                    </Button>
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => setSelectedPathogen(null)}
                    >
                      Clear
                    </Button>
                  </div>
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', textAlign: 'center', padding: '1rem 0' }}>
                  {/* SVG Proportional Donut Graphic */}
                  <div style={{ position: 'relative', width: '180px', height: '180px', marginBottom: '1.5rem' }}>
                    <svg width="180" height="180" viewBox="0 0 180 180">
                      <circle cx="90" cy="90" r="70" fill="none" stroke="rgba(163, 177, 138, 0.2)" strokeWidth="22" />
                      {/* Late blight segment: 34.2% -> 150.4 arc */}
                      <circle
                        cx="90"
                        cy="90"
                        r="70"
                        fill="none"
                        stroke="var(--color-clay)"
                        strokeWidth="22"
                        strokeDasharray="439.8"
                        strokeDashoffset="289.4"
                        transform="rotate(-90 90 90)"
                      />
                      {/* Early blight: 22.8% -> 100.2 arc */}
                      <circle
                        cx="90"
                        cy="90"
                        r="70"
                        fill="none"
                        stroke="var(--color-amber)"
                        strokeWidth="22"
                        strokeDasharray="439.8"
                        strokeDashoffset="339.6"
                        transform="rotate(33 90 90)"
                      />
                      {/* TYLCV: 14.1% -> 62.0 arc */}
                      <circle
                        cx="90"
                        cy="90"
                        r="70"
                        fill="none"
                        stroke="#8b4513"
                        strokeWidth="22"
                        strokeDasharray="439.8"
                        strokeDashoffset="377.8"
                        transform="rotate(115 90 90)"
                      />
                      {/* Bacterial Spot & Others */}
                      <circle
                        cx="90"
                        cy="90"
                        r="70"
                        fill="none"
                        stroke="var(--color-forest)"
                        strokeWidth="22"
                        strokeDasharray="439.8"
                        strokeDashoffset="312.2"
                        transform="rotate(166 90 90)"
                      />
                    </svg>
                    <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', textAlign: 'center' }}>
                      <span style={{ fontFamily: 'var(--font-display)', fontSize: '1.75rem', color: 'var(--color-forest)', display: 'block', lineHeight: 1 }}>
                        14.8K
                      </span>
                      <span style={{ fontSize: '0.68rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                        Scans
                      </span>
                    </div>
                  </div>

                  <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '1.25rem', color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                    Pathogen Inspection
                  </h4>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', maxWidth: '280px', lineHeight: 1.5 }}>
                    Click any pathogen row on the left to inspect its epidemiological vector, precision stats, and targeted chemical/organic mitigation protocols.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </Reveal>

      {/* 5. Seasonal Microclimate Outbreak Risk Heatmap & Trend */}
      <Reveal delay={0.2}>
        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: 'var(--radius-card)',
            padding: 'clamp(2rem, 4vw, 3rem)',
            border: 'var(--border-moss)',
            boxShadow: 'var(--shadow-card)',
            marginBottom: '3.5rem',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem', marginBottom: '2rem' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                <span className="badge-fs badge-amber">Outbreak Heatmap</span>
                <span className="label-tracked">MULTI-ZONE 6-WEEK EPIDEMIOLOGY MATRIX</span>
              </div>
              <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 'clamp(1.75rem, 3vw, 2.5rem)', color: 'var(--color-forest)', textTransform: 'uppercase' }}>
                Seasonal Outbreak Risk Matrix
              </h2>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', fontSize: '0.75rem', fontWeight: 600 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '3px', backgroundColor: 'rgba(1, 71, 46, 0.2)' }} />
                <span>Low Risk (&le;40%)</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '3px', backgroundColor: 'rgba(201, 138, 27, 0.4)' }} />
                <span>Moderate Risk (41-70%)</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '3px', backgroundColor: 'rgba(181, 83, 47, 0.7)' }} />
                <span>Critical Risk (&gt;70%)</span>
              </div>
            </div>
          </div>

          {/* Matrix Heatmap Table */}
          <div style={{ overflowX: 'auto', marginBottom: '2rem' }}>
            <table style={{ width: '100%', borderCollapse: 'separate', borderSpacing: '0.65rem' }}>
              <thead>
                <tr>
                  <th style={{ textAlign: 'left', padding: '0.5rem 1rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Agro-Climatic Belt
                  </th>
                  <th style={{ textAlign: 'center', padding: '0.5rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Avg Temp
                  </th>
                  <th style={{ textAlign: 'center', padding: '0.5rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Avg RH
                  </th>
                  {['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6'].map((w) => (
                    <th key={w} style={{ textAlign: 'center', padding: '0.5rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--color-forest)' }}>
                      {w}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {heatmapData.map((row) => (
                  <tr key={row.code}>
                    <td style={{ padding: '0.75rem 1rem', fontWeight: 700, fontSize: '0.9rem', color: 'var(--color-forest)', backgroundColor: 'var(--surface-cream)', borderRadius: '1rem', whiteSpace: 'nowrap' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <MapPin size={15} color="var(--color-forest)" />
                        <span>{row.district}</span>
                      </div>
                    </td>
                    <td style={{ textAlign: 'center', padding: '0.75rem', fontWeight: 600, fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      {row.avgTemp}
                    </td>
                    <td style={{ textAlign: 'center', padding: '0.75rem', fontWeight: 600, fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      {row.avgHumidity}
                    </td>

                    {row.riskScores.map((cell) => {
                      const bgColor = getHeatmapBg(cell.score);
                      const textColor = getHeatmapColor(cell.score);

                      return (
                        <td
                          key={cell.week}
                          style={{
                            textAlign: 'center',
                            padding: '0.75rem',
                            backgroundColor: bgColor,
                            borderRadius: '1rem',
                            border: `1px solid ${textColor}30`,
                            cursor: 'pointer',
                            transition: 'transform 0.2s, box-shadow 0.2s',
                          }}
                          title={`Temperature: ${cell.temp} | RH: ${cell.rh} | Leaf Wetness: ${cell.wetness}`}
                        >
                          <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.25rem', color: textColor, lineHeight: 1 }}>
                            {cell.score}%
                          </div>
                          <div style={{ fontSize: '0.65rem', fontWeight: 800, textTransform: 'uppercase', color: textColor, marginTop: '0.2rem' }}>
                            {cell.label}
                          </div>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Microclimate Outbreak Curve Explanation */}
          <div
            style={{
              backgroundColor: 'var(--surface-cream)',
              borderRadius: '1.25rem',
              padding: '1.25rem 1.75rem',
              border: 'var(--border-moss)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '1rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <Info size={20} color="var(--color-forest)" />
              <p style={{ fontSize: '0.875rem', color: 'var(--color-forest)', margin: 0, maxWidth: '800px', lineHeight: 1.5 }}>
                <strong>Microclimate Risk Trigger Logic:</strong> Infection risk surges when continuous leaf wetness exceeds 6.0 hours concurrently with relative humidity &gt;85% and temperatures in the 18°C–24°C sporulation band.
              </p>
            </div>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setActiveTab('risk')}
            >
              Open Live Risk Engine
            </Button>
          </div>
        </div>
      </Reveal>

      {/* 6. Embedded Analytics Dashboard Container (Metabase / Tableau Style) */}
      <Reveal delay={0.25}>
        <div
          style={{
            backgroundColor: 'var(--color-forest)',
            color: 'var(--color-cream)',
            borderRadius: 'var(--radius-card)',
            padding: 'clamp(2rem, 4vw, 3rem)',
            boxShadow: 'var(--shadow-deep)',
            marginBottom: '3.5rem',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          {/* Dashboard Chrome / Header Bar */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '1rem',
              paddingBottom: '1.5rem',
              borderBottom: '1px solid rgba(204, 213, 174, 0.25)',
              marginBottom: '2rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <span style={{ width: '10px', height: '10px', borderRadius: '50%', backgroundColor: '#10b981', display: 'inline-block' }} />
                <span className="label-tracked-light" style={{ fontSize: '0.72rem' }}>
                  REGIONAL MONITORING: ACTIVE
                </span>
              </div>
              <span style={{ color: 'rgba(204, 213, 174, 0.4)' }}>|</span>
              <span style={{ fontSize: '0.8rem', color: 'var(--color-sage)' }}>
                Updated 12 minutes ago
              </span>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
              {showTechnicalDetails && (
                <button
                  type="button"
                  onClick={() => setShowSqlModal(!showSqlModal)}
                  style={{
                    backgroundColor: 'rgba(204, 213, 174, 0.15)',
                    border: '1px solid rgba(204, 213, 174, 0.3)',
                    color: 'var(--color-cream)',
                    borderRadius: 'var(--radius-pill)',
                    padding: '0.4rem 0.9rem',
                    fontSize: '0.75rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.35rem',
                  }}
                >
                  <Database size={14} />
                  <span>{showSqlModal ? 'Hide SQL' : 'View Query'}</span>
                </button>
              )}

              <button
                type="button"
                onClick={() => alert('Sample CSV regional report export initiated.')}
                style={{
                  backgroundColor: 'var(--color-sage)',
                  border: 'none',
                  color: 'var(--color-forest)',
                  borderRadius: 'var(--radius-pill)',
                  padding: '0.4rem 0.9rem',
                  fontSize: '0.75rem',
                  fontWeight: 700,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.35rem',
                }}
              >
                <Download size={14} />
                <span>Export Report</span>
              </button>
            </div>
          </div>

          {/* Optional SQL Modal / Tray (Technical mode only) */}
          {showTechnicalDetails && showSqlModal && (
            <div
              style={{
                backgroundColor: 'rgba(0, 40, 24, 0.85)',
                borderRadius: '1rem',
                padding: '1.25rem',
                marginBottom: '2rem',
                border: '1px solid rgba(204, 213, 174, 0.2)',
                fontFamily: 'monospace',
                fontSize: '0.8rem',
                color: 'var(--color-sage)',
                lineHeight: 1.5,
              }}
            >
              <div style={{ color: 'var(--color-cream)', fontWeight: 'bold', marginBottom: '0.5rem' }}>
                -- Diagnostic Aggregation View (PostgreSQL Materialized View):
              </div>
              <div>
                SELECT district_id, crop_species, predicted_class, COUNT(*) as scan_volume,
                <br />
                &nbsp;&nbsp;ROUND(AVG(confidence_score)::numeric, 3) as avg_confidence,
                <br />
                &nbsp;&nbsp;MAX(nasa_relative_humidity) as max_rh,
                <br />
                &nbsp;&nbsp;CASE WHEN MAX(nasa_relative_humidity) &gt; 85.0 THEN &apos;CRITICAL_SPORULATION&apos; ELSE &apos;STABLE&apos; END as risk_state
                <br />
                FROM agrivision_scans JOIN environmental_telemetry USING (geohash_prefix)
                <br />
                WHERE recorded_at &gt;= NOW() - INTERVAL &apos;45 days&apos;
                <br />
                GROUP BY district_id, crop_species, predicted_class
                <br />
                ORDER BY scan_volume DESC;
              </div>
            </div>
          )}

          {/* 3 Monitoring Cards inside Embedded Dashboard */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem' }}>
            {/* Widget 1: Weather Risk Conditions */}
            <div
              style={{
                backgroundColor: 'rgba(254, 250, 224, 0.05)',
                borderRadius: '1.5rem',
                padding: '1.75rem',
                border: '1px solid rgba(204, 213, 174, 0.2)',
              }}
            >
              <span className="label-tracked-light" style={{ fontSize: '0.68rem', display: 'block', marginBottom: '0.35rem' }}>
                WEATHER CONDITIONS
              </span>
              <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '1.4rem', color: 'var(--color-cream)', marginBottom: '1rem' }}>
                Humidity & Heat Risk
              </h4>

              {/* Graphical Polygon Representation */}
              <div style={{ height: '140px', width: '100%', position: 'relative', marginBottom: '1rem' }}>
                <svg width="100%" height="100%" viewBox="0 0 280 140" preserveAspectRatio="none">
                  {/* Axis lines */}
                  <line x1="25" y1="120" x2="265" y2="120" stroke="rgba(204, 213, 174, 0.3)" strokeWidth="1.5" />
                  <line x1="25" y1="15" x2="25" y2="120" stroke="rgba(204, 213, 174, 0.3)" strokeWidth="1.5" />
                  
                  {/* Danger Zone Polygon */}
                  <polygon
                    points="70,105 130,35 220,50 190,110"
                    fill="rgba(181, 83, 47, 0.45)"
                    stroke="var(--color-clay)"
                    strokeWidth="2"
                  />
                  {/* Current Cluster Dot */}
                  <circle cx="150" cy="55" r="7" fill="var(--color-cream)" stroke="var(--color-clay)" strokeWidth="2.5" />
                </svg>
              </div>

              <div style={{ fontSize: '0.8rem', color: 'rgba(204, 213, 174, 0.85)', lineHeight: 1.4 }}>
                Current warm and humid weather (23.4°C, 89% humidity) favors rapid blight spread.
              </div>
            </div>

            {/* Widget 2: Diagnostic Volume Trajectory */}
            <div
              style={{
                backgroundColor: 'rgba(254, 250, 224, 0.05)',
                borderRadius: '1.5rem',
                padding: '1.75rem',
                border: '1px solid rgba(204, 213, 174, 0.2)',
              }}
            >
              <span className="label-tracked-light" style={{ fontSize: '0.68rem', display: 'block', marginBottom: '0.35rem' }}>
                FARMER CHECKS
              </span>
              <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '1.4rem', color: 'var(--color-cream)', marginBottom: '1rem' }}>
                Weekly Photos Checked
              </h4>

              {/* Bar Chart Bars */}
              <div style={{ display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', height: '140px', gap: '0.5rem', marginBottom: '1rem', paddingBottom: '0.5rem', borderBottom: '1px solid rgba(204, 213, 174, 0.2)' }}>
                {[
                  { w: 'W1', h: 45, v: '1.2k' },
                  { w: 'W2', h: 60, v: '1.8k' },
                  { w: 'W3', h: 90, v: '2.9k' },
                  { w: 'W4', h: 100, v: '3.4k' },
                  { w: 'W5', h: 80, v: '2.5k' },
                  { w: 'W6', h: 65, v: '2.1k' },
                ].map((bar) => (
                  <div key={bar.w} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', flex: 1 }}>
                    <span style={{ fontSize: '0.65rem', color: 'rgba(204, 213, 174, 0.7)', marginBottom: '0.25rem' }}>
                      {bar.v}
                    </span>
                    <div
                      style={{
                        width: '100%',
                        height: `${bar.h}px`,
                        backgroundColor: bar.h >= 90 ? 'var(--color-clay)' : 'var(--color-sage)',
                        borderRadius: '4px 4px 0 0',
                        transition: 'height 0.4s',
                      }}
                    />
                    <span style={{ fontSize: '0.7rem', color: 'var(--color-cream)', marginTop: '0.35rem', fontWeight: 600 }}>
                      {bar.w}
                    </span>
                  </div>
                ))}
              </div>

              <div style={{ fontSize: '0.8rem', color: 'rgba(204, 213, 174, 0.85)', lineHeight: 1.4 }}>
                Diagnostic scan surges peak at Week 4 following continuous 3-day precipitation events.
              </div>
            </div>

            {/* Widget 3: Treatment Adoption Ratio */}
            <div
              style={{
                backgroundColor: 'rgba(254, 250, 224, 0.05)',
                borderRadius: '1.5rem',
                padding: '1.75rem',
                border: '1px solid rgba(204, 213, 174, 0.2)',
              }}
            >
              <span className="label-tracked-light" style={{ fontSize: '0.68rem', display: 'block', marginBottom: '0.35rem' }}>
                FARMER INTERVENTION MIX
              </span>
              <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '1.4rem', color: 'var(--color-cream)', marginBottom: '1rem' }}>
                Treatment Modality Adoption
              </h4>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', marginBottom: '1.25rem' }}>
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.25rem' }}>
                    <span>Biological (Trichoderma, Bacillus)</span>
                    <span style={{ fontWeight: 'bold' }}>44.8%</span>
                  </div>
                  <div style={{ height: '6px', backgroundColor: 'rgba(204, 213, 174, 0.2)', borderRadius: '3px' }}>
                    <div style={{ width: '44.8%', height: '100%', backgroundColor: 'var(--color-sage)', borderRadius: '3px' }} />
                  </div>
                </div>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.25rem' }}>
                    <span>Organic (Neem NSKE, Copper)</span>
                    <span style={{ fontWeight: 'bold' }}>31.4%</span>
                  </div>
                  <div style={{ height: '6px', backgroundColor: 'rgba(204, 213, 174, 0.2)', borderRadius: '3px' }}>
                    <div style={{ width: '31.4%', height: '100%', backgroundColor: 'var(--color-olive)', borderRadius: '3px' }} />
                  </div>
                </div>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.25rem' }}>
                    <span>Conventional Synthetic Chemical</span>
                    <span style={{ fontWeight: 'bold' }}>23.8%</span>
                  </div>
                  <div style={{ height: '6px', backgroundColor: 'rgba(204, 213, 174, 0.2)', borderRadius: '3px' }}>
                    <div style={{ width: '23.8%', height: '100%', backgroundColor: 'var(--color-clay)', borderRadius: '3px' }} />
                  </div>
                </div>
              </div>

              <div style={{ fontSize: '0.8rem', color: 'rgba(204, 213, 174, 0.85)', lineHeight: 1.4 }}>
                Biological control adoption up 14% this quarter, aligned with zero Pre-Harvest Interval (PHI) compliance.
              </div>
            </div>
          </div>
        </div>
      </Reveal>

      {/* 7. Clinical Pathology Field Surveillance Log */}
      <Reveal delay={0.3}>
        <div
          style={{
            backgroundColor: '#ffffff',
            borderRadius: 'var(--radius-card)',
            padding: 'clamp(2rem, 4vw, 3rem)',
            border: 'var(--border-moss)',
            boxShadow: 'var(--shadow-card)',
            marginBottom: '3.5rem',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '2rem' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                <span className="badge-fs badge-forest">Recent Activity</span>
                <span className="label-tracked">RECENT FARMER CHECKS</span>
              </div>
              <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 'clamp(1.75rem, 3vw, 2.5rem)', color: 'var(--color-forest)', textTransform: 'uppercase' }}>
                Field Check Records
              </h2>
            </div>

            {/* Log Search Input */}
            <div style={{ minWidth: '260px' }}>
              <Input
                type="text"
                placeholder="Search district or disease..."
                value={searchLog}
                onChange={(e) => setSearchLog(e.target.value)}
                style={{
                  backgroundColor: 'rgba(254, 250, 224, 0.5)',
                  fontSize: '0.85rem',
                  padding: '0.5rem 1rem',
                }}
              />
            </div>
          </div>

          {/* Table Container */}
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid rgba(163, 177, 138, 0.3)' }}>
                  <th style={{ padding: '0.85rem 1rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Record / Date
                  </th>
                  <th style={{ padding: '0.85rem 1rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Location & Crop
                  </th>
                  <th style={{ padding: '0.85rem 1rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Problem Found
                  </th>
                  <th style={{ padding: '0.85rem 1rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    How Sure We Are
                  </th>
                  <th style={{ padding: '0.85rem 1rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Area Risk
                  </th>
                  <th style={{ padding: '0.85rem 1rem', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.15em', color: 'var(--text-muted)' }}>
                    Care Advice
                  </th>
                </tr>
              </thead>
              <tbody>
                {filteredLogs.map((log) => (
                  <tr
                    key={log.id}
                    style={{
                      borderBottom: '1px solid rgba(163, 177, 138, 0.2)',
                      transition: 'background-color 0.15s ease',
                    }}
                    onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'rgba(254, 250, 224, 0.4)')}
                    onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
                  >
                    <td style={{ padding: '1rem', whiteSpace: 'nowrap' }}>
                      <div style={{ fontWeight: 800, fontSize: '0.85rem', color: 'var(--color-forest)' }}>
                        {log.id}
                      </div>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                        {log.date}
                      </div>
                    </td>

                    <td style={{ padding: '1rem' }}>
                      <div style={{ fontWeight: 700, fontSize: '0.875rem', color: 'var(--color-forest)' }}>
                        {log.district}
                      </div>
                      <span className="badge-fs badge-olive" style={{ fontSize: '0.65rem', padding: '0.15rem 0.5rem', marginTop: '0.2rem', display: 'inline-block' }}>
                        {log.crop}
                      </span>
                    </td>

                    <td style={{ padding: '1rem' }}>
                      <div style={{ fontWeight: 700, fontSize: '0.875rem', color: 'var(--color-forest)' }}>
                        {log.diagnosis}
                      </div>
                    </td>

                    <td style={{ padding: '1rem', whiteSpace: 'nowrap' }}>
                      <span style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)' }}>
                        {showTechnicalDetails ? log.confidence : (parseFloat(log.confidence) >= 85 ? 'High' : 'Medium')}
                      </span>
                    </td>

                    <td style={{ padding: '1rem', whiteSpace: 'nowrap' }}>
                      <span
                        style={{
                          fontWeight: 800,
                          fontSize: '0.875rem',
                          color: parseInt(log.riskScore) > 75 ? 'var(--color-clay)' : parseInt(log.riskScore) > 50 ? 'var(--color-amber)' : 'var(--color-forest)',
                        }}
                      >
                        {log.riskScore}
                      </span>
                    </td>

                    <td style={{ padding: '1rem', maxWidth: '320px', fontSize: '0.825rem', color: 'var(--text-secondary)', lineHeight: 1.4 }}>
                      {log.action}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </Reveal>

      {/* 8. District Agronomic Directives & Call to Action */}
      <Reveal delay={0.35}>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
            gap: '2rem',
          }}
        >
          {/* Directive 1 */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: 'var(--radius-card)',
              padding: '2.25rem',
              border: 'var(--border-moss)',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            <span className="badge-fs badge-clay" style={{ marginBottom: '0.85rem' }}>
              Extension Directive #01
            </span>
            <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', color: 'var(--color-forest)', textTransform: 'uppercase', marginBottom: '0.5rem' }}>
              Nashik & Pune Late Blight Alert
            </h3>
            <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.55, marginBottom: '1.5rem' }}>
              Due to persistent nocturnal relative humidity exceeding 92% in Niphad and Haveli talukas, prophylactic bio-fungicide sprays (Trichoderma harzianum) should be completed within 24 hours prior to forecasted overcast spells.
            </p>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setActiveTab('recommendations')}
              icon={<ChevronRight size={16} />}
            >
              Consult Guidelines
            </Button>
          </div>

          {/* Directive 2 */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: 'var(--radius-card)',
              padding: '2.25rem',
              border: 'var(--border-moss)',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            <span className="badge-fs badge-amber" style={{ marginBottom: '0.85rem' }}>
              Extension Directive #02
            </span>
            <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', color: 'var(--color-forest)', textTransform: 'uppercase', marginBottom: '0.5rem' }}>
              Kolhapur Solanaceous Bacterial Wash
            </h3>
            <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.55, marginBottom: '1.5rem' }}>
              Waterlogging observed in low-lying riverbed farms in Shirol has accelerated bacterial spot incidence. Growers are advised to apply fixed copper bactericide formulations and suspend overhead sprinkler irrigation.
            </p>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setActiveTab('experts')}
              icon={<ChevronRight size={16} />}
            >
              Contact Agronomist
            </Button>
          </div>

          {/* Directive 3 */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: 'var(--radius-card)',
              padding: '2.25rem',
              border: 'var(--border-moss)',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            <span className="badge-fs badge-forest" style={{ marginBottom: '0.85rem' }}>
              Farmer Action Plan
            </span>
            <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', color: 'var(--color-forest)', textTransform: 'uppercase', marginBottom: '0.5rem' }}>
              Check a Crop Leaf Photo
            </h3>
            <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.55, marginBottom: '1.5rem' }}>
              Do your plant leaves show yellow spots or dark patches? Take a clear photo with your phone to find the problem and get safe treatment steps.
            </p>
            <Button
              variant="primary"
              size="sm"
              onClick={() => setActiveTab('diagnosis')}
              icon={<ChevronRight size={16} />}
            >
              Check Leaf Photo
            </Button>
          </div>
        </div>
      </Reveal>
    </div>
  );
};
