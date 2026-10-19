import React, { useState, useRef } from 'react';
import { useApp } from '../context/AppContext';
import { diagnoseCropImage } from '../api';
import {
  UploadCloud,
  ChevronRight,
  ArrowRight,
  RefreshCw,
  Info,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  Sparkles,
  Camera
} from 'lucide-react';

/**
 * Screen 2 & Screen 3: Diagnose Page (/diagnose) & Analysis Results (/results)
 * Matches reference mockup:
 * - Header: AI CROP DIAGNOSIS
 * - Tabs: Upload Image, Sample Images, Instructions
 * - Large white rounded dropzone with cloud icon, upload button
 * - "Try with sample images": 5 circular thumbnails (Tomato, Potato, Chilli, Mango, Rice)
 * - Screen 3: Analysis Results with Breadcrumbs, left leaf with simulated badge & thumbnails,
 *   right column with Detected Disease, Confidence, Severity/Risk bars, and Top Predictions list.
 */
export const DiagnosisPage = () => {
  const { setActiveDiagnosis, setActiveTab, showToast } = useApp();

  const [activeTabSub, setActiveTabSub] = useState('upload'); // 'upload' | 'samples' | 'instructions'
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const fileInputRef = useRef(null);
  const cameraInputRef = useRef(null);

  // 5 Sample crops matching Screen 2 in mockup
  const sampleCrops = [
    {
      name: 'Tomato Leaf',
      disease: 'Tomato Early Blight',
      pathogen: 'Alternaria solani',
      color: '#d97706',
      variant: 'tomato_early_blight',
    },
    {
      name: 'Potato Leaf',
      disease: 'Potato Late Blight',
      pathogen: 'Phytophthora infestans',
      color: '#b91c1c',
      variant: 'potato_late_blight',
    },
    {
      name: 'Chilli Leaf',
      disease: 'Chilli Bacterial Spot',
      pathogen: 'Xanthomonas campestris',
      color: '#c2410c',
      variant: 'chilli_bacterial_spot',
    },
    {
      name: 'Mango Leaf',
      disease: 'Mango Anthracnose',
      pathogen: 'Colletotrichum gloeosporioides',
      color: '#4d7c0f',
      variant: 'mango_anthracnose',
    },
    {
      name: 'Rice Leaf',
      disease: 'Rice Bacterial Blight',
      pathogen: 'Xanthomonas oryzae',
      color: '#15803d',
      variant: 'rice_bacterial_blight',
    },
  ];

  // Helper to draw realistic offline botanical leaf specimen
  const generateSampleLeafBlob = (variant) => {
    const canvas = document.createElement('canvas');
    canvas.width = 400;
    canvas.height = 400;
    const ctx = canvas.getContext('2d');

    // Natural soil/field ambient background
    const bgGrad = ctx.createRadialGradient(200, 200, 50, 200, 200, 250);
    bgGrad.addColorStop(0, '#f0fdf4');
    bgGrad.addColorStop(1, '#dcfce7');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, 400, 400);

    // Leaf lamina outline
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(200, 40);
    ctx.bezierCurveTo(360, 110, 340, 310, 200, 370);
    ctx.bezierCurveTo(60, 310, 40, 110, 200, 40);
    ctx.fillStyle = '#2d6a4f';
    ctx.fill();
    ctx.strokeStyle = '#52b788';
    ctx.lineWidth = 3;
    ctx.stroke();

    // Central primary leaf vein
    ctx.beginPath();
    ctx.moveTo(200, 50);
    ctx.quadraticCurveTo(204, 200, 200, 360);
    ctx.strokeStyle = '#74c69d';
    ctx.lineWidth = 4;
    ctx.stroke();

    // Secondary lateral veins
    for (let y = 100; y < 330; y += 45) {
      ctx.beginPath();
      ctx.moveTo(200, y);
      ctx.quadraticCurveTo(250, y - 10, 310, y + 15);
      ctx.strokeStyle = 'rgba(116, 198, 157, 0.6)';
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(200, y);
      ctx.quadraticCurveTo(150, y - 10, 90, y + 15);
      ctx.strokeStyle = 'rgba(116, 198, 157, 0.6)';
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    // Concentric ring lesions (Early Blight / Leaf Spots)
    ctx.beginPath();
    ctx.arc(160, 150, 42, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(217, 119, 6, 0.45)';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(160, 150, 28, 0, Math.PI * 2);
    ctx.fillStyle = '#78350f';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(160, 150, 14, 0, Math.PI * 2);
    ctx.fillStyle = '#451a03';
    ctx.fill();

    // Secondary lesion
    ctx.beginPath();
    ctx.arc(245, 230, 30, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(217, 119, 6, 0.4)';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(245, 230, 18, 0, Math.PI * 2);
    ctx.fillStyle = '#78350f';
    ctx.fill();

    ctx.restore();

    return new Promise((resolve) => {
      canvas.toBlob((blob) => {
        resolve(new File([blob], `${variant}_specimen.jpg`, { type: 'image/jpeg' }));
      }, 'image/jpeg', 0.95);
    });
  };

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      executeDiagnosis(file);
    }
  };

  const handleSampleSelect = async (sample) => {
    try {
      setLoading(true);
      const file = await generateSampleLeafBlob(sample.variant);
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      await executeDiagnosis(file, sample);
    } catch (err) {
      showToast('Could not load sample leaf.', 'error');
      setLoading(false);
    }
  };

  const executeDiagnosis = async (file, sampleInfo = null) => {
    setLoading(true);
    try {
      const data = await diagnoseCropImage(file);
      setResult(data);
      setActiveDiagnosis(data);
      showToast('Crop analysis complete!');
    } catch (err) {
      // Offline fallback demonstration matching Screen 3
      const fallbackResult = {
        predicted_class: sampleInfo ? sampleInfo.disease : 'Early Blight',
        pathogen: sampleInfo ? sampleInfo.pathogen : 'Alternaria solani',
        confidence: 0.78,
        is_simulated: true,
        severity_level: 'Moderate',
        risk_level: 'Medium',
        top_predictions: [
          { class_name: sampleInfo ? sampleInfo.disease : 'Early Blight', confidence: 0.78 },
          { class_name: 'Healthy Leaf', confidence: 0.12 },
          { class_name: 'Septoria Leaf Spot', confidence: 0.06 },
          { class_name: 'Bacterial Spot', confidence: 0.04 },
        ],
      };
      setResult(fallbackResult);
      setActiveDiagnosis(fallbackResult);
      showToast('Analysis complete (Offline Demonstration)');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setSelectedFile(null);
    setPreviewUrl(null);
    setResult(null);
  };

  return (
    <div className="page-container" style={{ maxWidth: '1100px' }}>
      {/* =========================================================================
          SCREEN 3: ANALYSIS RESULTS VIEW (Rendered when Result is Available)
         ========================================================================= */}
      {result ? (
        <div>
          {/* Breadcrumbs */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              fontSize: '0.825rem',
              color: 'var(--text-muted)',
              marginBottom: '1rem',
              fontWeight: 600,
            }}
          >
            <span
              style={{ cursor: 'pointer', color: 'var(--color-forest)' }}
              onClick={() => setActiveTab('home')}
            >
              Home
            </span>
            <ChevronRight size={14} />
            <span style={{ cursor: 'pointer', color: 'var(--color-forest)' }} onClick={handleReset}>
              Diagnose
            </span>
            <ChevronRight size={14} />
            <span style={{ color: 'var(--text-secondary)' }}>Results</span>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
            <h1 className="text-page-title" style={{ margin: 0 }}>
              Analysis Results
            </h1>
            <button
              type="button"
              className="btn-agri-secondary btn-agri-sm"
              onClick={handleReset}
            >
              <RefreshCw size={14} />
              <span>Diagnose Another Leaf</span>
            </button>
          </div>

          {/* 2-Column Results Layout matching Screen 3 */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
              gap: '2.5rem',
              alignItems: 'start',
            }}
          >
            {/* Left Column: Leaf Image with Simulated Tag & Gallery Strip */}
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '20px',
                border: '1px solid var(--color-card-border)',
                padding: '1.5rem',
                boxShadow: 'var(--shadow-card)',
              }}
            >
              <div
                style={{
                  position: 'relative',
                  width: '100%',
                  aspectRatio: '1 / 1',
                  borderRadius: '16px',
                  overflow: 'hidden',
                  backgroundColor: '#f0fdf4',
                  marginBottom: '1.25rem',
                }}
              >
                {previewUrl ? (
                  <img
                    src={previewUrl}
                    alt="Analyzed leaf specimen"
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                  />
                ) : (
                  <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Leaf size={48} color="var(--color-forest)" />
                  </div>
                )}

                {/* Simulated Badge in top left corner (Screen 3) */}
                <div
                  style={{
                    position: 'absolute',
                    top: '12px',
                    left: '12px',
                    backgroundColor: '#fee2e2',
                    color: '#b91c1c',
                    border: '1px solid #f87171',
                    borderRadius: 'var(--radius-pill)',
                    padding: '0.3rem 0.75rem',
                    fontSize: '0.75rem',
                    fontWeight: 800,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.35rem',
                    boxShadow: '0 2px 6px rgba(0,0,0,0.1)',
                  }}
                >
                  <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#ef4444' }} />
                  <span>Simulated Result</span>
                </div>
              </div>

              {/* Thumbnail row below image */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.65rem' }}>
                {[1, 2, 3, 4].map((idx) => (
                  <div
                    key={idx}
                    style={{
                      aspectRatio: '1/1',
                      borderRadius: '10px',
                      overflow: 'hidden',
                      border: idx === 1 ? '2px solid var(--color-forest)' : '1px solid var(--color-card-border)',
                      backgroundColor: '#f8f9f3',
                    }}
                  >
                    {previewUrl && (
                      <img
                        src={previewUrl}
                        alt="Crop angle"
                        style={{ width: '100%', height: '100%', objectFit: 'cover', opacity: idx === 1 ? 1 : 0.6 }}
                      />
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Right Column: Detected Disease, Confidence, Severity/Risk bars, Top Predictions */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
              {/* Detected Disease Card */}
              <div
                style={{
                  backgroundColor: '#ffffff',
                  borderRadius: '20px',
                  border: '1px solid var(--color-card-border)',
                  padding: '1.75rem',
                  boxShadow: 'var(--shadow-card)',
                }}
              >
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '0.35rem' }}>
                  Detected Disease
                </div>

                <h2
                  style={{
                    fontSize: '1.85rem',
                    fontWeight: 900,
                    color: 'var(--color-forest)',
                    marginBottom: '0.2rem',
                    lineHeight: 1.2,
                  }}
                >
                  {result.predicted_class || 'Early Blight'}
                </h2>
                <div style={{ fontSize: '0.9rem', fontStyle: 'italic', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
                  ({result.pathogen || 'Alternaria solani'})
                </div>

                <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--color-forest)', marginBottom: '1.5rem' }}>
                  Confidence: {Math.round((result.confidence || 0.78) * 100)}%{' '}
                  <span style={{ color: '#b91c1c', fontSize: '0.78rem' }}>(Simulated)</span>
                </div>

                {/* Severity Level Progress Bar */}
                <div style={{ marginBottom: '1.25rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.825rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                    <span style={{ color: 'var(--color-forest)' }}>Severity Level</span>
                    <span style={{ color: '#d97706' }}>{result.severity_level || 'Moderate'}</span>
                  </div>
                  <div style={{ height: '8px', backgroundColor: '#e2e8d8', borderRadius: '4px', overflow: 'hidden' }}>
                    <div style={{ width: '65%', height: '100%', backgroundColor: '#f59e0b', borderRadius: '4px' }} />
                  </div>
                </div>

                {/* Risk Level Progress Bar */}
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.825rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                    <span style={{ color: 'var(--color-forest)' }}>Risk Level</span>
                    <span style={{ color: '#d97706' }}>{result.risk_level || 'Medium'}</span>
                  </div>
                  <div style={{ height: '8px', backgroundColor: '#e2e8d8', borderRadius: '4px', overflow: 'hidden' }}>
                    <div style={{ width: '55%', height: '100%', backgroundColor: '#f97316', borderRadius: '4px' }} />
                  </div>
                </div>
              </div>

              {/* Top Predictions Card (Screen 3) */}
              <div
                style={{
                  backgroundColor: '#ffffff',
                  borderRadius: '20px',
                  border: '1px solid var(--color-card-border)',
                  padding: '1.75rem',
                  boxShadow: 'var(--shadow-card)',
                }}
              >
                <h3
                  style={{
                    fontSize: '1.05rem',
                    fontWeight: 800,
                    color: 'var(--color-forest)',
                    marginBottom: '1rem',
                  }}
                >
                  Top Predictions
                </h3>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {(result.top_predictions || [
                    { class_name: 'Early Blight', confidence: 0.78 },
                    { class_name: 'Healthy Leaf', confidence: 0.12 },
                    { class_name: 'Septoria Leaf Spot', confidence: 0.06 },
                    { class_name: 'Bacterial Spot', confidence: 0.04 },
                  ]).map((pred, i) => (
                    <div
                      key={i}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        padding: '0.65rem 0.9rem',
                        borderRadius: '10px',
                        backgroundColor: i === 0 ? '#f0fdf4' : 'transparent',
                        border: i === 0 ? '1px solid #bbf7d0' : 'none',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                        <span style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--text-muted)' }}>
                          {i + 1}
                        </span>
                        <span style={{ fontSize: '0.9rem', fontWeight: i === 0 ? 800 : 600, color: 'var(--color-forest)' }}>
                          {pred.class_name}
                        </span>
                      </div>
                      <span style={{ fontSize: '0.9rem', fontWeight: 800, color: i === 0 ? 'var(--color-accent-green)' : 'var(--text-muted)' }}>
                        {Math.round(pred.confidence * 100)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              {/* CTA to Treatment Recommendations */}
              <button
                type="button"
                className="btn-agri-primary"
                onClick={() => {
                  setActiveTab('recommendations');
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
                style={{ width: '100%', padding: '1rem' }}
              >
                <span>VIEW TREATMENT RECOMMENDATIONS</span>
                <ArrowRight size={16} />
              </button>
            </div>
          </div>
        </div>
      ) : (
        /* =========================================================================
            SCREEN 2: UPLOAD & DIAGNOSE INTERFACE (When No Result Yet)
           ========================================================================= */
        <div>
          {/* Header */}
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <h1
              className="hero-display-title"
              style={{
                fontSize: 'clamp(2.25rem, 5vw, 3.75rem)',
                marginBottom: '0.65rem',
              }}
            >
              AI CROP DIAGNOSIS
            </h1>
            <p
              style={{
                fontSize: '1.05rem',
                color: 'var(--text-secondary)',
                maxWidth: '640px',
                margin: '0 auto 1.5rem',
                lineHeight: 1.5,
              }}
            >
              Upload an image of your plant, leaf, fruit or stem to detect diseases and get treatment suggestions.
            </p>

            {/* 3 Tabs: Upload Image, Sample Images, Instructions */}
            <div style={{ display: 'inline-flex', gap: '0.5rem', backgroundColor: '#ffffff', padding: '0.35rem', borderRadius: 'var(--radius-pill)', border: '1px solid var(--color-card-border)' }}>
              <button
                type="button"
                className={`agri-tab-pill ${activeTabSub === 'upload' ? 'active' : ''}`}
                onClick={() => setActiveTabSub('upload')}
              >
                Upload Image
              </button>
              <button
                type="button"
                className={`agri-tab-pill ${activeTabSub === 'samples' ? 'active' : ''}`}
                onClick={() => setActiveTabSub('samples')}
              >
                Sample Images
              </button>
              <button
                type="button"
                className={`agri-tab-pill ${activeTabSub === 'instructions' ? 'active' : ''}`}
                onClick={() => setActiveTabSub('instructions')}
              >
                Instructions
              </button>
            </div>
          </div>

          {/* Hidden File Inputs */}
          <input
            type="file"
            ref={fileInputRef}
            accept="image/*"
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />
          <input
            type="file"
            ref={cameraInputRef}
            accept="image/*"
            capture="environment"
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />

          {/* Instructions Tab Content */}
          {activeTabSub === 'instructions' && (
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '20px',
                border: '1px solid var(--color-card-border)',
                padding: '2rem',
                boxShadow: 'var(--shadow-card)',
                marginBottom: '3rem',
              }}
            >
              <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1rem' }}>
                How to capture accurate crop leaves:
              </h3>
              <ul style={{ listStyle: 'disc', paddingLeft: '1.5rem', color: 'var(--text-secondary)', lineHeight: 1.8 }}>
                <li>Take close-up photos of leaves showing symptoms (spots, wilting, discoloration).</li>
                <li>Ensure good daytime lighting and avoid heavy shadows or glare.</li>
                <li>Keep the leaf centered and in sharp focus.</li>
                <li>Supported formats: JPG, PNG, WEBP up to 5MB.</li>
              </ul>
            </div>
          )}

          {/* Central White Rounded Dropzone Box (Screen 2) */}
          <div
            onClick={() => fileInputRef.current?.click()}
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '24px',
              border: '2px dashed #b5c7ad',
              padding: 'clamp(2.5rem, 6vw, 4.5rem) 2rem',
              textAlign: 'center',
              boxShadow: 'var(--shadow-card)',
              cursor: 'pointer',
              marginBottom: '3rem',
              transition: 'border-color 0.2s, transform 0.2s',
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.borderColor = 'var(--color-forest)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.borderColor = '#b5c7ad';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
          >
            {/* Cloud Upload Icon */}
            <div
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                backgroundColor: '#e8f5e9',
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: '1.25rem',
              }}
            >
              <UploadCloud size={32} color="var(--color-forest)" />
            </div>

            <h3
              style={{
                fontSize: '1.15rem',
                fontWeight: 700,
                color: 'var(--color-forest)',
                marginBottom: '1.25rem',
              }}
            >
              Drag & drop your image here or click to browse
            </h3>

            <button
              type="button"
              className="btn-agri-primary"
              onClick={(e) => {
                e.stopPropagation();
                fileInputRef.current?.click();
              }}
              style={{ marginBottom: '1.25rem' }}
            >
              UPLOAD IMAGE
            </button>

            <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
              Supported formats: JPG, PNG, WEBP (Max 5MB)
            </div>
          </div>

          {/* "Try with sample images" (Screen 2) */}
          <div>
            <h3
              style={{
                fontSize: '1.15rem',
                fontWeight: 800,
                color: 'var(--color-forest)',
                marginBottom: '1.25rem',
                textAlign: 'center',
              }}
            >
              Try with sample images
            </h3>

            {/* 5 Circular Sample Cards */}
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
                gap: '1.25rem',
              }}
            >
              {sampleCrops.map((sample) => (
                <div
                  key={sample.variant}
                  onClick={() => handleSampleSelect(sample)}
                  style={{
                    backgroundColor: '#ffffff',
                    borderRadius: '16px',
                    border: '1px solid var(--color-card-border)',
                    padding: '1.25rem 1rem',
                    textAlign: 'center',
                    cursor: 'pointer',
                    boxShadow: 'var(--shadow-sm)',
                    transition: 'all 0.2s ease',
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-3px)';
                    e.currentTarget.style.borderColor = 'var(--color-forest)';
                    e.currentTarget.style.boxShadow = 'var(--shadow-hover)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.borderColor = 'var(--color-card-border)';
                    e.currentTarget.style.boxShadow = 'var(--shadow-sm)';
                  }}
                >
                  {/* Circular Leaf Graphic */}
                  <div
                    style={{
                      width: '68px',
                      height: '68px',
                      borderRadius: '50%',
                      margin: '0 auto 0.75rem',
                      backgroundColor: '#e8f5e9',
                      border: '2px solid #ffffff',
                      boxShadow: '0 4px 10px rgba(13, 56, 35, 0.08)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      position: 'relative',
                      overflow: 'hidden',
                    }}
                  >
                    <svg width="40" height="40" viewBox="0 0 100 100" fill="none">
                      <path
                        d="M50 15 C 80 35, 80 75, 50 90 C 20 75, 20 35, 50 15 Z"
                        fill="#2d6a4f"
                      />
                      <circle cx="45" cy="45" r="8" fill={sample.color} />
                    </svg>
                  </div>

                  <div style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {sample.name}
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
