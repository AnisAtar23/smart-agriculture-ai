import React, { useEffect, useRef } from 'react';
import { X, Award, Database, ShieldCheck } from 'lucide-react';

export const CreditsModal = ({ isOpen, onClose }) => {
  const modalRef = useRef(null);

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    if (isOpen) {
      window.addEventListener('keydown', handleKeyDown);
      document.body.style.overflow = 'hidden';
    }
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      document.body.style.overflow = '';
    };
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="credits-title"
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(15, 23, 42, 0.65)',
        backdropFilter: 'blur(8px)',
        zIndex: 1300,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '1.5rem',
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        ref={modalRef}
        style={{
          width: '100%',
          maxWidth: '680px',
          maxHeight: '90vh',
          backgroundColor: '#ffffff',
          borderRadius: '24px',
          boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          border: '1px solid rgba(13, 56, 35, 0.1)',
        }}
      >
        {/* Header */}
        <div
          style={{
            padding: '1.25rem 1.75rem',
            borderBottom: '1px solid #f1f5f9',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            backgroundColor: 'var(--color-cream)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <Award size={22} color="var(--color-forest)" />
            <h2 id="credits-title" style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
              Credits, Licences & Data Attributions
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close credits dialog"
            style={{
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              color: '#64748b',
              padding: '6px',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Content */}
        <div
          style={{
            padding: '1.75rem',
            overflowY: 'auto',
            display: 'flex',
            flexDirection: 'column',
            gap: '1.5rem',
            fontSize: '0.9rem',
            color: '#334155',
            lineHeight: 1.6,
          }}
        >
          {/* Section 1: Weather & Geolocation Services */}
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.45rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <Database size={16} color="var(--color-accent-green)" />
              Weather & Map Data Sources
            </h3>
            <ul style={{ paddingLeft: '1.25rem', margin: 0 }}>
              <li>
                <strong>Open-Meteo API</strong>: Weather forecasts, precipitation probability, and wind metrics provided by Open-Meteo GmbH under CC BY 4.0.
              </li>
              <li>
                <strong>OpenStreetMap & Nominatim</strong>: Base cartography and village/district boundary geocoding © OpenStreetMap contributors (ODbL).
              </li>
              <li>
                <strong>Agmarknet / Open Government Data Platform India (data.gov.in)</strong>: Daily APMC mandi commodity wholesale arrival and price feeds under the National Data Sharing and Accessibility Policy (NDSAP).
              </li>
            </ul>
          </div>

          {/* Section 2: Research Benchmark Datasets */}
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.45rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <Award size={16} color="var(--color-accent-green)" />
              Foliar Disease Research Datasets
            </h3>
            <ul style={{ paddingLeft: '1.25rem', margin: 0 }}>
              <li>
                <strong>PlantVillage Dataset</strong>: Curated by David Hughes and Marcel Salathé (Penn State University & EPFL), licensed under Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).
              </li>
              <li>
                <strong>PlantDoc Dataset</strong>: Singh et al. (IIT Roorkee, 2020), <em>PlantDoc: A Dataset for Collaborative Computer Vision Applications in Agriculture</em>. Used for in-the-wild field condition calibration.
              </li>
              <li>
                <strong>Maharashtra Sugarcane Pathology Dataset</strong>: Western Maharashtra Sugarcane Research Stations & Mendeley Data, licensed under CC BY 4.0.
              </li>
              <li>
                <strong>Cotton Disease Benchmark Dataset</strong>: Central Institute for Cotton Research (CICR) Nagpur & PDKV Akola, published via IEEE DataPort.
              </li>
              <li>
                <strong>Pl@ntNet Vision API</strong>: Secondary botanical taxonomy cross-verification.
              </li>
            </ul>
          </div>

          {/* Section 3: Statutory & Agronomic References */}
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.45rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <ShieldCheck size={16} color="var(--color-accent-green)" />
              Agricultural Guidance & Safety Frameworks
            </h3>
            <ul style={{ paddingLeft: '1.25rem', margin: 0 }}>
              <li>
                <strong>Agricultural Universities</strong>: Package of Practices published by Mahatma Phule Krishi Vidyapeeth (MPKV) Rahuri, Dr. Panjabrao Deshmukh Krishi Vidyapeeth (PDKV) Akola, Vasantrao Naik Marathwada Krishi Vidyapeeth (VNMKV) Parbhani, and Dr. BSKKV Dapoli.
              </li>
              <li>
                <strong>Indian Council of Agricultural Research (ICAR)</strong>: Crop protection manuals and contingency agronomic advisories.
              </li>
              <li>
                <strong>Central Insecticides Board & Registration Committee (CIB&RC)</strong>: Compendium of registered pesticides, Major Uses of Pesticides (MUP) 2026, and list of banned chemical formulations.
              </li>
              <li>
                <strong>National Horticulture Board (NHB) Bharat GAP</strong>: Pre-harvest interval standards and spray window safety criteria.
              </li>
            </ul>
          </div>

          {/* Section 4: Academic Capstone Attribution */}
          <div
            style={{
              padding: '1rem',
              backgroundColor: '#f8fafc',
              borderRadius: '14px',
              border: '1px solid #e2e8f0',
              fontSize: '0.82rem',
              color: '#475569',
            }}
          >
            <div style={{ fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.2rem' }}>
              B.Tech Capstone Project · Tech Coders
            </div>
            Department of Computer Science & Engineering · Faculty Guide: Prof. Mrs. Amruta A. Chitari.
          </div>
        </div>

        {/* Footer */}
        <div
          style={{
            padding: '1rem 1.75rem',
            borderTop: '1px solid #f1f5f9',
            display: 'flex',
            justifyContent: 'flex-end',
            backgroundColor: '#ffffff',
          }}
        >
          <button
            type="button"
            className="btn-agri-primary btn-agri-sm"
            onClick={onClose}
            style={{ padding: '0.5rem 1.5rem' }}
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
