import React, { useState, useRef } from 'react';
import { useApp } from '../context/AppContext';
import { diagnoseCropImage } from '../api';
import { BBoxCanvas } from '../components/BBoxCanvas';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge, SimulatedBadge } from '../components/Badge';
import { ConfidenceRing } from '../components/ConfidenceRing';
import { Reveal } from '../components/Reveal';
import {
  UploadCloud,
  Camera,
  AlertTriangle,
  CheckCircle,
  Activity,
  ArrowRight,
  ShieldCheck,
  MessageSquareShare,
  Sliders,
  Sparkles,
  Info,
  CheckCircle2,
  RefreshCw
} from 'lucide-react';

/**
 * DiagnosisPage (/diagnose)
 * Restyled in Forest and Sage:
 * - Scaled Anton display heading (clamp)
 * - Dashed Moss upload zone with file drag/drop + mobile camera capture button
 * - Verified sample leaf specimens
 * - PyTorch ResNet-50 real forward pass inference
 * - YOLO lesion localization with prominent Amber "Simulated" badge
 * - ConfidenceRing indicator & animated Top-3 probability bars
 * - Deterministic confidence gating: >= 70% unlocked guidance vs < 70% agronomist escalation
 */
export const DiagnosisPage = () => {
  const { setActiveDiagnosis, setActiveTab, showToast, activeCrop } = useApp();
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [testLowConfidence, setTestLowConfidence] = useState(false);

  const fileInputRef = useRef(null);
  const cameraInputRef = useRef(null);

  // Sample leaf demo images
  const sampleImages = [
    {
      label: 'Early Blight Specimen (Tomato)',
      variant: 'early_blight',
    },
    {
      label: 'Foliar Spotting (Field Leaf)',
      variant: 'foliar_spots',
    },
  ];

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setResult(null);
    }
  };

  const generateSampleLeafFile = (variant) => {
    const canvas = document.createElement('canvas');
    canvas.width = 224;
    canvas.height = 224;
    const ctx = canvas.getContext('2d');

    // Botanical background
    const grad = ctx.createRadialGradient(112, 112, 20, 112, 112, 120);
    grad.addColorStop(0, '#52b788');
    grad.addColorStop(1, '#1b4332');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 224, 224);

    // Leaf outline
    ctx.beginPath();
    ctx.moveTo(112, 20);
    ctx.bezierCurveTo(210, 60, 195, 170, 112, 210);
    ctx.bezierCurveTo(29, 170, 14, 60, 112, 20);
    ctx.fillStyle = '#2d6a4f';
    ctx.fill();
    ctx.strokeStyle = '#74c69d';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Leaf main vein
    ctx.beginPath();
    ctx.moveTo(112, 25);
    ctx.quadraticCurveTo(114, 110, 112, 205);
    ctx.strokeStyle = 'rgba(233, 237, 201, 0.6)';
    ctx.lineWidth = 2.5;
    ctx.stroke();

    // Necrotic lesion spots (concentric rings for Early Blight)
    if (variant === 'early_blight') {
      ctx.beginPath();
      ctx.arc(95, 85, 24, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(181, 83, 47, 0.4)';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(95, 85, 16, 0, Math.PI * 2);
      ctx.fillStyle = '#4a2810';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(95, 85, 8, 0, Math.PI * 2);
      ctx.fillStyle = '#2b1405';
      ctx.fill();

      // Second lesion
      ctx.beginPath();
      ctx.arc(135, 135, 18, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(181, 83, 47, 0.4)';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(135, 135, 11, 0, Math.PI * 2);
      ctx.fillStyle = '#4a2810';
      ctx.fill();
    } else {
      // General foliar spots
      ctx.beginPath();
      ctx.arc(80, 115, 14, 0, Math.PI * 2);
      ctx.fillStyle = '#3a1f0d';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(130, 80, 16, 0, Math.PI * 2);
      ctx.fillStyle = '#3a1f0d';
      ctx.fill();
    }

    return new Promise((resolve) => {
      canvas.toBlob((blob) => {
        resolve(new File([blob], `${variant}_specimen.jpg`, { type: 'image/jpeg' }));
      }, 'image/jpeg', 0.95);
    });
  };

  const handleSampleClick = async (variant, label) => {
    try {
      setLoading(true);
      const file = await generateSampleLeafFile(variant);
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setResult(null);
      showToast(`Loaded ${label}`);
    } catch (err) {
      showToast('Could not generate sample leaf specimen.', 'error');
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
    <div className="page-container">
      {/* 1. Page Header */}
      <Reveal>
        <div style={{ marginBottom: '3rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Module 01 & 02</span>
            <span className="label-tracked">DEEP LEARNING FOLIAR DIAGNOSTICS</span>
          </div>
          <h1 className="text-page-title" style={{ marginBottom: '0.75rem' }}>
            AI Crop Disease Diagnosis
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '840px', lineHeight: 1.6 }}>
            Dual-stage PyTorch ResNet-50 pathogen classification paired with spatial lesion localization. Backed by deterministic confidence gating for risk-free agronomic decision support.
          </p>
        </div>
      </Reveal>

      {/* 2. Main Two-Column Layout */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
          gap: '2.5rem',
          alignItems: 'start',
          marginBottom: '5rem',
        }}
      >
        {/* Left Column: Uploader Card */}
        <Reveal delay={0.05}>
          <Card surface="white" style={{ padding: 'clamp(1.75rem, 4vw, 2.5rem)' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem' }}>
              <div>
                <span className="label-tracked">SPECIMEN INPUT</span>
                <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)', marginTop: '0.2rem' }}>
                  Upload Leaf Photo
                </h3>
              </div>
              <span className="badge-fs badge-sage">RGB 224×224 Tensor</span>
            </div>

            {/* Hidden Inputs */}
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

            {/* Dashed Moss Upload Drop Area */}
            <div
              onClick={() => fileInputRef.current?.click()}
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                border: '2.5px dashed var(--color-moss)',
                borderRadius: '1.75rem',
                padding: '2.5rem 1.5rem',
                cursor: 'pointer',
                backgroundColor: previewUrl ? '#ffffff' : 'rgba(254, 250, 224, 0.4)',
                transition: 'all var(--transition-fast)',
                textAlign: 'center',
                marginBottom: '1.25rem',
              }}
            >
              {previewUrl ? (
                <div>
                  <img
                    src={previewUrl}
                    alt="Specimen Preview"
                    style={{
                      maxHeight: '260px',
                      maxWidth: '100%',
                      borderRadius: '1.25rem',
                      objectFit: 'cover',
                      margin: '0 auto 0.75rem',
                      boxShadow: 'var(--shadow-md)',
                    }}
                  />
                  <div style={{ fontSize: '0.85rem', color: 'var(--color-moss)', fontWeight: 600 }}>
                    Click to choose a different photo
                  </div>
                </div>
              ) : (
                <div>
                  <div
                    style={{
                      width: '64px',
                      height: '64px',
                      borderRadius: '50%',
                      backgroundColor: 'rgba(163, 177, 138, 0.25)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      margin: '0 auto 1rem',
                      color: 'var(--color-forest)',
                    }}
                  >
                    <UploadCloud size={32} />
                  </div>
                  <div style={{ fontWeight: 800, fontSize: '1.05rem', color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                    Click or drag foliar leaf photograph
                  </div>
                  <div style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>
                    High-res JPEG, PNG, WebP (Field macro shots recommended)
                  </div>
                </div>
              )}
            </div>

            {/* Camera Capture + File Upload Quick Buttons */}
            <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.75rem' }}>
              <Button
                variant="secondary"
                size="sm"
                onClick={() => cameraInputRef.current?.click()}
                style={{ flex: 1, justifyContent: 'center' }}
              >
                <Camera size={16} />
                <span>Camera Capture</span>
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => fileInputRef.current?.click()}
                style={{ flex: 1, justifyContent: 'center' }}
              >
                <UploadCloud size={16} />
                <span>Browse Files</span>
              </Button>
            </div>

            {/* Quick Sample Selector */}
            <div style={{ marginBottom: '1.75rem' }}>
              <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.5rem' }}>
                Or Test With Verified Samples:
              </div>
              <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
                {sampleImages.map((s, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => handleSampleClick(s.variant, s.label)}
                    disabled={loading}
                    style={{
                      backgroundColor: 'rgba(233, 237, 201, 0.45)',
                      color: 'var(--color-forest)',
                      border: '1px solid rgba(163, 177, 138, 0.35)',
                      borderRadius: 'var(--radius-pill)',
                      padding: '0.4rem 0.85rem',
                      fontSize: '0.8rem',
                      fontWeight: 600,
                      cursor: 'pointer',
                      transition: 'background var(--transition-fast)',
                    }}
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Low Confidence Simulation Toggle (Triage test) */}
            <div
              style={{
                padding: '1rem 1.25rem',
                borderRadius: '1.25rem',
                backgroundColor: testLowConfidence ? 'rgba(201, 138, 27, 0.12)' : 'rgba(233, 237, 201, 0.25)',
                border: testLowConfidence ? '1.5px solid var(--color-amber)' : '1px solid rgba(163, 177, 138, 0.3)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: '1.75rem',
              }}
            >
              <div>
                <div style={{ fontSize: '0.875rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                  Simulate Low-Confidence (&lt;70%)
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  Tests automatic fallback gate & agronomist ticket generation
                </div>
              </div>
              <input
                type="checkbox"
                checked={testLowConfidence}
                onChange={(e) => setTestLowConfidence(e.target.checked)}
                style={{ width: '20px', height: '20px', cursor: 'pointer', accentColor: 'var(--color-forest)' }}
              />
            </div>

            {/* Run Button */}
            <Button
              variant="primary"
              size="lg"
              onClick={handleRunDiagnosis}
              disabled={loading || !selectedFile}
              style={{ width: '100%', justifyContent: 'center' }}
            >
              {loading ? (
                <>
                  <RefreshCw size={18} className="animate-spin" />
                  <span>Forward Passing PyTorch Tensor...</span>
                </>
              ) : (
                <>
                  <Sparkles size={18} />
                  <span>Execute ResNet-50 Diagnosis</span>
                </>
              )}
            </Button>
          </Card>
        </Reveal>

        {/* Right Column: Diagnostic Results Card */}
        <Reveal delay={0.1}>
          <div>
            {result ? (
              <Card surface="white" style={{ padding: 'clamp(1.75rem, 4vw, 2.5rem)' }}>
                {/* Header with Status Badges */}
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    flexWrap: 'wrap',
                    gap: '1rem',
                    marginBottom: '1.5rem',
                    borderBottom: '1px solid rgba(163, 177, 138, 0.25)',
                    paddingBottom: '1rem',
                  }}
                >
                  <div>
                    <span className="label-tracked">INFERENCE COMPLETED</span>
                    <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                      Diagnostic Assessment
                    </h3>
                  </div>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <ConfidenceRing
                      score={result.detection.confidence}
                      size={58}
                      strokeWidth={5}
                    />
                  </div>
                </div>

                {/* Primary Diagnosis Callout */}
                <div
                  style={{
                    backgroundColor: 'rgba(254, 250, 224, 0.55)',
                    borderRadius: '1.5rem',
                    padding: '1.5rem',
                    border: '1px solid rgba(204, 213, 174, 0.6)',
                    marginBottom: '1.75rem',
                  }}
                >
                  <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.35rem' }}>
                    Classified Pathogen Condition
                  </div>
                  <div
                    style={{
                      fontFamily: 'var(--font-display)',
                      fontSize: 'clamp(1.8rem, 3.5vw, 2.5rem)',
                      color: 'var(--color-forest)',
                      textTransform: 'uppercase',
                      lineHeight: 1,
                      letterSpacing: '-0.02em',
                      marginBottom: '0.5rem',
                    }}
                  >
                    {result.detection.disease_name}
                  </div>
                  <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                    Host Crop: <strong style={{ color: 'var(--color-forest)' }}>{result.detection.crop_name}</strong> • Lesion Spread:{' '}
                    <strong style={{ color: 'var(--color-forest)' }}>{result.detection.severity_percentage}%</strong> ({result.detection.severity_level})
                  </div>
                </div>

                {/* Top-3 Candidates Probability Bars */}
                {result.detection.top3 && result.detection.top3.length > 0 && (
                  <div style={{ marginBottom: '2rem' }}>
                    <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.75rem' }}>
                      Top-3 Softmax Probability Distribution
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                      {result.detection.top3.map((item, idx) => {
                        const pct = (item.confidence * 100).toFixed(1);
                        const isPrimary = idx === 0;
                        return (
                          <div key={idx}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.875rem', marginBottom: '0.25rem' }}>
                              <span style={{ fontWeight: isPrimary ? 700 : 500, color: 'var(--color-forest)' }}>
                                {idx + 1}. {item.label.replace(/___|_/g, ' ')}
                              </span>
                              <span style={{ fontWeight: 800, color: isPrimary ? 'var(--color-forest)' : 'var(--text-muted)' }}>
                                {pct}%
                              </span>
                            </div>
                            {/* Horizontal Progress Bar */}
                            <div
                              style={{
                                width: '100%',
                                height: '8px',
                                backgroundColor: 'rgba(163, 177, 138, 0.25)',
                                borderRadius: '4px',
                                overflow: 'hidden',
                              }}
                            >
                              <div
                                style={{
                                  width: `${pct}%`,
                                  height: '100%',
                                  backgroundColor: isPrimary ? 'var(--color-forest)' : 'var(--color-moss)',
                                  borderRadius: '4px',
                                  transition: 'width 0.6s cubic-bezier(0.16, 1, 0.3, 1)',
                                }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                {/* YOLO Lesion Localization Overlay (FLAGGED AS SIMULATED PER AUDIT) */}
                <div style={{ marginBottom: '2rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.65rem' }}>
                    <span className="label-tracked" style={{ fontSize: '0.68rem' }}>
                      Lesion Localization ({result.detection.bounding_boxes.length} clusters)
                    </span>
                    <SimulatedBadge label="Simulated YOLO Coordinates" />
                  </div>
                  <div
                    style={{
                      borderRadius: '1.25rem',
                      overflow: 'hidden',
                      border: '1px solid rgba(163, 177, 138, 0.3)',
                      backgroundColor: 'rgba(0,0,0,0.02)',
                    }}
                  >
                    <BBoxCanvas imageUrl={previewUrl} boundingBoxes={result.detection.bounding_boxes} />
                  </div>
                </div>

                {/* Confidence Gating Protocol Banner */}
                {(result.needs_expert || result.needs_expert_review) ? (
                  <div
                    style={{
                      backgroundColor: 'rgba(201, 138, 27, 0.12)',
                      border: '1.5px solid var(--color-amber)',
                      borderRadius: '1.25rem',
                      padding: '1.25rem 1.5rem',
                      marginBottom: '1.75rem',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#92400e', fontWeight: 800, marginBottom: '0.35rem' }}>
                      <AlertTriangle size={20} />
                      <span>Low Confidence Gate (&lt; 70%) — Specialist Review Required</span>
                    </div>
                    <p style={{ fontSize: '0.875rem', color: '#78350f', lineHeight: 1.55 }}>
                      {result.review_reason || 'Diagnostic confidence is below safe operational threshold (70%). Chemical treatment protocols are withheld to protect crop health. Please escalate to a qualified agronomist.'}
                    </p>
                  </div>
                ) : (
                  <div
                    style={{
                      backgroundColor: 'rgba(1, 71, 46, 0.08)',
                      border: '1px solid rgba(1, 71, 46, 0.25)',
                      borderRadius: '1.25rem',
                      padding: '1.15rem 1.5rem',
                      marginBottom: '1.75rem',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.75rem',
                    }}
                  >
                    <CheckCircle2 size={20} color="var(--color-forest)" style={{ flexShrink: 0 }} />
                    <span style={{ fontSize: '0.875rem', color: 'var(--color-forest)', fontWeight: 600, lineHeight: 1.5 }}>
                      High-confidence classification (&ge; 70%). Evidence-ranked biological, organic, and conventional guidance unlocked.
                    </span>
                  </div>
                )}

                {/* Gated Action CTA Buttons */}
                <div style={{ display: 'flex', gap: '0.85rem', flexWrap: 'wrap' }}>
                  {(result.needs_expert || result.needs_expert_review) ? (
                    <Button
                      variant="danger"
                      size="lg"
                      onClick={() => setActiveTab('experts')}
                      style={{ width: '100%', justifyContent: 'center' }}
                    >
                      <MessageSquareShare size={18} />
                      <span>Open Consultation Ticket with Agronomist</span>
                      <ArrowRight size={18} />
                    </Button>
                  ) : (
                    <>
                      <Button
                        variant="primary"
                        size="md"
                        onClick={() => setActiveTab('recommendations')}
                        style={{ flex: 1, justifyContent: 'center' }}
                      >
                        <ShieldCheck size={18} />
                        <span>View Evidence Guidance</span>
                        <ArrowRight size={16} />
                      </Button>
                      <Button
                        variant="secondary"
                        size="md"
                        onClick={() => setActiveTab('marketplace')}
                      >
                        Browse Agri-Inputs
                      </Button>
                    </>
                  )}
                </div>
              </Card>
            ) : (
              /* Awaiting Specimen Placeholder Card */
              <Card
                surface="white"
                style={{
                  padding: '4rem 2rem',
                  textAlign: 'center',
                  minHeight: '440px',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <div
                  style={{
                    width: '72px',
                    height: '72px',
                    borderRadius: '50%',
                    backgroundColor: 'rgba(233, 237, 201, 0.5)',
                    color: 'var(--color-moss)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    marginBottom: '1.25rem',
                  }}
                >
                  <Activity size={36} />
                </div>
                <h4 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.5rem' }}>
                  Awaiting Specimen Analysis
                </h4>
                <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', maxWidth: '360px', lineHeight: 1.6 }}>
                  Select or capture a leaf photo on the left, then click "Execute ResNet-50 Diagnosis" to evaluate pathogen classification and foliar lesion spread.
                </p>
              </Card>
            )}
          </div>
        </Reveal>
      </div>
    </div>
  );
};
