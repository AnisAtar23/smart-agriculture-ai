import React from 'react';
import { useApp } from '../context/AppContext';
import {
  Sprout,
  Star,
  Target,
  Compass,
  HeartHandshake,
  GraduationCap,
  Users,
  CheckCircle2
} from 'lucide-react';
import aboutFarmerImg from '../assets/about_farmer.jpg';

/**
 * Screen 11: About Page (/about)
 * Matches reference mockup:
 * - Title: About Agri AI
 * - Subtitle: Empowering farmers with AI knowledge and the right tools for sustainable and profitable farming.
 * - Split layout: Farmer with tablet image on left
 * - Right: Stats row (10K+ Farmers, 20+ Crops Types, 95% Satisfaction Rate)
 * - 3 Mission/Vision/Values cards
 * - Research Team details (B.Tech CSE Capstone, Tech Coders)
 */
export const AboutPage = () => {
  const { setActiveTab } = useApp();

  const teamMembers = [
    { name: 'Anis Jabbar Atar', role: 'Team Lead & Full-Stack / ML Integration', email: 'anisatar25@gmail.com' },
    { name: 'Samarth Kishor Kore', role: 'Data Analytics & Model Benchmarking', email: 'koresamarth32@gmail.com' },
    { name: 'Om Manohar Kevate', role: 'UI/UX & Mobile Experience Designer', email: 'omkevate@gmail.com' },
    { name: 'Narendra Maroti Harale', role: 'Frontend Architecture & Components', email: 'narendraharale@gmail.com' },
    { name: 'Jay Dattatray Jagtap', role: 'Telemetry & Agronomic Protocols', email: 'jayjagtap@gmail.com' },
  ];

  return (
    <div className="page-container" style={{ maxWidth: '1240px' }}>
      {/* Page Header (Screen 11) */}
      <div style={{ marginBottom: '2.5rem' }}>
        <h1 className="text-page-title" style={{ marginBottom: '0.45rem' }}>
          About Agri AI
        </h1>
        <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)', maxWidth: '780px' }}>
          Empowering farmers with AI knowledge and the right tools for sustainable and profitable farming.
        </p>
      </div>

      {/* Split Layout matching Screen 11 */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(320px, 1fr) minmax(340px, 1.25fr)',
          gap: '3rem',
          alignItems: 'start',
          marginBottom: '4rem',
        }}
      >
        {/* Left Column: Farmer with Tablet Image */}
        <div
          style={{
            width: '100%',
            aspectRatio: '4 / 3',
            borderRadius: '24px',
            overflow: 'hidden',
            boxShadow: 'var(--shadow-card)',
            border: '4px solid #ffffff',
          }}
        >
          <img
            src={aboutFarmerImg}
            alt="Farmer holding tablet in modern field"
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        </div>

        {/* Right Column: Stats Row & 3 Mission/Vision/Values Cards */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          {/* Stats Row (Screen 11) */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(3, 1fr)',
              gap: '1rem',
              backgroundColor: '#ffffff',
              padding: '1.25rem',
              borderRadius: '20px',
              border: '1px solid var(--color-card-border)',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            <div>
              <div style={{ fontSize: '1.5rem', fontWeight: 900, color: 'var(--color-forest)', lineHeight: 1.1 }}>
                10K+
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                Farmers Supported
              </div>
            </div>

            <div>
              <div style={{ fontSize: '1.5rem', fontWeight: 900, color: 'var(--color-forest)', lineHeight: 1.1 }}>
                20+
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                Crop Types
              </div>
            </div>

            <div>
              <div style={{ fontSize: '1.5rem', fontWeight: 900, color: 'var(--color-forest)', lineHeight: 1.1 }}>
                95%
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                Satisfaction Rate
              </div>
            </div>
          </div>

          {/* 3 Value Cards (Screen 11) */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: '1rem',
            }}
          >
            {/* Our Mission */}
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '16px',
                border: '1px solid var(--color-card-border)',
                padding: '1.25rem',
                boxShadow: 'var(--shadow-sm)',
              }}
            >
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#e8f5e9', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '0.65rem' }}>
                <Target size={16} color="var(--color-forest)" />
              </div>
              <h4 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                Our Mission
              </h4>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                To make modern agriculture accessible to every farmer.
              </p>
            </div>

            {/* Our Vision */}
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '16px',
                border: '1px solid var(--color-card-border)',
                padding: '1.25rem',
                boxShadow: 'var(--shadow-sm)',
              }}
            >
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#ecfccb', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '0.65rem' }}>
                <Compass size={16} color="#3f6212" />
              </div>
              <h4 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                Our Vision
              </h4>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                Healthy crops, sustainable farming, and better futures.
              </p>
            </div>

            {/* Our Values */}
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '16px',
                border: '1px solid var(--color-card-border)',
                padding: '1.25rem',
                boxShadow: 'var(--shadow-sm)',
              }}
            >
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#fef3c7', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '0.65rem' }}>
                <HeartHandshake size={16} color="#b45309" />
              </div>
              <h4 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                Our Values
              </h4>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                Farmer-first approach, innovation and scientific guidance.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Engineering Research Team & Guide */}
      <div
        className="agri-card"
        style={{ padding: '2rem' }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.25rem' }}>
          <GraduationCap size={20} color="var(--color-forest)" />
          <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
            Research Team & Academic Credentials (Tech Coders)
          </h3>
        </div>

        <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '1.5rem', lineHeight: 1.6 }}>
          Department of Computer Science & Engineering · Faculty Guide: <strong>Prof. Mrs. Amruta A. Chitari</strong>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '1rem',
          }}
        >
          {teamMembers.map((m, i) => (
            <div
              key={i}
              style={{
                padding: '0.85rem 1rem',
                borderRadius: '12px',
                backgroundColor: '#f8f9f3',
                border: '1px solid var(--color-card-border)',
              }}
            >
              <div style={{ fontWeight: 800, fontSize: '0.9rem', color: 'var(--color-forest)' }}>
                {m.name}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>
                {m.role}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
