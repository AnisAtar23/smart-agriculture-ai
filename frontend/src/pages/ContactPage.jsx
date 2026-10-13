import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge } from '../components/Badge';
import { Reveal } from '../components/Reveal';
import {
  Mail,
  HelpCircle,
  ChevronDown,
  ChevronUp,
  MessageSquare,
  GraduationCap,
  Users,
  MapPin,
  ArrowRight,
  ShieldAlert,
  FileQuestion,
  ExternalLink
} from 'lucide-react';

/**
 * Contact & Help Page (/contact)
 * Honest, non-deceptive contact and support interface:
 * - Direct mailto: contacts for academic project researchers & guide
 * - Escalation CTA directly into Expert Connect (/experts)
 * - Interactive FAQ accordions covering model accuracy, audit simulation disclosure,
 *   datasets, marketplace RFQs, and escalation protocols.
 * Strictly NO fake contact forms with phantom POST endpoints.
 */
export const ContactPage = () => {
  const { setActiveTab } = useApp();
  const [openFaqIndex, setOpenFaqIndex] = useState(0);

  const teamMembers = [
    { name: 'Narendra Maroti Harale', email: 'narendramharale@gmail.com' },
    { name: 'Samarth Kishor Kore', email: 'samarthkore@gmail.com' },
    { name: 'Anis Jabbar Atar', email: 'anisatar@gmail.com' },
    { name: 'Jay Dattatray Jagtap', email: 'jayjagtap@gmail.com' },
    { name: 'Om Manohar Kevate', email: 'omkevate@gmail.com' },
  ];

  const faqs = [
    {
      q: 'How accurate is the foliar disease classification model?',
      a: 'The deployed PyTorch ResNet-50 vision classifier is trained on normalized RGB foliar datasets across 15 agricultural classes (Tomato, Potato, Bell Pepper). It executes real forward-pass tensor inference on our local GPU. When diagnostic confidence meets or exceeds 70%, evidence-graded recommendations are unlocked. If confidence is below 70%, chemical advice is strictly withheld to prevent crop damage.',
    },
    {
      q: 'Why do certain modules display an Amber "Simulated" badge?',
      a: 'In accordance with our capstone engineering audit and academic integrity standards, only the ResNet-50 CNN classifier is fully trained and deployed. The YOLOv8 foliar lesion bounding box detector and XGBoost satellite microclimate risk model are currently functional prototypes awaiting multi-region agricultural field telemetry. Every simulated output carries an is_simulated flag in API payloads and a visible badge in the UI.',
    },
    {
      q: 'What training datasets and agronomic standards are utilized?',
      a: 'The computer vision pipeline trains on PlantVillage laboratory imagery and the PlantDoc in-the-wild dataset. Treatment recommendations are indexed directly against the Central Insecticide Board & Registration Committee (CIBRC) approved product schedules and Indian Council of Agricultural Research (ICAR) bio-control trials.',
    },
    {
      q: 'Can farmers buy pesticides and agrochemicals directly online?',
      a: 'AgriVision intentionally does NOT process financial transactions or online payments. Agrochemicals are tightly regulated substances. Instead, our marketplace functions as a Request for Quote (RFQ) network, comparing prices across verified local retail dealers within your district and preparing a verified pickup/inquiry voucher.',
    },
    {
      q: 'How does automated agronomist triage work?',
      a: 'When an uploaded image exhibits low diagnostic certainty (< 70%) or complex multiple necrotic symptoms, farmers can trigger the "Escalate to Agronomist" button. This auto-packages the leaf photo, ResNet probability distribution, localized weather conditions, and creates a triage ticket for review by agricultural extension scientists.',
    },
    {
      q: 'Can I test the system with real camera photos?',
      a: 'Yes! The Diagnose module accepts live camera captures from smartphones and webcams as well as local file uploads (JPG/PNG). For optimal inference accuracy, photograph a single diseased leaflet against a neutral background under bright, indirect natural sunlight.',
    },
  ];

  return (
    <div className="page-container">
      {/* 1. Page Header */}
      <Reveal>
        <div style={{ marginBottom: '3.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Help & Contact</span>
            <span className="label-tracked">COMMUNICATION & ESCALATION CHANNELS</span>
          </div>
          <h1 className="text-page-title" style={{ marginBottom: '1rem' }}>
            Support & Inquiry
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
            Connect directly with the research team, review frequently asked technical questions, or escalate urgent crop pathology queries to human agronomists.
          </p>
        </div>
      </Reveal>

      {/* 2. Top Dual Action Cards: Expert Escalation & Institutional Desk */}
      <Reveal delay={0.1}>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
            gap: '2rem',
            marginBottom: '4.5rem',
          }}
        >
          {/* Agronomist Escalation Hero Card */}
          <Card
            surface="forest"
            style={{
              padding: '2.5rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              position: 'relative',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
                <MessageSquare size={20} color="var(--color-sage)" />
                <span className="label-tracked-light">AGRONOMIC TRIAGE</span>
              </div>
              <h2
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: 'clamp(1.75rem, 3vw, 2.4rem)',
                  color: '#ffffff',
                  textTransform: 'uppercase',
                  lineHeight: 1.1,
                  marginBottom: '1rem',
                }}
              >
                Need Specialist Verification?
              </h2>
              <p style={{ fontSize: '0.975rem', color: 'var(--color-cream)', opacity: 0.9, lineHeight: 1.6, marginBottom: '2rem' }}>
                If you are dealing with aggressive crop blights or ambiguous leaf symptoms, do not risk unverified treatments. Connect directly with agricultural extension officers and pathology researchers.
              </p>
            </div>

            <Button
              variant="secondary"
              size="lg"
              onClick={() => setActiveTab('experts')}
              style={{ width: '100%', justifyContent: 'center' }}
            >
              <span>Launch Expert Connect</span>
              <ArrowRight size={18} />
            </Button>
          </Card>

          {/* Academic Correspondence Card */}
          <Card
            surface="olive"
            style={{
              padding: '2.5rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
                <GraduationCap size={20} color="var(--color-forest)" />
                <span className="label-tracked">CAPSTONE RESEARCH LAB</span>
              </div>
              <h2
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: 'clamp(1.75rem, 3vw, 2.4rem)',
                  color: 'var(--color-forest)',
                  textTransform: 'uppercase',
                  lineHeight: 1.1,
                  marginBottom: '1rem',
                }}
              >
                Department of CSE
              </h2>
              <p style={{ fontSize: '0.975rem', color: 'var(--text-primary)', lineHeight: 1.6, marginBottom: '1.5rem' }}>
                Project Guide: <strong>Prof. Mrs. Amruta A. Chitari</strong>
                <br />
                Final Year B.Tech Capstone Project
                <br />
                Direct Inquiry: <a href="mailto:smartagriculture.capstone@gmail.com" style={{ color: 'var(--color-forest)', fontWeight: 700, textDecoration: 'underline' }}>smartagriculture.capstone@gmail.com</a>
              </p>
            </div>

            <a
              href="mailto:smartagriculture.capstone@gmail.com?subject=AgriVision%20AI%20Capstone%20Inquiry"
              className="btn-fs btn-fs-primary btn-fs-lg"
              style={{ width: '100%', justifyContent: 'center', textDecoration: 'none' }}
            >
              <Mail size={18} />
              <span>Email Capstone Team</span>
            </a>
          </Card>
        </div>
      </Reveal>

      {/* 3. Direct Researcher Directory */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ marginBottom: '2rem' }}>
          <span className="label-tracked">Direct Inquiries</span>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(1.8rem, 3.5vw, 2.6rem)',
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              lineHeight: 1,
              marginTop: '0.35rem',
            }}
          >
            Undergraduate Researchers
          </h2>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(230px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {teamMembers.map((member, idx) => (
            <Card
              key={idx}
              surface="white"
              style={{
                padding: '1.5rem',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                border: '1px solid rgba(163, 177, 138, 0.3)',
              }}
            >
              <div>
                <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)', marginBottom: '0.25rem' }}>
                  {member.name}
                </h4>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                  B.Tech CSE Researcher
                </div>
              </div>

              <a
                href={`mailto:${member.email}?subject=AgriVision%20AI%20Inquiry`}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.4rem',
                  fontSize: '0.825rem',
                  color: 'var(--color-forest)',
                  fontWeight: 600,
                  textDecoration: 'none',
                }}
              >
                <Mail size={14} />
                <span>Send Direct Mail</span>
              </a>
            </Card>
          ))}
        </div>
      </section>

      {/* 4. Interactive FAQ Accordions */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ marginBottom: '2.5rem' }}>
          <span className="label-tracked">Clarifications & Methodologies</span>
          <h2
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(2rem, 4vw, 3rem)',
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              lineHeight: 1,
              marginTop: '0.35rem',
            }}
          >
            Frequently Asked Questions
          </h2>
          <p style={{ fontSize: '1rem', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            Transparent explanations of model evaluation, prototype simulation, and agronomic guidelines.
          </p>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxWidth: '900px' }}>
          {faqs.map((faq, idx) => {
            const isOpen = openFaqIndex === idx;
            return (
              <Card
                key={idx}
                surface="white"
                style={{
                  padding: '1.5rem 2rem',
                  border: isOpen ? '1.5px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.3)',
                  transition: 'border-color var(--transition-fast)',
                }}
              >
                <button
                  type="button"
                  onClick={() => setOpenFaqIndex(isOpen ? null : idx)}
                  style={{
                    width: '100%',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    background: 'none',
                    border: 'none',
                    padding: 0,
                    textAlign: 'left',
                    cursor: 'pointer',
                    color: 'var(--color-forest)',
                  }}
                >
                  <span style={{ fontSize: '1.15rem', fontWeight: 700, paddingRight: '1rem' }}>
                    {faq.q}
                  </span>
                  <span
                    style={{
                      width: '32px',
                      height: '32px',
                      borderRadius: '50%',
                      backgroundColor: 'rgba(233, 237, 201, 0.5)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      flexShrink: 0,
                    }}
                  >
                    {isOpen ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                  </span>
                </button>

                {isOpen && (
                  <div
                    style={{
                      marginTop: '1rem',
                      paddingTop: '1rem',
                      borderTop: '1px solid rgba(163, 177, 138, 0.25)',
                      fontSize: '0.95rem',
                      color: 'var(--text-secondary)',
                      lineHeight: 1.65,
                    }}
                  >
                    {faq.a}
                  </div>
                )}
              </Card>
            );
          })}
        </div>
      </section>
    </div>
  );
};
