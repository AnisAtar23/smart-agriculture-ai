import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge, SimulatedBadge } from '../components/Badge';
import { Reveal } from '../components/Reveal';
import {
  Cpu,
  Layers,
  CloudRain,
  BookOpen,
  ShoppingBag,
  ArrowRight,
  ShieldCheck,
  AlertCircle,
  CheckCircle2,
  GitBranch,
  Activity,
  FileText,
  UserCheck
} from 'lucide-react';

/**
 * ModulesPage (/modules)
 * Technical breakdown of the 5 core modules:
 * 01: Deep CNN Pathogen Classification (Real PyTorch ResNet50)
 * 02: Lesion Localization & Severity Estimation (Simulated YOLO)
 * 03: Meteorological Outbreak Risk Engine (Simulated XGBoost + NASA POWER)
 * 04: Evidence-Ranked Agronomic Guidance Engine (ICAR / CIBRC)
 * 05: Localized Agri-Input Marketplace & RFQ Network
 * Includes interactive Architecture Data Pipeline and Confidence Gating Matrix.
 */
export const ModulesPage = () => {
  const { setActiveTab } = useApp();
  const [activePipelineStep, setActivePipelineStep] = useState(0);

  const modules = [
    {
      num: '01',
      title: 'Deep CNN Pathogen Classification',
      technique: 'PyTorch ResNet-50',
      isReal: true,
      tagline: 'Deep residual image feature extraction with softmax multi-class probability scoring',
      inputs: ['RGB Foliar Leaf Image (224×224 pixels)', 'Normalized PyTorch Tensor (ImageNet mean/std)'],
      outputs: ['Primary Disease Classification', 'Softmax Probability Confidence (%)', 'Top-3 Candidate Pathogen Distribution'],
      route: 'diagnosis',
      buttonText: 'Open Classifier',
      icon: <Cpu size={26} color="var(--color-forest)" />,
      accentColor: 'var(--color-forest)',
    },
    {
      num: '02',
      title: 'Lesion Localization & Severity',
      technique: 'YOLOv8 Ultralytics (Pending Dataset)',
      isReal: false,
      tagline: 'Spatial necrotic lesion bounding box regression and foliar surface infection percentage',
      inputs: ['Raw High-Resolution Leaf Photo', 'Foliar Boundary Mask'],
      outputs: ['Normalized [x, y, w, h] Bounding Boxes', 'Lesion Count & Cluster Coordinates', 'Necrotic Tissue Severity Score (%)'],
      route: 'diagnosis',
      buttonText: 'Inspect Localization',
      icon: <Layers size={26} color="var(--color-forest)" />,
      accentColor: 'var(--color-amber)',
    },
    {
      num: '03',
      title: 'Meteorological Risk Forecaster',
      technique: 'XGBoost + NASA POWER Telemetry',
      isReal: false,
      tagline: 'Satellite climate feed ingestion to predict 7-day pathogen proliferation probability',
      inputs: ['GPS Geolocation (Lat/Lon)', 'Crop Phenological Growth Stage', '7-Day Ambient Temp, RH & Leaf Wetness'],
      outputs: ['7-Day Outbreak Probability (0–100%)', 'Risk Classification (Low / Moderate / High)', 'SHAP Climatic Factor Contributions'],
      route: 'risk',
      buttonText: 'View Risk Dashboard',
      icon: <CloudRain size={26} color="var(--color-forest)" />,
      accentColor: 'var(--color-amber)',
    },
    {
      num: '04',
      title: 'Evidence-Ranked Guidance Engine',
      technique: 'CIBRC / ICAR Agronomic Matrix',
      isReal: true,
      tagline: 'Scientific triage categorizing treatments across Organic, Biological, and Conventional tiers',
      inputs: ['Confirmed Disease Diagnosis ID', 'Foliar Spread Severity Band', 'Crop Variety & Pre-Harvest Interval (PHI)'],
      outputs: ['Graded Treatment Protocols (Class A/B/C)', 'Active Chemical Ingredients & Safe Dosages', 'Application Safety Cautions & Withholding Periods'],
      route: 'recommendations',
      buttonText: 'Consult Guidance',
      icon: <BookOpen size={26} color="var(--color-forest)" />,
      accentColor: 'var(--color-moss)',
    },
    {
      num: '05',
      title: 'Localized Agri-Input Marketplace',
      technique: 'Multi-Vendor RFQ & Proximity Engine',
      isReal: true,
      tagline: 'Direct bridge connecting validated prescriptions to verified local agro-chemical dealers',
      inputs: ['Recommended Product Formulation', 'Farmer Radius / District Geolocation', 'Quantity Requirements'],
      outputs: ['Verified Dealer Price Quotes', 'Inventory Availability Status', 'Non-Transactional Request for Quote (RFQ) Payload'],
      route: 'marketplace',
      buttonText: 'Explore Marketplace',
      icon: <ShoppingBag size={26} color="var(--color-forest)" />,
      accentColor: 'var(--color-forest)',
    },
  ];

  const pipelineSteps = [
    {
      step: '01',
      name: 'Leaf Photo Acquisition',
      desc: 'Farmer captures or uploads a leaf macro photograph via mobile browser camera.',
      actor: 'Farmer UI',
    },
    {
      step: '02',
      name: 'ResNet50 Inference',
      desc: 'Real PyTorch backend executes forward pass; generates Top-3 probability vectors.',
      actor: 'CNN Core (Real)',
    },
    {
      step: '03',
      name: 'Spatial Localization',
      desc: 'Extracts simulated necrotic bounding boxes & computes foliar infection severity.',
      actor: 'YOLO Detector (Simulated)',
    },
    {
      step: '04',
      name: 'NASA Microclimate Fusion',
      desc: 'Correlates satellite humidity and temperature to estimate 7-day disease risk.',
      actor: 'Risk Engine (Simulated)',
    },
    {
      step: '05',
      name: 'Confidence Gating Matrix',
      desc: 'Scores model certainty: passes verified recipes if >= 70%, or escalates to agronomist if < 70%.',
      actor: 'Triage Gatekeeper',
    },
    {
      step: '06',
      name: 'Actionable Delivery',
      desc: 'Emits CIBRC guidance, enables local dealer RFQ, or opens human expert ticket.',
      actor: 'Marketplace & Expert UI',
    },
  ];

  return (
    <div className="page-container">
      {/* 1. Header Banner */}
      <Reveal>
        <div style={{ marginBottom: '3.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">System Architecture</span>
            <span className="label-tracked">END-TO-END AGRO-AI PIPELINE</span>
          </div>
          <h1 className="text-page-title" style={{ marginBottom: '1rem' }}>
            Core Modules
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '840px', lineHeight: 1.6 }}>
            Explore the five specialized engineering sub-systems powering AgriVision AI. Each module fulfills a defined academic objective, transitioning from raw sensor telemetry to verified field intervention.
          </p>
        </div>
      </Reveal>

      {/* 2. Interactive Pipeline Architecture Visualization */}
      <Reveal delay={0.1}>
        <Card
          surface="olive"
          style={{
            padding: 'clamp(2rem, 5vw, 3.5rem)',
            marginBottom: '4.5rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
            <div>
              <div className="label-tracked">Data Flow Execution Architecture</div>
              <h2
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: 'clamp(1.8rem, 3.5vw, 2.6rem)',
                  textTransform: 'uppercase',
                  lineHeight: 1.1,
                  marginTop: '0.25rem',
                }}
              >
                Inference to Intervention Pipeline
              </h2>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span className="badge-fs badge-forest">6 Pipeline Stages</span>
            </div>
          </div>

          <p style={{ fontSize: '1.025rem', color: 'var(--text-primary)', lineHeight: 1.6, marginBottom: '2rem' }}>
            Click any processing stage below to inspect the data contract and algorithmic transformation occurring between the client, the deep learning runtime, and the decision support layer:
          </p>

          {/* Flow Stepper Buttons */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
              gap: '0.75rem',
              marginBottom: '2rem',
            }}
          >
            {pipelineSteps.map((s, idx) => {
              const isSelected = activePipelineStep === idx;
              return (
                <button
                  key={s.step}
                  type="button"
                  onClick={() => setActivePipelineStep(idx)}
                  style={{
                    backgroundColor: isSelected ? 'var(--color-forest)' : 'rgba(255, 255, 255, 0.75)',
                    color: isSelected ? 'var(--color-cream)' : 'var(--color-forest)',
                    border: isSelected ? '1px solid var(--color-forest)' : '1px solid rgba(1, 71, 46, 0.2)',
                    borderRadius: '1.25rem',
                    padding: '1rem 0.75rem',
                    textAlign: 'left',
                    cursor: 'pointer',
                    transition: 'all var(--transition-fast)',
                    boxShadow: isSelected ? 'var(--shadow-md)' : 'none',
                  }}
                >
                  <div
                    style={{
                      fontFamily: 'var(--font-display)',
                      fontSize: '1.25rem',
                      lineHeight: 1,
                      marginBottom: '0.35rem',
                      color: isSelected ? 'var(--color-sage)' : 'var(--color-moss)',
                    }}
                  >
                    {s.step}
                  </div>
                  <div style={{ fontSize: '0.825rem', fontWeight: 700, lineHeight: 1.25 }}>
                    {s.name}
                  </div>
                </button>
              );
            })}
          </div>

          {/* Stage Details Callout */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '1.75rem',
              padding: '1.75rem 2rem',
              border: '1px solid rgba(1, 71, 46, 0.15)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '1.5rem',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.4rem' }}>
                <span className="label-tracked">ACTIVE STAGE {pipelineSteps[activePipelineStep].step}</span>
                <span style={{ fontSize: '0.75rem', padding: '0.2rem 0.6rem', borderRadius: 'var(--radius-pill)', backgroundColor: 'var(--color-sage)', color: 'var(--color-forest)', fontWeight: 700 }}>
                  {pipelineSteps[activePipelineStep].actor}
                </span>
              </div>
              <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.5rem' }}>
                {pipelineSteps[activePipelineStep].name}
              </h3>
              <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', maxWidth: '680px', lineHeight: 1.55 }}>
                {pipelineSteps[activePipelineStep].desc}
              </p>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Button
                variant="secondary"
                size="sm"
                onClick={() => setActivePipelineStep((prev) => (prev > 0 ? prev - 1 : pipelineSteps.length - 1))}
              >
                Previous
              </Button>
              <Button
                variant="primary"
                size="sm"
                onClick={() => setActivePipelineStep((prev) => (prev < pipelineSteps.length - 1 ? prev + 1 : 0))}
              >
                Next Stage
              </Button>
            </div>
          </div>
        </Card>
      </Reveal>

      {/* 3. The 5 Technical Modules Breakdown */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ marginBottom: '2.5rem' }}>
          <span className="label-tracked">Technical Specifications</span>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(2rem, 4.5vw, 3.4rem)',
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              lineHeight: 1,
              marginTop: '0.35rem',
            }}
          >
            Modules 01 Through 05
          </h2>
          <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            Comprehensive I/O data contracts, model topologies, and functional interface shortcuts.
          </p>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          {modules.map((m) => (
            <Card
              key={m.num}
              surface="white"
              style={{
                padding: 'clamp(1.75rem, 4vw, 2.75rem)',
                border: !m.isReal ? '1.5px solid #f59e0b' : '1px solid rgba(163, 177, 138, 0.3)',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  alignItems: 'flex-start',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '1.25rem',
                  marginBottom: '1.5rem',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'flex-start', gap: '1.25rem' }}>
                  <span
                    style={{
                      fontFamily: 'var(--font-display)',
                      fontSize: 'clamp(2.5rem, 5vw, 3.5rem)',
                      color: 'var(--color-moss)',
                      lineHeight: 0.9,
                    }}
                  >
                    {m.num}
                  </span>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.35rem', flexWrap: 'wrap' }}>
                      <span className="badge-fs badge-sage">{m.technique}</span>
                      {m.isReal ? (
                        <span className="badge-fs badge-forest">Real Trained Model</span>
                      ) : (
                        <SimulatedBadge label="Simulation Prototype" />
                      )}
                    </div>
                    <h3 style={{ fontSize: 'clamp(1.25rem, 2.5vw, 1.7rem)', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                      {m.title}
                    </h3>
                    <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', maxWidth: '650px', lineHeight: 1.5 }}>
                      {m.tagline}
                    </p>
                  </div>
                </div>

                <Button
                  variant={m.isReal ? 'primary' : 'outline'}
                  size="md"
                  onClick={() => setActiveTab(m.route)}
                >
                  <span>{m.buttonText}</span>
                  <ArrowRight size={16} />
                </Button>
              </div>

              {/* Technical Specifications Grid (Inputs vs Outputs) */}
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                  gap: '1.5rem',
                  marginTop: '1.5rem',
                  paddingTop: '1.5rem',
                  borderTop: '1px solid rgba(163, 177, 138, 0.25)',
                }}
              >
                {/* Inputs Column */}
                <div
                  style={{
                    backgroundColor: 'rgba(254, 250, 224, 0.5)',
                    padding: '1.25rem 1.5rem',
                    borderRadius: '1.25rem',
                    border: '1px solid rgba(204, 213, 174, 0.5)',
                  }}
                >
                  <div className="label-tracked" style={{ fontSize: '0.7rem', marginBottom: '0.75rem', color: 'var(--color-forest)' }}>
                    Module Inputs & Data Payload
                  </div>
                  <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    {m.inputs.map((inp, idx) => (
                      <li key={idx} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', color: 'var(--text-primary)' }}>
                        <span style={{ width: '6px', height: '6px', borderRadius: '50%', backgroundColor: 'var(--color-forest)', flexShrink: 0 }} />
                        <span>{inp}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Outputs Column */}
                <div
                  style={{
                    backgroundColor: 'rgba(233, 237, 201, 0.35)',
                    padding: '1.25rem 1.5rem',
                    borderRadius: '1.25rem',
                    border: '1px solid rgba(204, 213, 174, 0.5)',
                  }}
                >
                  <div className="label-tracked" style={{ fontSize: '0.7rem', marginBottom: '0.75rem', color: 'var(--color-forest)' }}>
                    Module Outputs & Action Triggers
                  </div>
                  <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    {m.outputs.map((out, idx) => (
                      <li key={idx} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', color: 'var(--text-primary)' }}>
                        <CheckCircle2 size={14} color="var(--color-forest)" style={{ flexShrink: 0 }} />
                        <span>{out}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </section>

      {/* 4. Confidence & Evidence Gating Deep Dive */}
      <Reveal delay={0.15}>
        <Card
          surface="forest"
          style={{
            padding: 'clamp(2rem, 5vw, 3.5rem)',
            marginBottom: '4rem',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          <div style={{ maxWidth: '820px' }}>
            <span className="label-tracked-light" style={{ display: 'block', marginBottom: '0.75rem' }}>
              Safety & Verification Architecture
            </span>
            <h2
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: 'clamp(2rem, 4vw, 3rem)',
                color: '#ffffff',
                textTransform: 'uppercase',
                letterSpacing: '-0.02em',
                lineHeight: 1.1,
                marginBottom: '1.25rem',
              }}
            >
              The Confidence-Gating Safety Protocol
            </h2>
            <p style={{ fontSize: '1.05rem', color: 'var(--color-cream)', lineHeight: 1.7, marginBottom: '2rem', opacity: 0.95 }}>
              Standard vision models frequently make dangerous over-confident predictions on out-of-distribution or noisy field images. To safeguard farmers against catastrophic incorrect pesticide applications, AgriVision enforces a deterministic dual-channel decision gate:
            </p>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                gap: '1.5rem',
              }}
            >
              {/* Confident Pass-through */}
              <div
                style={{
                  backgroundColor: 'rgba(255, 255, 255, 0.08)',
                  padding: '1.75rem',
                  borderRadius: '1.5rem',
                  border: '1px solid rgba(204, 213, 174, 0.3)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-sage)', fontWeight: 800, marginBottom: '0.75rem', fontSize: '1.1rem' }}>
                  <ShieldCheck size={20} />
                  <span>Confidence {'>='} 70% (Verified Path)</span>
                </div>
                <p style={{ fontSize: '0.9rem', color: 'var(--color-cream)', lineHeight: 1.6, opacity: 0.9 }}>
                  When the ResNet50 softmax score satisfies or exceeds 70%, the system unlocks verified biological, organic, and chemical management regimens and automatically correlates registered input products in the local dealer marketplace.
                </p>
              </div>

              {/* Escalation Trigger */}
              <div
                style={{
                  backgroundColor: 'rgba(201, 138, 27, 0.15)',
                  padding: '1.75rem',
                  borderRadius: '1.5rem',
                  border: '1px solid rgba(201, 138, 27, 0.45)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-amber)', fontWeight: 800, marginBottom: '0.75rem', fontSize: '1.1rem' }}>
                  <AlertCircle size={20} />
                  <span>Confidence {'<'} 70% (Escalation Gate)</span>
                </div>
                <p style={{ fontSize: '0.9rem', color: 'var(--color-cream)', lineHeight: 1.6, opacity: 0.9 }}>
                  Ambiguous predictions below 70% automatically withhold unverified chemical sprays. A visible cautionary warning is presented, and a single-click triage ticket is prepared to connect the farmer directly with an agronomist or extension scientist.
                </p>
              </div>
            </div>
          </div>
        </Card>
      </Reveal>
    </div>
  );
};
