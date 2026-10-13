import React from 'react';
import { useApp } from '../context/AppContext';
import { Card } from '../components/Card';
import { Badge, SimulatedBadge } from '../components/Badge';
import { Reveal } from '../components/Reveal';
import {
  Users,
  Award,
  CheckCircle,
  AlertTriangle,
  GraduationCap,
  Layers,
  Database,
  Cpu,
  ArrowRight,
} from 'lucide-react';

/**
 * About Page (/about)
 * - Project overview & problem statement
 * - 6 Academic Objectives
 * - Real team members & Guide (No invented bios or roles)
 * - Tech stack & Data sources
 * - Current Limitations Card (stating real CNN vs simulated YOLO/XGBoost)
 */
export const AboutPage = () => {
  const { setActiveTab } = useApp();

  const objectives = [
    {
      num: '01',
      title: 'Deep CNN Pathogen Classification',
      desc: 'Train and deploy deep residual neural networks (ResNet50) for robust multi-class plant disease classification across multiple commercial crops.',
    },
    {
      num: '02',
      title: 'Infected-Region Localization & Severity',
      desc: 'Localize foliar lesions using bounding box coordinates and quantify percentage necrotic tissue spread across leaf surfaces.',
    },
    {
      num: '03',
      title: 'Meteorological Outbreak Risk Modeling',
      desc: 'Ingest satellite weather telemetry (NASA POWER) to project 7-day disease propagation probabilities using gradient-boosted decision trees (XGBoost).',
    },
    {
      num: '04',
      title: 'Evidence-Ranked Agronomic Guidance',
      desc: 'Provide scientifically graded treatment recommendations (biological, organic, conventional chemical) backed by CIBRC and field trial efficacy.',
    },
    {
      num: '05',
      title: 'Localized Agri-Input Marketplace',
      desc: 'Bridge validated recommendations directly to local agricultural dealers for fair multi-seller price discovery and request-for-quote orders.',
    },
    {
      num: '06',
      title: 'Automated Agronomist Escalation',
      desc: 'Enforce confidence gating (<70%) that automatically withholds unverified treatments and redirects farmers to human plant pathology specialists.',
    },
  ];

  const teamMembers = [
    { name: 'Narendra Maroti Harale', role: 'Undergraduate Researcher', initial: 'NH' },
    { name: 'Samarth Kishor Kore', role: 'Undergraduate Researcher', initial: 'SK' },
    { name: 'Anis Jabbar Atar', role: 'Undergraduate Researcher', initial: 'AA' },
    { name: 'Jay Dattatray Jagtap', role: 'Undergraduate Researcher', initial: 'JJ' },
    { name: 'Om Manohar Kevate', role: 'Undergraduate Researcher', initial: 'OK' },
  ];

  const techStack = [
    { category: 'Client Application', tech: 'React 19, Vite 8, Vanilla CSS Design System, Axios, Lucide' },
    { category: 'Backend REST API', tech: 'FastAPI, Uvicorn, Python 3.11, Pydantic V2' },
    { category: 'Deep Learning & ML', tech: 'PyTorch 2.6 (CUDA RTX 2050), torchvision, ResNet50, Scikit-learn, XGBoost' },
    { category: 'Database & ORM', tech: 'SQLAlchemy ORM, SQLite / MySQL Server' },
    { category: 'Environmental Feeds', tech: 'NASA POWER Satellite API, OpenWeatherMap API Proxy' },
  ];

  const dataSources = [
    { name: 'PlantVillage Dataset', desc: '54,306 laboratory images across 14 crops and 26 disease categories.' },
    { name: 'PlantDoc In-the-Wild Dataset', desc: 'Real-world field images capturing multi-leaf complex background frames.' },
    { name: 'ICAR & CIBRC Agronomic Trials', desc: 'National regulatory guidelines for registered crop-protection inputs.' },
  ];

  return (
    <div className="page-container">
      {/* 1. Header Banner */}
      <Reveal>
        <div style={{ marginBottom: '3.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Institutional Overview</span>
            <span className="label-tracked">FINAL-YEAR CAPSTONE PROJECT</span>
          </div>
          <h1 className="text-page-title" style={{ marginBottom: '1rem' }}>
            About The Project
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
            The <strong>Smart Agriculture AI Assistant</strong> is an integrated agronomic decision-support platform designed to bridge the gap between computer vision crop diagnosis and field-level actionable intervention.
          </p>
        </div>
      </Reveal>

      {/* 2. Problem Statement Card */}
      <Reveal delay={0.1}>
        <Card
          surface="olive"
          style={{
            padding: 'clamp(2rem, 5vw, 3.5rem)',
            marginBottom: '4rem',
            position: 'relative',
          }}
        >
          <div className="label-tracked" style={{ marginBottom: '0.75rem' }}>
            Context & Motivation
          </div>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(1.8rem, 3.5vw, 2.8rem)',
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              lineHeight: 1.1,
              marginBottom: '1.5rem',
            }}
          >
            The Problem Statement
          </h2>
          <p style={{ fontSize: '1.05rem', lineHeight: 1.7, color: 'var(--text-primary)', marginBottom: '1.25rem' }}>
            Foliar crop diseases cause an estimated 20% to 40% reduction in global agricultural yields annually. While consumer-grade smartphone classifiers exist, they typically operate as isolated black-box models: they predict a disease label without quantifying lesion spread, without correlating surrounding microclimatic outbreak risk, and without providing verifiable, source-backed management strategies.
          </p>
          <p style={{ fontSize: '1.05rem', lineHeight: 1.7, color: 'var(--text-primary)' }}>
            Furthermore, when computer vision models encounter low-confidence or atypical field symptoms, existing apps either hazard false guesses or fail silently. Our platform directly addresses this through automated confidence thresholding, multi-source evidence ranking, and human specialist escalation.
          </p>
        </Card>
      </Reveal>

      {/* 3. The 6 Objectives */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ marginBottom: '2.5rem' }}>
          <span className="label-tracked">Academic Methodology</span>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(2rem, 4vw, 3.2rem)',
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              lineHeight: 1,
              marginTop: '0.35rem',
            }}
          >
            Project Objectives
          </h2>
        </div>

        <div className="grid-cols-3" style={{ gap: '1.75rem' }}>
          {objectives.map((obj) => (
            <Card
              key={obj.num}
              surface="white"
              style={{
                padding: '2.25rem',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
              }}
            >
              <div>
                <span
                  style={{
                    fontFamily: 'var(--font-display)',
                    fontSize: '2.4rem',
                    color: 'var(--color-moss)',
                    lineHeight: 1,
                    display: 'block',
                    marginBottom: '1rem',
                  }}
                >
                  {obj.num}
                </span>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '0.75rem', color: 'var(--color-forest)' }}>
                  {obj.title}
                </h3>
                <p style={{ fontSize: '0.925rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
                  {obj.desc}
                </p>
              </div>
            </Card>
          ))}
        </div>
      </section>

      {/* 4. CURRENT LIMITATIONS CARD (AUDIT COMPLIANCE) */}
      <Reveal delay={0.15}>
        <Card
          surface="white"
          style={{
            padding: ' clamp(2rem, 4vw, 3rem)',
            marginBottom: '5rem',
            border: '2px solid var(--color-amber)',
            backgroundColor: '#fffdf5',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
            <SimulatedBadge label="SYSTEM AUDIT DISCLOSURE" />
            <span className="label-tracked">ACADEMIC HONESTY & CURRENT LIMITATIONS</span>
          </div>

          <h3 style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1rem' }}>
            Operational Model Maturity & Active Simulations
          </h3>

          <p style={{ fontSize: '0.975rem', lineHeight: 1.65, color: 'var(--text-primary)', marginBottom: '1.25rem' }}>
            In strict compliance with our academic project audit, the following distinctions define what is real versus what is simulated in the current deployment:
          </p>

          <div className="grid-cols-2" style={{ gap: '1.5rem', marginTop: '1.5rem' }}>
            <div
              style={{
                backgroundColor: 'rgba(1, 71, 46, 0.08)',
                padding: '1.5rem',
                borderRadius: '1.5rem',
                border: '1px solid rgba(1, 71, 46, 0.25)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-forest)', fontWeight: 800, marginBottom: '0.5rem' }}>
                <CheckCircle size={18} />
                <span>REAL TRAINED MODULE: CNN CLASSIFIER</span>
              </div>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-primary)', lineHeight: 1.55 }}>
                The PyTorch ResNet50 neural network is fully trained and deployed on our local GPU. Tested on held-out test splits, it performs real-time forward-pass inference on uploaded images with live class probability distribution and Top-3 candidate ranking.
              </p>
            </div>

            <div
              style={{
                backgroundColor: '#fef3c7',
                padding: '1.5rem',
                borderRadius: '1.5rem',
                border: '1px solid #f59e0b',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#92400e', fontWeight: 800, marginBottom: '0.5rem' }}>
                <AlertTriangle size={18} />
                <span>SIMULATED MODULES: YOLO & XGBOOST</span>
              </div>
              <p style={{ fontSize: '0.875rem', color: '#92400e', lineHeight: 1.55 }}>
                YOLO lesion bounding box coordinates and the XGBoost environmental outbreak risk model are currently in simulation mode pending multi-location field telemetry dataset collection. Every simulated output is clearly flagged with <code>is_simulated: true</code> and an Amber badge in the UI.
              </p>
            </div>
          </div>
        </Card>
      </Reveal>

      {/* 5. Team & Academic Guide */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ marginBottom: '2.5rem' }}>
          <span className="label-tracked">Research Personnel</span>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(2rem, 4vw, 3.2rem)',
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              lineHeight: 1,
              marginTop: '0.35rem',
            }}
          >
            Project Team & Guide
          </h2>
          <p style={{ fontSize: '1rem', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            Department of Computer Science and Engineering
          </p>
        </div>

        {/* Project Guide Card */}
        <Card
          surface="forest"
          style={{
            padding: '2.5rem',
            marginBottom: '2.5rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '1.5rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
            <div
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                backgroundColor: 'var(--color-sage)',
                color: 'var(--color-forest)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: 'var(--font-display)',
                fontSize: '1.75rem',
              }}
            >
              AC
            </div>
            <div>
              <span className="label-tracked-light" style={{ display: 'block', marginBottom: '0.2rem' }}>
                Project Guide & Mentor
              </span>
              <h3 style={{ fontSize: '1.6rem', color: '#ffffff', fontWeight: 800 }}>
                Prof. Mrs. Amruta A. Chitari
              </h3>
              <p style={{ fontSize: '0.9rem', color: 'var(--color-sage)', opacity: 0.9 }}>
                Department of Computer Science and Engineering
              </p>
            </div>
          </div>

          <div
            style={{
              backgroundColor: 'rgba(254, 250, 224, 0.1)',
              padding: '0.75rem 1.25rem',
              borderRadius: 'var(--radius-pill)',
              border: '1px solid rgba(254, 250, 224, 0.25)',
              fontSize: '0.8rem',
              color: 'var(--color-cream)',
              fontWeight: 600,
            }}
          >
            Academic Review & Supervision
          </div>
        </Card>

        {/* 5 Student Researchers */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
            gap: '1.5rem',
          }}
        >
          {teamMembers.map((member, idx) => (
            <Card
              key={idx}
              surface="cream"
              style={{
                padding: '2rem 1.5rem',
                textAlign: 'center',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
              }}
            >
              <div
                style={{
                  width: '56px',
                  height: '56px',
                  borderRadius: '50%',
                  backgroundColor: 'var(--color-forest)',
                  color: 'var(--color-cream)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontFamily: 'var(--font-display)',
                  fontSize: '1.3rem',
                  marginBottom: '1rem',
                  boxShadow: 'var(--shadow-sm)',
                }}
              >
                {member.initial}
              </div>
              <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)', marginBottom: '0.3rem', lineHeight: 1.3 }}>
                {member.name}
              </h4>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.1em' }}>
                {member.role}
              </p>
            </Card>
          ))}
        </div>
      </section>

      {/* 6. Technical Stack & Data Sources */}
      <section style={{ marginBottom: '4rem' }}>
        <div className="grid-cols-2" style={{ gap: '2.5rem' }}>
          {/* Tech Stack Table */}
          <Card surface="white" style={{ padding: '2.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1.5rem' }}>
              <Cpu size={22} color="var(--color-forest)" />
              <h3 style={{ fontSize: '1.3rem', fontWeight: 800 }}>Technology Stack</h3>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {techStack.map((item, idx) => (
                <div key={idx} style={{ borderBottom: '1px solid rgba(163, 177, 138, 0.25)', paddingBottom: '0.75rem' }}>
                  <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.2rem' }}>
                    {item.category}
                  </div>
                  <div style={{ fontSize: '0.9rem', color: 'var(--color-forest)', fontWeight: 600 }}>
                    {item.tech}
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Data Sources */}
          <Card surface="white" style={{ padding: '2.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1.5rem' }}>
              <Database size={22} color="var(--color-forest)" />
              <h3 style={{ fontSize: '1.3rem', fontWeight: 800 }}>Dataset & Standards</h3>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {dataSources.map((ds, idx) => (
                <div key={idx} style={{ borderBottom: '1px solid rgba(163, 177, 138, 0.25)', paddingBottom: '0.75rem' }}>
                  <div style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)', marginBottom: '0.25rem' }}>
                    {ds.name}
                  </div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)', lineHeight: 1.5 }}>
                    {ds.desc}
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </section>
    </div>
  );
};
