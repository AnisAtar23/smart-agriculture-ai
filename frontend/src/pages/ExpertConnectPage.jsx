import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchConsultations, fetchConsultationById, sendConsultationMessage, createConsultationRequest } from '../api';
import {
  MessageSquareShare,
  Send,
  UserCheck,
  Clock,
  PlusCircle,
  FileQuestion,
  Sparkles,
  CheckCircle,
} from 'lucide-react';

export const ExpertConnectPage = () => {
  const { activeCrop, activeDiagnosis, user, showToast } = useApp();
  const [consultations, setConsultations] = useState([]);
  const [activeTicket, setActiveTicket] = useState(null);
  const [messageText, setMessageText] = useState('');
  const [loading, setLoading] = useState(false);
  const [showNewModal, setShowNewModal] = useState(false);

  const [newTicketData, setNewTicketData] = useState({
    farmer_name: user?.full_name || 'Ramesh Patel',
    farmer_phone: user?.phone || '+91-9876543210',
    crop_name: activeCrop || 'Tomato',
    trigger_reason: activeDiagnosis?.review_reason || 'Low Diagnostic Confidence (<70%) - Agronomist Verification',
    notes: 'Leaves show concentric necrotic ring lesions with chlorotic halos. Please confirm pathogen.',
  });

  const loadConsultations = async () => {
    setLoading(true);
    try {
      const data = await fetchConsultations();
      setConsultations(data);
      if (data.length > 0 && !activeTicket) {
        setActiveTicket(data[0]);
      }
    } catch (err) {
      console.error(err);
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
      const newMsg = await sendConsultationMessage(activeTicket.id, messageText, senderType);
      setActiveTicket({
        ...activeTicket,
        messages: [...(activeTicket.messages || []), newMsg],
      });
      setMessageText('');
      showToast('Message sent.');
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
      showToast('Could not create ticket.', 'error');
    }
  };

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '1.85rem', marginBottom: '0.35rem' }}>Specialist Consultation & Escalation</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
            Low-confidence diagnostic specimens and complex symptoms are escalated directly to certified plant pathologists.
          </p>
        </div>

        <button className="btn btn-primary" onClick={() => setShowNewModal(true)}>
          <PlusCircle size={16} />
          <span>New Consultation Ticket</span>
        </button>
      </div>

      {/* Main Two-Pane Chat Container */}
      <div className="grid-3" style={{ alignItems: 'stretch' }}>
        {/* Left: Ticket Selector List */}
        <div className="glass-card" style={{ padding: '1.25rem', height: '620px', display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ fontSize: '1rem', marginBottom: '0.85rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.02em' }}>
            Active Consultation Tickets
          </h3>

          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
            {consultations.map((t) => {
              const isSelected = activeTicket?.id === t.id;
              return (
                <div
                  key={t.id}
                  onClick={() => handleSelectTicket(t)}
                  style={{
                    padding: '0.85rem',
                    borderRadius: '0.75rem',
                    cursor: 'pointer',
                    border: `1px solid ${isSelected ? 'var(--primary-500)' : 'var(--surface-border)'}`,
                    background: isSelected ? 'var(--primary-50)' : 'white',
                    transition: 'all 0.15s ease',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
                    <strong style={{ fontSize: '0.9rem', color: 'var(--text-main)' }}>{t.ticket_id}</strong>
                    <span className="badge badge-grade-a" style={{ fontSize: '0.65rem' }}>
                      {t.status}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-main)', fontWeight: 600 }}>
                    {t.farmer_name} • {t.crop_name}
                  </div>
                  <div
                    style={{
                      fontSize: '0.75rem',
                      color: 'var(--text-muted)',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                      marginTop: '0.2rem',
                    }}
                  >
                    {t.trigger_reason}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right: Active Ticket Thread (2 cols wide) */}
        <div
          className="glass-card"
          style={{
            gridColumn: 'span 2',
            padding: '1.5rem',
            height: '620px',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          {activeTicket ? (
            <>
              {/* Ticket Top Info */}
              <div
                style={{
                  borderBottom: '1px solid var(--surface-border)',
                  paddingBottom: '1rem',
                  marginBottom: '1rem',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'flex-start',
                  flexWrap: 'wrap',
                  gap: '0.75rem',
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <h3 style={{ fontSize: '1.2rem' }}>Ticket #{activeTicket.ticket_id}</h3>
                    <span className="badge badge-risk-moderate">{activeTicket.crop_name}</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
                    Farmer: <strong>{activeTicket.farmer_name}</strong> ({activeTicket.farmer_phone}) • Reason:{' '}
                    <strong>{activeTicket.trigger_reason}</strong>
                  </div>
                </div>

                <div style={{ textAlign: 'right', fontSize: '0.8rem', color: 'var(--primary-800)', fontWeight: 600 }}>
                  <UserCheck size={16} style={{ display: 'inline', verticalAlign: 'middle', marginRight: '4px' }} />
                  {activeTicket.assigned_expert_name || 'Dr. S. K. Deshmukh (Plant Pathologist)'}
                </div>
              </div>

              {/* Chat Messages Transcript */}
              <div
                style={{
                  flex: 1,
                  overflowY: 'auto',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '0.85rem',
                  paddingRight: '0.5rem',
                  marginBottom: '1rem',
                }}
              >
                {(activeTicket.messages || []).map((msg, idx) => {
                  const isFarmer = msg.sender_type === 'farmer';
                  return (
                    <div
                      key={idx}
                      style={{
                        alignSelf: isFarmer ? 'flex-start' : 'flex-end',
                        maxWidth: '80%',
                        background: isFarmer ? 'var(--surface-subtle)' : 'var(--primary-700)',
                        color: isFarmer ? 'var(--text-main)' : 'white',
                        padding: '0.75rem 1rem',
                        borderRadius: '0.85rem',
                        boxShadow: 'var(--shadow-sm)',
                      }}
                    >
                      <div
                        style={{
                          fontSize: '0.7rem',
                          fontWeight: 700,
                          color: isFarmer ? 'var(--text-muted)' : 'rgba(255,255,255,0.75)',
                          marginBottom: '0.2rem',
                          textTransform: 'uppercase',
                        }}
                      >
                        {isFarmer ? '🌾 Farmer Specimen Inquiry' : '🔬 Agricultural Specialist Advisory'}
                      </div>
                      <div style={{ fontSize: '0.9rem', lineHeight: '1.45' }}>{msg.message}</div>
                    </div>
                  );
                })}
              </div>

              {/* Send Box */}
              <form onSubmit={handleSendMessage} style={{ display: 'flex', gap: '0.65rem' }}>
                <input
                  type="text"
                  className="form-input"
                  placeholder="Type symptoms observation or specialist guidance..."
                  value={messageText}
                  onChange={(e) => setMessageText(e.target.value)}
                />
                <button type="submit" className="btn btn-primary" style={{ padding: '0.625rem 1.25rem' }}>
                  <Send size={16} />
                  <span>Send</span>
                </button>
              </form>
            </>
          ) : (
            <div style={{ margin: 'auto', textAlign: 'center', color: 'var(--text-muted)' }}>
              <FileQuestion size={44} style={{ opacity: 0.35, marginBottom: '0.5rem' }} />
              <p>Select a consultation ticket to inspect discussion history.</p>
            </div>
          )}
        </div>
      </div>

      {/* New Consultation Ticket Modal */}
      {showNewModal && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            zIndex: 110,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'rgba(15, 23, 42, 0.5)',
            backdropFilter: 'blur(4px)',
            padding: '1rem',
          }}
        >
          <div className="glass-card" style={{ width: '100%', maxWidth: '480px', padding: '2rem', background: 'white' }}>
            <h3 style={{ fontSize: '1.35rem', marginBottom: '0.5rem' }}>Open Specialist Ticket</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.25rem' }}>
              Directly escalate abnormal symptoms or questionable lesion patterns to university plant pathologists.
            </p>

            <form onSubmit={handleCreateTicket} style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
              <div>
                <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Farmer Name</label>
                <input
                  type="text"
                  className="form-input"
                  value={newTicketData.farmer_name}
                  onChange={(e) => setNewTicketData({ ...newTicketData, farmer_name: e.target.value })}
                  required
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Phone Number</label>
                <input
                  type="tel"
                  className="form-input"
                  value={newTicketData.farmer_phone}
                  onChange={(e) => setNewTicketData({ ...newTicketData, farmer_phone: e.target.value })}
                  required
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Crop Specimen</label>
                <input
                  type="text"
                  className="form-input"
                  value={newTicketData.crop_name}
                  onChange={(e) => setNewTicketData({ ...newTicketData, crop_name: e.target.value })}
                  required
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Reason for Escalation</label>
                <input
                  type="text"
                  className="form-input"
                  value={newTicketData.trigger_reason}
                  onChange={(e) => setNewTicketData({ ...newTicketData, trigger_reason: e.target.value })}
                  required
                />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Field Observations / Notes</label>
                <textarea
                  rows={3}
                  className="form-textarea"
                  value={newTicketData.notes}
                  onChange={(e) => setNewTicketData({ ...newTicketData, notes: e.target.value })}
                />
              </div>

              <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.5rem' }}>
                <button type="button" className="btn btn-secondary" style={{ flex: 1 }} onClick={() => setShowNewModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" style={{ flex: 1 }}>
                  Submit Ticket
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
