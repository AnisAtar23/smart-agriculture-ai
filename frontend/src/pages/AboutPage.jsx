import React from 'react';
import { useApp } from '../context/AppContext';
import {
  Sprout,
  Target,
  Compass,
  HeartHandshake,
  GraduationCap,
  Camera,
  ScanLine,
  CloudRain,
  ShieldCheck,
  Users,
  CheckCircle2,
} from 'lucide-react';
import { TechDetail } from '../components/TechDetail';
import aboutFarmerImg from '../assets/about_farmer.jpg';

export const AboutPage = () => {
  const { setActiveTab } = useApp();

  const teamMembers = [
    { name: 'Anis Jabbar Atar', role: 'Project Lead & Software Developer', email: 'anisatar25@gmail.com' },
    { name: 'Samarth Kishor Kore', role: 'Data & Agricultural Analysis', email: 'koresamarth32@gmail.com' },
    { name: 'Om Manohar Kevate', role: 'User Experience & Mobile Design', email: 'omkevate@gmail.com' },
    { name: 'Narendra Maroti Harale', role: 'Website Interface Developer', email: 'narendraharale@gmail.com' },
    { name: 'Jay Dattatray Jagtap', role: 'Field Data & Agricultural Guidelines', email: 'jayjagtap@gmail.com' },
  ];

  const steps = [
    {
      num: '01',
      title: 'Photo Check',
      desc: 'Take a clear photo of the plant leaf in daylight. Make sure the affected spot is in focus.',
      icon: <Camera size={22} color="#15803d" />,
    },
    {
      num: '02',
      title: 'Crop & Problem Spotting',
      desc: 'Our assistant checks your crop species and identifies foliar disease spots or insect damage.',
      icon: <ScanLine size={22} color="#15803d" />,
    },
    {
      num: '03',
      title: 'Local Weather Check',
      desc: 'We review rainfall, humidity, and temperature to identify disease spread risks and safe spray timings.',
      icon: <CloudRain size={22} color="#15803d" />,
    },
    {
      num: '04',
      title: 'Safe Treatment Advice',
      desc: 'Clear steps based on university guidance: organic remedies first, biological controls, and safe approved sprays.',
      icon: <ShieldCheck size={22} color="#15803d" />,
    },
    {
      num: '05',
      title: 'Expert Help',
      desc: 'Whenever you need a second opinion, chat directly with verified agricultural specialists and agronomists.',
      icon: <Users size={22} color="#15803d" />,
    },
  ];

  return (
    <div className="page-container" style={{ maxWidth: '1240px' }}>
      {/* Page Header */}
      <div style={{ marginBottom: '2.5rem' }}>
        <h1 className="text-page-title" style={{ marginBottom: '0.45rem' }}>
          About Agri AI
        </h1>
        <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)', maxWidth: '780px' }}>
          Helping farmers spot crop problems early, choose safe treatments, and grow healthy, profitable crops.
        </p>
      </div>

      {/* How It Works for Farmers Section */}
      <div style={{ marginBottom: '4rem' }}>
        <div style={{ marginBottom: '1.5rem' }}>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--color-forest)', margin: '0 0 6px 0' }}>
            How It Works
          </h2>
          <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', margin: 0 }}>
            Five simple steps designed for farmers to protect crops safely from photo to cure.
          </p>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {steps.map((st) => (
            <div
              key={st.num}
              className="agri-card"
              style={{
                padding: '1.5rem',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.85rem',
                position: 'relative',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span style={{ fontSize: '1.5rem', fontWeight: 900, color: '#bbf7d0', fontFamily: 'var(--font-display)' }}>
                  {st.num}
                </span>
                <div style={{ width: '38px', height: '38px', borderRadius: '10px', backgroundColor: '#dcfce7', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  {st.icon}
                </div>
              </div>
              <div>
                <h3 style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                  {st.title}
                </h3>
                <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', lineHeight: 1.55, margin: 0 }}>
                  {st.desc}
                </p>
              </div>
            </div>
          ))}
        </div>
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
          {/* Stats Row */}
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

          {/* 3 Value Cards */}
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
              <h3 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                Our Mission
              </h3>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                To make safe, scientific crop advice accessible to every farmer.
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
              <h3 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                Our Vision
              </h3>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                Healthy crops, sustainable farming, and prosperous farming families.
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
              <h3 style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                Our Values
              </h3>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                Farmer-first guidance, practical solutions, and scientific reliability.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Project Team & Guide */}
      <div
        className="agri-card"
        style={{ padding: '2rem' }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.25rem' }}>
          <GraduationCap size={20} color="var(--color-forest)" />
          <h2 style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
            Project Team & Student Developers (Tech Coders)
          </h2>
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

        <TechDetail
          title="Technical project details"
          metrics={[
            { label: 'Degree', value: 'B.Tech CSE Capstone' },
            { label: 'Institution', value: 'Department of CSE' },
            { label: 'Evaluation Track', value: 'Smart Agriculture AI' },
          ]}
        />
      </div>
    </div>
  );
};
