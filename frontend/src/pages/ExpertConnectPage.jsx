import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  Search,
  Star,
  MessageSquare,
  Send,
  X,
  UserCheck,
  CheckCircle2,
  Clock,
  Sparkles
} from 'lucide-react';

/**
 * Screen 10: Expert Connect Page (/experts)
 * Matches reference mockup:
 * - Title: Connect with Agricultural Experts
 * - Subtitle: Get personalized advice from experienced professionals.
 * - Search bar + Category pills: All, Plant Pathologist, Soil Specialist, Crop Scientist, Organic Farming
 * - 2x2 Grid of Expert Cards with photo, name, specialty, experience, star rating, CHAT NOW button
 * - Live Chat Consultation Modal when CHAT NOW is clicked
 */
export const ExpertConnectPage = () => {
  const { activeDiagnosis, showToast } = useApp();

  const [activeCategory, setActiveCategory] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedExpert, setSelectedExpert] = useState(null);
  const [chatMessages, setChatMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');

  const categories = ['All', 'Plant Pathologist', 'Soil Specialist', 'Crop Scientist', 'Organic Farming'];

  const experts = [
    {
      id: 1,
      name: 'Dr. Ramesh Patil',
      role: 'Plant Pathologist',
      experience: '10+ years experience',
      rating: 4.8,
      reviews: 120,
      image: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=300&q=80',
      initialMessage: 'Namaste! I specialize in Solanaceous fungal diseases and leaf blights. How can I assist your crop today?',
    },
    {
      id: 2,
      name: 'Dr. Sneha Kulkarni',
      role: 'Soil Specialist',
      experience: '8+ years experience',
      rating: 4.9,
      reviews: 95,
      image: 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=300&q=80',
      initialMessage: 'Hello! I can advise on soil pH, organic matter enrichment, and micronutrient deficiencies.',
    },
    {
      id: 3,
      name: 'Mr. Amit Sharma',
      role: 'Organic Farming',
      experience: '12+ years experience',
      rating: 4.7,
      reviews: 80,
      image: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=300&q=80',
      initialMessage: 'Greetings! Let me know if you need guidance on natural pest repellents, Jeevamrutha, or bio-fungicides.',
    },
    {
      id: 4,
      name: 'Dr. Priya Deshmukh',
      role: 'Crop Scientist',
      experience: '9+ years experience',
      rating: 4.8,
      reviews: 110,
      image: 'https://images.unsplash.com/photo-1580489944761-15a19d654956?auto=format&fit=crop&w=300&q=80',
      initialMessage: 'Welcome! I assist with hybrid varietal selection, weather-linked pest resistance, and yield optimization.',
    },
  ];

  const handleStartChat = (expert) => {
    setSelectedExpert(expert);
    setChatMessages([
      { sender: 'expert', text: expert.initialMessage, time: 'Just now' },
    ]);
  };

  const handleSendMessage = () => {
    if (!inputMessage.trim()) return;

    const userMsg = { sender: 'user', text: inputMessage, time: 'Just now' };
    setChatMessages((prev) => [...prev, userMsg]);
    setInputMessage('');

    // Simulated agronomist clinical reply
    setTimeout(() => {
      setChatMessages((prev) => [
        ...prev,
        {
          sender: 'expert',
          text: `Thank you for sharing the symptoms. Based on your field details${
            activeDiagnosis ? ` and the detection of ${activeDiagnosis.predicted_class}` : ''
          }, I recommend an immediate foliar spray of Trichoderma harzianum or copper hydroxide at 2.5g/L water during early morning hours. Avoid overhead sprinkler irrigation.`,
          time: 'Just now',
        },
      ]);
    }, 900);
  };

  const filteredExperts = experts.filter((exp) => {
    const matchesCategory =
      activeCategory === 'All' ||
      exp.role.toLowerCase().includes(activeCategory.toLowerCase());
    const matchesSearch =
      exp.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      exp.role.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  return (
    <div className="page-container" style={{ maxWidth: '1180px' }}>
      {/* Header */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 className="text-page-title" style={{ marginBottom: '0.35rem' }}>
          Connect with Agricultural Experts
        </h1>
        <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)' }}>
          Get personalized advice from experienced professionals.
        </p>
      </div>

      {/* Search Bar + Filter Pills (Screen 10) */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: '1.25rem',
          marginBottom: '2.5rem',
        }}
      >
        <div style={{ position: 'relative', maxWidth: '440px' }}>
          <Search
            size={18}
            color="var(--text-muted)"
            style={{ position: 'absolute', top: '50%', left: '16px', transform: 'translateY(-50%)' }}
          />
          <input
            type="text"
            placeholder="Search experts..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="agri-input"
            style={{ paddingLeft: '2.75rem', borderRadius: 'var(--radius-pill)' }}
          />
        </div>

        <div className="agri-tabs-row">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              className={`agri-tab-pill ${activeCategory === cat ? 'active' : ''}`}
              onClick={() => setActiveCategory(cat)}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Section Heading to ensure valid heading hierarchy: h1 -> h2 -> h3 */}
      <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
        Available Specialists & Agronomists
      </h2>

      {/* 2x2 Grid of Expert Cards (Screen 10) */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
          gap: '1.75rem',
        }}
      >
        {filteredExperts.map((exp) => (
          <div
            key={exp.id}
            className="agri-card"
            style={{
              padding: '1.5rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: '1rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
              {/* Doctor Avatar Photo */}
              <div
                style={{
                  width: '68px',
                  height: '68px',
                  borderRadius: '50%',
                  overflow: 'hidden',
                  flexShrink: 0,
                  border: '2px solid var(--color-card-border)',
                }}
              >
                <img
                  src={exp.image}
                  alt={exp.name}
                  style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                />
              </div>

              {/* Details */}
              <div>
                <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.2rem' }}>
                  {exp.name}
                </h3>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 600, marginBottom: '0.2rem' }}>
                  {exp.role}
                </div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '0.35rem' }}>
                  {exp.experience}
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem', fontSize: '0.78rem', color: '#92400e' }}>
                  <Star size={13} fill="#92400e" color="#92400e" />
                  <span style={{ fontWeight: 800 }}>{exp.rating}</span>
                  <span style={{ color: 'var(--text-muted)' }}>({exp.reviews})</span>
                </div>
              </div>
            </div>

            {/* CHAT NOW Button (Screen 10) */}
            <button
              type="button"
              className="btn-agri-primary btn-agri-sm"
              onClick={() => handleStartChat(exp)}
              aria-label={`Chat now with ${exp.name}, ${exp.role}`}
              style={{ padding: '0.55rem 1.25rem', whiteSpace: 'nowrap' }}
            >
              CHAT NOW
            </button>
          </div>
        ))}
      </div>

      {/* Live Consultation Chat Modal */}
      {selectedExpert && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(13, 56, 35, 0.4)',
            backdropFilter: 'blur(6px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 1200,
            padding: '1.5rem',
          }}
          onClick={() => setSelectedExpert(null)}
        >
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '24px',
              maxWidth: '560px',
              width: '100%',
              boxShadow: 'var(--shadow-deep)',
              border: '1px solid var(--color-card-border)',
              display: 'flex',
              flexDirection: 'column',
              maxHeight: '85vh',
              overflow: 'hidden',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div
              style={{
                padding: '1.25rem 1.5rem',
                borderBottom: '1px solid var(--color-card-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                backgroundColor: '#f8f9f3',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <div style={{ width: '42px', height: '42px', borderRadius: '50%', overflow: 'hidden' }}>
                  <img src={selectedExpert.image} alt={selectedExpert.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                </div>
                <div>
                  <h4 style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    {selectedExpert.name}
                  </h4>
                  <div style={{ fontSize: '0.75rem', color: 'var(--color-accent-green)', fontWeight: 700 }}>
                    ● Online Consultation
                  </div>
                </div>
              </div>

              <button
                type="button"
                onClick={() => setSelectedExpert(null)}
                style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}
              >
                <X size={20} />
              </button>
            </div>

            {/* Chat Transcript Area */}
            <div
              style={{
                flex: 1,
                padding: '1.5rem',
                overflowY: 'auto',
                display: 'flex',
                flexDirection: 'column',
                gap: '1rem',
                backgroundColor: '#ffffff',
              }}
            >
              {chatMessages.map((msg, idx) => {
                const isUser = msg.sender === 'user';
                return (
                  <div
                    key={idx}
                    style={{
                      alignSelf: isUser ? 'flex-end' : 'flex-start',
                      maxWidth: '82%',
                    }}
                  >
                    <div
                      style={{
                        padding: '0.75rem 1.15rem',
                        borderRadius: isUser ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                        backgroundColor: isUser ? 'var(--color-forest)' : '#f0fdf4',
                        color: isUser ? '#ffffff' : 'var(--color-forest)',
                        fontSize: '0.875rem',
                        lineHeight: 1.5,
                        boxShadow: 'var(--shadow-sm)',
                        border: isUser ? 'none' : '1px solid #bbf7d0',
                      }}
                    >
                      {msg.text}
                    </div>
                    <div
                      style={{
                        fontSize: '0.68rem',
                        color: 'var(--text-muted)',
                        marginTop: '0.25rem',
                        textAlign: isUser ? 'right' : 'left',
                      }}
                    >
                      {msg.time}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Chat Input Bar */}
            <div
              style={{
                padding: '1rem 1.5rem',
                borderTop: '1px solid var(--color-card-border)',
                display: 'flex',
                gap: '0.75rem',
                backgroundColor: '#f8f9f3',
              }}
            >
              <input
                type="text"
                placeholder="Ask your agricultural question..."
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
                className="agri-input"
                style={{ flex: 1, padding: '0.65rem 1rem' }}
              />
              <button
                type="button"
                className="btn-agri-primary"
                onClick={handleSendMessage}
                style={{ padding: '0.65rem 1.25rem' }}
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
