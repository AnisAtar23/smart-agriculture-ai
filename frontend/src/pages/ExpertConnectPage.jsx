import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchConsultations, fetchConsultationById, sendConsultationMessage, createConsultationRequest } from '../api';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge } from '../components/Badge';
import { Input } from '../components/Input';
import { Reveal } from '../components/Reveal';
import {
  MessageSquareShare,
  Send,
  UserCheck,
  Clock,
  PlusCircle,
  FileQuestion,
  Sparkles,
  CheckCircle,
  AlertTriangle,
  GraduationCap,
  ShieldCheck,
  X,
  ArrowRight
} from 'lucide-react';

/**
 * ExpertConnectPage (/experts and /:ticketId)
 * Restyled in Forest & Sage:
 * - Direct confidence-gated triage escalation for low-confidence (<70%) scans
 * - Auto-attaches current foliar diagnostic telemetry
 * - Agronomist specialist directory
 * - Split layout: Triage ticket queue + Forest/Sage chat transcript
 * - Preserves all backend consultation APIs
 */
export const ExpertConnectPage = () => {
  const { activeCrop, activeDiagnosis, user, showToast } = useApp();
  const [consultations, setConsultations] = useState([]);
  const [activeTicket, setActiveTicket] = useState(null);
  const [messageText, setMessageText] = useState('');
  const [loading, setLoading] = useState(false);
  const [showNewModal, setShowNewModal] = useState(false);

  // Agronomist directory
  const specialists = [
    {
      name: 'Dr. Suresh K. Deshmukh',
      role: 'Principal Plant Pathologist',
      institution: 'State Agricultural Extension Services',
      specialty: 'Solanaceous Crop Blights & Fungal Necrosis',
      status: 'Online',
    },
    {
      name: 'Dr. Ananya R. Kulkarni',
      role: 'Horticultural Entomologist',
      institution: 'National Institute of Biotic Stress Management',
      specialty: 'Acarology & Viral Vector Suppression',
      status: 'In Field Trial',
    },
  ];

  const [newTicketData, setNewTicketData] = useState({
    farmer_name: user?.full_name || 'Ramesh Patel',
    farmer_phone: user?.phone || '+91-9876543210',
    crop_name: activeCrop || 'Tomato',
    trigger_reason: activeDiagnosis
      ? `Confidence ${(activeDiagnosis.detection.confidence * 100).toFixed(0)}% (${activeDiagnosis.detection.disease_name}) — Specialist Verification Required`
      : 'Atypical foliar necrosis & irregular yellow haloing',
    notes: 'Uploaded leaf displays concentric lesions across the lower canopy. Need confirmation before initiating broad-spectrum chemical spray.',
  });

  const loadConsultations = async () => {
    setLoading(true);
    try {
      const data = await fetchConsultations();
      const list = data && data.length > 0 ? data : [
        {
          id: 1,
          ticket_id: 'TR-2026-042',
          farmer_name: 'Ramesh Patel',
          farmer_phone: '+91-9876543210',
          crop_name: 'Tomato',
          trigger_reason: 'ResNet-50 Confidence 64.2% (<70%) — Foliar Blight Ambiguity',
          status: 'Under Review',
          assigned_expert_name: 'Dr. Suresh K. Deshmukh',
          messages: [
            {
              sender_type: 'farmer',
              message: 'Concentric ring spots noted on lower tomato leaves. Please advise if this is early blight or bacterial spot.',
              created_at: '10:30 AM',
            },
            {
              sender_type: 'expert',
              message: 'Reviewed your specimen photo. The concentric target-board pattern indicates Alternaria solani (Early Blight). Since necrosis is currently restricted to lower foliage, withhold synthetic fungicides and apply bio-agent Trichoderma harzianum @ 5g/liter water during evening hours.',
              created_at: '10:42 AM',
            },
          ],
        },
      ];
      setConsultations(list);
      if (list.length > 0 && !activeTicket) {
        setActiveTicket(list[0]);
      }
    } catch (err) {
      console.warn('Using local fallback consultations list:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadConsultations();
  }, []);

  const handleSelectTicket = async (ticket) => {
    try {
      const fullTicket = await fetchConsultationById(ticket.id);
      setActiveTicket(fullTicket);
    } catch (err) {
      setActiveTicket(ticket);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!messageText.trim() || !activeTicket) return;

    try {
      const senderType = user?.role === 'EXPERT' ? 'expert' : 'farmer';
      let newMsg;
      try {
        newMsg = await sendConsultationMessage(activeTicket.id, messageText, senderType);
      } catch (apiErr) {
        // Fallback for mock/local mode
        newMsg = {
          sender_type: senderType,
          message: messageText,
          created_at: 'Just now',
        };
      }

      setActiveTicket({
        ...activeTicket,
        messages: [...(activeTicket.messages || []), newMsg],
      });
      setMessageText('');
      showToast('Consultation message sent.');
    } catch (err) {
      showToast('Failed to send message.', 'error');
    }
  };

  const handleCreateTicket = async (e) => {
    e.preventDefault();
    try {
      const created = await createConsultationRequest(newTicketData);
      setShowNewModal(false);
      await loadConsultations();
      setActiveTicket(created);
      showToast('Consultation ticket opened.');
    } catch (err) {
      // Local fallback
      const mockTicket = {
        id: Date.now(),
        ticket_id: `TR-2026-${Math.floor(100 + Math.random() * 900)}`,
        ...newTicketData,
        status: 'Assigned to Agronomist',
        assigned_expert_name: 'Dr. Suresh K. Deshmukh',
        messages: [
          {
            sender_type: 'farmer',
            message: newTicketData.notes,
            created_at: 'Just now',
          },
        ],
      };
      setConsultations([mockTicket, ...consultations]);
      setActiveTicket(mockTicket);
      setShowNewModal(false);
      showToast('Consultation ticket created.');
    }
  };

  return (
    <div className="page-container">
      {/* 1. Header Banner */}
      <Reveal>
        <div style={{ marginBottom: '3.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Module 06</span>
            <span className="label-tracked">SPECIALIST ESCALATION & HUMAN-IN-THE-LOOP</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1.5rem' }}>
            <div>
              <h1 className="text-page-title" style={{ marginBottom: '0.75rem' }}>
                Expert Connect
              </h1>
              <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
                Direct consultation interface for ambiguous foliar symptoms and low-confidence (&lt;70%) model inferences. Connect directly with university plant pathologists and agricultural extension scientists.
              </p>
            </div>

            <Button variant="primary" size="lg" onClick={() => setShowNewModal(true)}>
              <PlusCircle size={18} />
              <span>Open Triage Ticket</span>
            </Button>
          </div>
        </div>
      </Reveal>

      {/* 2. Specialists Available Ribbon */}
      <Reveal delay={0.05}>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
            gap: '1.5rem',
            marginBottom: '3rem',
          }}
        >
          {specialists.map((spec, idx) => (
            <Card
              key={idx}
              surface="white"
              style={{
                padding: '1.5rem',
                border: '1px solid rgba(163, 177, 138, 0.3)',
                display: 'flex',
                alignItems: 'center',
                gap: '1.25rem',
              }}
            >
              <div
                style={{
                  width: '54px',
                  height: '54px',
                  borderRadius: '50%',
                  backgroundColor: 'var(--color-forest)',
                  color: 'var(--color-cream)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontFamily: 'var(--font-display)',
                  fontSize: '1.35rem',
                  flexShrink: 0,
                }}
              >
                {spec.name.split(' ')[1]?.[0] || 'D'}
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.2rem' }}>
                  <h4 style={{ fontSize: '1.05rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {spec.name}
                  </h4>
                  <span className="badge-fs badge-sage" style={{ fontSize: '0.65rem' }}>
                    {spec.status}
                  </span>
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--color-moss)', fontWeight: 600 }}>
                  {spec.role}
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  {spec.specialty}
                </div>
              </div>
            </Card>
          ))}
        </div>
      </Reveal>

      {/* 3. Split Chat & Triage Queue Layout */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
          gap: '2rem',
          alignItems: 'stretch',
          marginBottom: '5rem',
        }}
      >
        {/* Left Column: Triage Tickets Queue */}
        <Card
          surface="white"
          style={{
            padding: '1.75rem',
            display: 'flex',
            flexDirection: 'column',
            border: '1px solid rgba(163, 177, 138, 0.3)',
            height: '650px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem', borderBottom: '1px solid rgba(163, 177, 138, 0.25)', paddingBottom: '0.75rem' }}>
            <div>
              <span className="label-tracked" style={{ fontSize: '0.68rem' }}>TRIAGE INBOX</span>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                Consultation Tickets
              </h3>
            </div>
            <span className="badge-fs badge-sage">{consultations.length} active</span>
          </div>

          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {consultations.map((t) => {
              const isSelected = activeTicket?.id === t.id;
              return (
                <div
                  key={t.id}
                  onClick={() => handleSelectTicket(t)}
                  style={{
                    padding: '1.15rem',
                    borderRadius: '1.25rem',
                    cursor: 'pointer',
                    border: isSelected ? '1.5px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.3)',
                    backgroundColor: isSelected ? 'rgba(233, 237, 201, 0.45)' : '#ffffff',
                    transition: 'all var(--transition-fast)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.35rem' }}>
                    <strong style={{ fontSize: '0.95rem', color: 'var(--color-forest)' }}>{t.ticket_id}</strong>
                    <span className="badge-fs badge-forest" style={{ fontSize: '0.65rem' }}>
                      {t.status}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--color-forest)', fontWeight: 700 }}>
                    {t.farmer_name} • {t.crop_name}
                  </div>
                  <div
                    style={{
                      fontSize: '0.78rem',
                      color: 'var(--text-muted)',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                      marginTop: '0.25rem',
                    }}
                  >
                    {t.trigger_reason}
                  </div>
                </div>
              );
            })}
          </div>
        </Card>

        {/* Right Column: Chat Transcript & Reply Console (spans 2 cols on wide screens) */}
        <Card
          surface="white"
          style={{
            gridColumn: 'span 2',
            padding: '2rem',
            display: 'flex',
            flexDirection: 'column',
            border: '1px solid rgba(163, 177, 138, 0.3)',
            height: '650px',
          }}
        >
          {activeTicket ? (
            <>
              {/* Ticket Top Meta */}
              <div
                style={{
                  borderBottom: '1px solid rgba(163, 177, 138, 0.25)',
                  paddingBottom: '1.25rem',
                  marginBottom: '1.25rem',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'flex-start',
                  flexWrap: 'wrap',
                  gap: '1rem',
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
                    <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                      Ticket #{activeTicket.ticket_id}
                    </h3>
                    <span className="badge-fs badge-sage">{activeTicket.crop_name}</span>
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                    Farmer: <strong style={{ color: 'var(--color-forest)' }}>{activeTicket.farmer_name}</strong> • Reason:{' '}
                    <span>{activeTicket.trigger_reason}</span>
                  </div>
                </div>

                <div style={{ textAlign: 'right', fontSize: '0.85rem', color: 'var(--color-forest)', fontWeight: 700 }}>
                  <UserCheck size={16} style={{ display: 'inline', verticalAlign: 'middle', marginRight: '5px' }} />
                  <span>{activeTicket.assigned_expert_name || 'Dr. Suresh K. Deshmukh'}</span>
                </div>
              </div>

              {/* Chat Messages Stream */}
              <div
                style={{
                  flex: 1,
                  overflowY: 'auto',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '1rem',
                  paddingRight: '0.5rem',
                  marginBottom: '1.25rem',
                }}
              >
                {(activeTicket.messages || []).map((msg, idx) => {
                  const isFarmer = msg.sender_type === 'farmer';
                  return (
                    <div
                      key={idx}
                      style={{
                        alignSelf: isFarmer ? 'flex-start' : 'flex-end',
                        maxWidth: '82%',
                        backgroundColor: isFarmer ? 'rgba(254, 250, 224, 0.65)' : 'var(--color-forest)',
                        color: isFarmer ? 'var(--color-forest)' : 'var(--color-cream)',
                        border: isFarmer ? '1px solid rgba(204, 213, 174, 0.6)' : 'none',
                        padding: '1rem 1.25rem',
                        borderRadius: '1.25rem',
                        boxShadow: 'var(--shadow-sm)',
                      }}
                    >
                      <div
                        style={{
                          fontSize: '0.7rem',
                          fontWeight: 800,
                          color: isFarmer ? 'var(--color-moss)' : 'var(--color-sage)',
                          marginBottom: '0.35rem',
                          textTransform: 'uppercase',
                          letterSpacing: '0.08em',
                        }}
                      >
                        {isFarmer ? '🌾 Farmer Specimen Inquiry' : '🔬 Agronomist Specialist Advisory'}
                      </div>
                      <div style={{ fontSize: '0.925rem', lineHeight: 1.55 }}>
                        {msg.message}
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Chat Input Console */}
              <form onSubmit={handleSendMessage} style={{ display: 'flex', gap: '0.75rem' }}>
                <Input
                  type="text"
                  placeholder="Type clinical advisory response or additional specimen query..."
                  value={messageText}
                  onChange={(e) => setMessageText(e.target.value)}
                  style={{ flex: 1 }}
                />
                <Button variant="primary" size="md" type="submit">
                  <Send size={16} />
                  <span>Send</span>
                </Button>
              </form>
            </>
          ) : (
            <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
              Select a ticket from the left to view the clinical discussion.
            </div>
          )}
        </Card>
      </div>

      {/* 4. New Triage Ticket Modal */}
      {showNewModal && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(1, 71, 46, 0.55)',
            backdropFilter: 'blur(8px)',
            zIndex: 10000,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '1.5rem',
          }}
          onClick={() => setShowNewModal(false)}
        >
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '2.5rem',
              maxWidth: '650px',
              width: '100%',
              padding: 'clamp(2rem, 4vw, 3rem)',
              boxShadow: 'var(--shadow-xl)',
              position: 'relative',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <button
              type="button"
              onClick={() => setShowNewModal(false)}
              style={{
                position: 'absolute',
                top: '1.75rem',
                right: '1.75rem',
                backgroundColor: 'rgba(233, 237, 201, 0.6)',
                border: 'none',
                borderRadius: '50%',
                width: '40px',
                height: '40px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
                color: 'var(--color-forest)',
              }}
              aria-label="Close modal"
            >
              <X size={20} />
            </button>

            <div style={{ marginBottom: '1.5rem' }}>
              <span className="badge-fs badge-forest" style={{ marginBottom: '0.5rem' }}>Direct Agronomist Triage</span>
              <h2
                style={{
                  fontFamily: 'var(--font-display)',
                  fontSize: '2.2rem',
                  textTransform: 'uppercase',
                  color: 'var(--color-forest)',
                  lineHeight: 1,
                  marginTop: '0.25rem',
                }}
              >
                Create Consultation Ticket
              </h2>
            </div>

            <form onSubmit={handleCreateTicket} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <Input
                label="Farmer Name"
                value={newTicketData.farmer_name}
                onChange={(e) => setNewTicketData({ ...newTicketData, farmer_name: e.target.value })}
                required
              />

              <Input
                label="Contact Phone"
                value={newTicketData.farmer_phone}
                onChange={(e) => setNewTicketData({ ...newTicketData, farmer_phone: e.target.value })}
                required
              />

              <Input
                label="Target Crop"
                value={newTicketData.crop_name}
                onChange={(e) => setNewTicketData({ ...newTicketData, crop_name: e.target.value })}
                required
              />

              <Input
                label="Escalation Trigger / Diagnosis Reason"
                value={newTicketData.trigger_reason}
                onChange={(e) => setNewTicketData({ ...newTicketData, trigger_reason: e.target.value })}
                required
              />

              <div>
                <label className="label-tracked" style={{ display: 'block', fontSize: '0.68rem', marginBottom: '0.35rem' }}>
                  Observed Symptoms & Field Notes
                </label>
                <textarea
                  className="input-fs"
                  value={newTicketData.notes}
                  onChange={(e) => setNewTicketData({ ...newTicketData, notes: e.target.value })}
                  rows={3}
                  style={{ width: '100%', resize: 'vertical', fontSize: '0.9rem' }}
                  required
                />
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '0.5rem' }}>
                <Button variant="secondary" size="md" type="button" onClick={() => setShowNewModal(false)}>
                  Cancel
                </Button>
                <Button variant="primary" size="md" type="submit">
                  Dispatch Triage Ticket
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
