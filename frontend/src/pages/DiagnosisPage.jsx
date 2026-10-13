import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { diagnoseCropImage } from '../api';
import { BBoxCanvas } from '../components/BBoxCanvas';
import {
  UploadCloud,
  AlertTriangle,
  CheckCircle,
  Activity,
  ArrowRight,
  ShieldCheck,
  MessageSquareShare,
  Sliders,
  Sparkles,
} from 'lucide-react';

export const DiagnosisPage = () => {
  const { setActiveDiagnosis, setActiveTab, showToast, activeCrop } = useApp();
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [testLowConfidence, setTestLowConfidence] = useState(false);

  // Sample leaf demo images
  const sampleImages = [
    {
      label: 'Early Blight Sample (Tomato)',
      url: 'https://images.unsplash.com/photo-1592417817098-8f3d6910985c?auto=format&fit=crop&w=600&q=80',
    },
    {
      label: 'Foliar Spotting (Field Leaf)',
      url: 'https://images.unsplash.com/photo-1530595467537-0b5996c41f2d?auto=format&fit=crop&w=600&q=80',
    },
  ];

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setResult(null);
    }
  };

  const handleSampleClick = async (sampleUrl) => {
    try {
      setLoading(true);
      const res = await fetch(sampleUrl);
      const blob = await res.blob();
      const file = new File([blob], 'sample_leaf.jpg', { type: 'image/jpeg' });
      setSelectedFile(file);
      setPreviewUrl(sampleUrl);
      setResult(null);
    } catch (err) {
      showToast('Could not load sample image.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleRunDiagnosis = async () => {
    if (!selectedFile) {
      showToast('Please select or upload a crop leaf image.', 'error');
      return;
    }

    setLoading(true);
    try {
      const mockScenario = testLowConfidence ? 'low_confidence' : null;
      const data = await diagnoseCropImage(selectedFile, mockScenario);
      setResult(data);
      setActiveDiagnosis(data);
      if (data.needs_expert_review) {
        showToast('Confidence below threshold (<70%). Expert review recommended.', 'warning');
      } else {
        showToast('Diagnosis complete.');
      }
    } catch (err) {
      showToast(err.response?.data?.detail || 'Diagnosis failed. Check backend connection.', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {/* Page Header */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.85rem', marginBottom: '0.35rem' }}>AI Crop Disease Diagnosis</h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
          Dual-stage PyTorch CNN pathogen classification & YOLO lesion localization with automated confidence-gated expert escalation.
        </p>
      </div>

      <div className="grid-2" style={{ alignItems: 'start' }}>
        {/* Left: Uploader Card */}
        <div className="glass-card" style={{ padding: '1.75rem' }}>
          <h3 style={{ fontSize: '1.15rem', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <UploadCloud size={20} color="var(--primary-600)" />
            Upload Leaf Specimen
          </h3>

          {/* Drag & Drop Area */}
          <label
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              border: '2px dashed var(--surface-border-strong)',
              borderRadius: '0.85rem',
              padding: '2.5rem 1.5rem',
              cursor: 'pointer',
              background: previewUrl ? 'white' : 'var(--surface-subtle)',
              transition: 'border-color 0.2s',
            }}
          >
            <input type="file" accept="image/*" onChange={handleFileChange} style={{ display: 'none' }} />
            {previewUrl ? (
              <div style={{ textAlign: 'center' }}>
                <img
                  src={previewUrl}
                  alt="Preview"
                  style={{ maxHeight: '240px', borderRadius: '0.5rem', objectFit: 'cover', margin: '0 auto 0.75rem' }}
                />
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Click to change image</div>
              </div>
            ) : (
              <div style={{ textAlign: 'center' }}>
                <UploadCloud size={44} color="var(--primary-500)" style={{ margin: '0 auto 0.75rem' }} />
                <div style={{ fontWeight: 600, fontSize: '0.95rem', color: 'var(--text-main)' }}>
                  Click or drag leaf photo here
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                  Supports JPEG, PNG, WebP (Field photographs & Macro shots)
                </div>
              </div>
            )}
          </label>

          {/* Quick Sample Selector */}
          <div style={{ marginTop: '1.25rem' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
              OR TRY VERIFIED SAMPLES:
            </div>
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
              {sampleImages.map((s, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={() => handleSampleClick(s.url)}
                  disabled={loading}
                >
                  {s.label}
                </button>
              ))}
            </div>
          </div>

          {/* Mock Scenario Switcher (Demonstrating low confidence routing) */}
          <div
            style={{
              marginTop: '1.5rem',
              padding: '0.85rem 1rem',
              borderRadius: '0.75rem',
              background: testLowConfidence ? 'var(--accent-50)' : 'var(--surface-subtle)',
              border: `1px solid ${testLowConfidence ? 'var(--accent-400)' : 'var(--surface-border)'}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div>
              <div style={{ fontSize: '0.85rem', fontWeight: 700 }}>Simulate Low-Confidence (&lt;70%)</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                Demonstrates automatic fallback to Expert Connect routing
              </div>
            </div>
            <input
              type="checkbox"
              checked={testLowConfidence}
              onChange={(e) => setTestLowConfidence(e.target.checked)}
              style={{ width: '18px', height: '18px', cursor: 'pointer', accentColor: 'var(--accent-500)' }}
            />
          </div>

          {/* Run Button */}
          <button
            className="btn btn-primary"
            onClick={handleRunDiagnosis}
            disabled={loading || !selectedFile}
            style={{ width: '100%', marginTop: '1.25rem', padding: '0.85rem' }}
          >
            {loading ? (
              'Analyzing via CNN + YOLO...'
            ) : (
              <>
                <Sparkles size={18} />
                <span>Run Diagnostic Pipeline</span>
              </>
            )}
          </button>
        </div>

        {/* Right: Results Card */}
        <div>
          {result ? (
            <div className="glass-card" style={{ padding: '1.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem' }}>
                <h3 style={{ fontSize: '1.15rem' }}>Diagnostic Assessment</h3>
                <span
                  className={`badge ${
                    result.detection.confidence >= 0.70 ? 'badge-grade-a' : 'badge-risk-high'
                  }`}
                >
                  {(result.detection.confidence * 100).toFixed(1)}% Confidence
                </span>
              </div>

              {/* Disease Summary Box */}
              <div
                style={{
                  background: 'var(--surface-subtle)',
                  borderRadius: '0.75rem',
                  padding: '1.25rem',
                  border: '1px solid var(--surface-border)',
                  marginBottom: '1.25rem',
                }}
              >
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  Identified Condition
                </div>
                <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--primary-900)', marginTop: '0.2rem' }}>
                  {result.detection.disease_name}
                </div>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
                  Host Crop: <strong>{result.detection.crop_name}</strong> • Lesion Spread:{' '}
                  <strong>{result.detection.severity_percentage}%</strong> ({result.detection.severity_level})
                </div>

                {/* Top-3 Candidates Breakdown */}
                {result.detection.top3 && result.detection.top3.length > 0 && (
                  <div style={{ marginTop: '0.85rem', paddingTop: '0.75rem', borderTop: '1px solid var(--surface-border)' }}>
                    <div style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '0.35rem' }}>
                      Top-3 Diagnostic Probabilities
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.3rem' }}>
                      {result.detection.top3.map((item, idx) => (
                        <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.8rem' }}>
                          <span style={{ color: 'var(--text-main)', fontWeight: idx === 0 ? 600 : 400 }}>
                            {idx + 1}. {item.label.replace(/___|_/g, ' ')}
                          </span>
                          <span style={{ fontWeight: 700, color: idx === 0 ? 'var(--primary-700)' : 'var(--text-muted)' }}>
                            {(item.confidence * 100).toFixed(1)}%
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* YOLO Visual Overlay */}
              <div style={{ marginBottom: '1.25rem' }}>
                <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                  YOLO INFECTED-REGION LOCALIZATION ({result.detection.bounding_boxes.length} lesions detected):
                </div>
                <BBoxCanvas imageUrl={previewUrl} boundingBoxes={result.detection.bounding_boxes} />
              </div>

              {/* Low Confidence Warning / Escalation CTA */}
              {(result.needs_expert || result.needs_expert_review) ? (
                <div
                  style={{
                    background: 'var(--danger-50)',
                    border: '1px solid var(--danger-500)',
                    borderRadius: '0.75rem',
                    padding: '1rem 1.25rem',
                    marginBottom: '1.25rem',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--danger-700)', fontWeight: 700 }}>
                    <AlertTriangle size={18} />
                    <span>Specialist Consultation Required</span>
                  </div>
                  <p style={{ fontSize: '0.825rem', color: 'var(--text-main)', marginTop: '0.25rem' }}>
                    {result.review_reason || 'Diagnostic confidence is below 70%. Standard treatment recommendation is withheld pending specialist review.'}
                  </p>
                </div>
              ) : (
                <div
                  style={{
                    background: 'var(--primary-50)',
                    border: '1px solid var(--primary-200)',
                    borderRadius: '0.75rem',
                    padding: '0.85rem 1.25rem',
                    marginBottom: '1.25rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.6rem',
                  }}
                >
                  <CheckCircle size={18} color="var(--primary-600)" />
                  <span style={{ fontSize: '0.85rem', color: 'var(--primary-800)', fontWeight: 600 }}>
                    High-confidence match. Verified management options available.
                  </span>
                </div>
              )}

              {/* Action Buttons - Confidence Routed */}
              <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                {(result.needs_expert || result.needs_expert_review) ? (
                  <button
                    className="btn btn-danger"
                    onClick={() => setActiveTab('experts')}
                    style={{ flex: 1, padding: '0.75rem 1rem' }}
                  >
                    <MessageSquareShare size={16} />
                    <span>Open Consultation Ticket with Agronomist</span>
                    <ArrowRight size={16} />
                  </button>
                ) : (
                  <>
                    <button
                      className="btn btn-primary"
                      onClick={() => setActiveTab('recommendations')}
                      style={{ flex: 1 }}
                    >
                      <ShieldCheck size={16} />
                      <span>View Evidence-Ranked Guidance</span>
                      <ArrowRight size={16} />
                    </button>
                    <button
                      className="btn btn-secondary"
                      onClick={() => setActiveTab('marketplace')}
                    >
                      Browse Agri-Inputs
                    </button>
                  </>
                )}
              </div>
            </div>
          ) : (
            <div
              className="glass-card"
              style={{
                padding: '3rem 1.5rem',
                textAlign: 'center',
                color: 'var(--text-muted)',
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Activity size={48} strokeWidth={1.5} style={{ opacity: 0.35, marginBottom: '1rem' }} />
              <h4 style={{ fontSize: '1.1rem', color: 'var(--text-main)', marginBottom: '0.25rem' }}>
                Awaiting Specimen Analysis
              </h4>
              <p style={{ fontSize: '0.85rem', maxWidth: '320px' }}>
                Select an image on the left and click "Run Diagnostic Pipeline" to receive pathogen classification and severity quantification.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
