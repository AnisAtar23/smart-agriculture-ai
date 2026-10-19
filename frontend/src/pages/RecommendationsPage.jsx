import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  ChevronRight,
  ShieldCheck,
  CheckCircle2,
  MessageSquare,
  ArrowRight,
  ShoppingBag,
  Info,
  Leaf,
  Sparkles
} from 'lucide-react';

/**
 * Screen 4: Treatment Recommendations Page (/recommendations)
 * Matches reference mockup:
 * - Breadcrumbs: Home > Results > Treatment
 * - Title: Treatment Recommendations For Early Blight
 * - Tabs: Overview, Organic Solutions, Chemical Solutions, Prevention, Products
 * - Left column: Disease Overview, Recommended Treatments (numbered 1-4), Need expert advice banner
 * - Right column: Suggested Products with thumbnail, price, and ADD TO CART button
 */
export const RecommendationsPage = () => {
  const { activeDiagnosis, setActiveTab, showToast, setCart } = useApp();

  const [activeTabSub, setActiveTabSub] = useState('Overview');

  const diseaseName = activeDiagnosis?.predicted_class || 'Early Blight';

  const tabs = ['Overview', 'Organic Solutions', 'Chemical Solutions', 'Prevention', 'Products'];

  // Suggested Products matching Screen 4
  const suggestedProducts = [
    {
      id: 1,
      title: 'Organic Fungicide (Neem Oil)',
      category: 'Plant Care',
      price: 299,
      unit: '500ml',
      image: 'https://images.unsplash.com/photo-1585336261026-621516e537e9?auto=format&fit=crop&w=300&q=80',
    },
    {
      id: 2,
      title: 'Copper Fungicide',
      category: 'Fungicides',
      price: 450,
      unit: '500g',
      image: 'https://images.unsplash.com/photo-1622383563227-04401ab4e5ea?auto=format&fit=crop&w=300&q=80',
    },
    {
      id: 3,
      title: 'Trichoderma Bio Fungicide',
      category: 'Bio-Control',
      price: 320,
      unit: '1kg',
      image: 'https://images.unsplash.com/photo-1592417817098-8f3d69106093?auto=format&fit=crop&w=300&q=80',
    },
  ];

  const handleAddToCart = (product) => {
    setCart((prev) => {
      const existing = prev.items.find((item) => item.product_id === product.id);
      let updatedItems;
      if (existing) {
        updatedItems = prev.items.map((item) =>
          item.product_id === product.id ? { ...item, quantity: item.quantity + 1 } : item
        );
      } else {
        updatedItems = [
          ...prev.items,
          {
            product_id: product.id,
            name: product.title,
            price: product.price,
            quantity: 1,
            unit: product.unit,
          },
        ];
      }
      return {
        ...prev,
        items: updatedItems,
        item_count: updatedItems.reduce((acc, curr) => acc + curr.quantity, 0),
        total_amount: updatedItems.reduce((acc, curr) => acc + curr.price * curr.quantity, 0),
      };
    });
    showToast(`Added ${product.title} to Cart`);
  };

  return (
    <div className="page-container" style={{ maxWidth: '1180px' }}>
      {/* Breadcrumbs matching Screen 4 */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          fontSize: '0.825rem',
          color: 'var(--text-muted)',
          marginBottom: '1rem',
          fontWeight: 600,
        }}
      >
        <span
          style={{ cursor: 'pointer', color: 'var(--color-forest)' }}
          onClick={() => setActiveTab('home')}
        >
          Home
        </span>
        <ChevronRight size={14} />
        <span
          style={{ cursor: 'pointer', color: 'var(--color-forest)' }}
          onClick={() => setActiveTab('diagnosis')}
        >
          Results
        </span>
        <ChevronRight size={14} />
        <span style={{ color: 'var(--text-secondary)' }}>Treatment</span>
      </div>

      {/* Page Title */}
      <div style={{ marginBottom: '1.75rem' }}>
        <h1 className="text-page-title" style={{ marginBottom: '1rem' }}>
          Treatment Recommendations For {diseaseName}
        </h1>

        {/* Filter Tabs matching Screen 4 */}
        <div className="agri-tabs-row">
          {tabs.map((tab) => (
            <button
              key={tab}
              type="button"
              className={`agri-tab-pill ${activeTabSub === tab ? 'active' : ''}`}
              onClick={() => setActiveTabSub(tab)}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      {/* 2-Column Split Layout matching Screen 4 */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(340px, 1.5fr) minmax(280px, 1fr)',
          gap: '2.5rem',
          alignItems: 'start',
        }}
      >
        {/* Left Column: Disease Overview, Recommended Treatments (1-4), Need Expert Advice */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
          {/* 1. Disease Overview Card */}
          <div className="agri-card">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.75rem' }}>
              <div
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '50%',
                  backgroundColor: '#e8f5e9',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Leaf size={18} color="var(--color-forest)" />
              </div>
              <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                Disease Overview
              </h3>
            </div>
            <p style={{ fontSize: '0.925rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
              {diseaseName} is a fungal disease causing concentric dark brown spots and chlorotic yellow halos on foliage. It can reduce overall yield by up to 35% if not managed proactively in the early vegetative and flowering stages.
            </p>
          </div>

          {/* 2. Recommended Treatments (Numbered 1-4) Card */}
          <div className="agri-card">
            <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
              Recommended Treatments
            </h3>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {/* Step 1 */}
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div
                  style={{
                    width: '30px',
                    height: '30px',
                    borderRadius: '50%',
                    backgroundColor: '#e8f5e9',
                    color: 'var(--color-forest)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 800,
                    fontSize: '0.85rem',
                    flexShrink: 0,
                  }}
                >
                  1
                </div>
                <div>
                  <div style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)', marginBottom: '0.2rem' }}>
                    Remove infected leaves
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                    Remove and destroy severely infected leaves to prevent the fungal spores from spreading to higher canopy tiers.
                  </div>
                </div>
              </div>

              {/* Step 2 */}
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div
                  style={{
                    width: '30px',
                    height: '30px',
                    borderRadius: '50%',
                    backgroundColor: '#e8f5e9',
                    color: 'var(--color-forest)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 800,
                    fontSize: '0.85rem',
                    flexShrink: 0,
                  }}
                >
                  2
                </div>
                <div>
                  <div style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)', marginBottom: '0.2rem' }}>
                    Use organic fungicide
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                    Apply neem oil (NSKE 5%) or copper-based fungicide spray during early morning or late afternoon hours.
                  </div>
                </div>
              </div>

              {/* Step 3 */}
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div
                  style={{
                    width: '30px',
                    height: '30px',
                    borderRadius: '50%',
                    backgroundColor: '#e8f5e9',
                    color: 'var(--color-forest)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 800,
                    fontSize: '0.85rem',
                    flexShrink: 0,
                  }}
                >
                  3
                </div>
                <div>
                  <div style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)', marginBottom: '0.2rem' }}>
                    Improve air circulation
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                    Maintain proper spacing between plant rows and prune lower dense foliage to reduce microclimate humidity.
                  </div>
                </div>
              </div>

              {/* Step 4 */}
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div
                  style={{
                    width: '30px',
                    height: '30px',
                    borderRadius: '50%',
                    backgroundColor: '#e8f5e9',
                    color: 'var(--color-forest)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 800,
                    fontSize: '0.85rem',
                    flexShrink: 0,
                  }}
                >
                  4
                </div>
                <div>
                  <div style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)', marginBottom: '0.2rem' }}>
                    Follow crop rotation
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                    Avoid planting solanaceous crops in the same soil plot consecutively for at least 2 seasons.
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* 3. Need Expert Advice? Banner (Screen 4) */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '20px',
              border: '1px solid var(--color-card-border)',
              padding: '1.5rem',
              boxShadow: 'var(--shadow-card)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: '1.25rem',
              flexWrap: 'wrap',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div
                style={{
                  width: '42px',
                  height: '42px',
                  borderRadius: '50%',
                  backgroundColor: '#e8f5e9',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                <MessageSquare size={20} color="var(--color-forest)" />
              </div>
              <div>
                <div style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)' }}>
                  Need expert advice?
                </div>
                <div style={{ fontSize: '0.825rem', color: 'var(--text-secondary)' }}>
                  Consult with our agricultural experts for personalized guidance.
                </div>
              </div>
            </div>

            <button
              type="button"
              className="btn-agri-primary btn-agri-sm"
              onClick={() => {
                setActiveTab('experts');
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
            >
              TALK TO EXPERT
            </button>
          </div>
        </div>

        {/* Right Column: Suggested Products matching Screen 4 */}
        <div>
          <div className="agri-card">
            <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
              Suggested Products
            </h3>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {suggestedProducts.map((p) => (
                <div
                  key={p.id}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '1rem',
                    padding: '0.75rem',
                    borderRadius: '14px',
                    border: '1px solid var(--color-card-border)',
                    backgroundColor: '#ffffff',
                  }}
                >
                  {/* Thumbnail */}
                  <div
                    style={{
                      width: '64px',
                      height: '64px',
                      borderRadius: '10px',
                      overflow: 'hidden',
                      backgroundColor: '#f8f9f3',
                      flexShrink: 0,
                    }}
                  >
                    <img
                      src={p.image}
                      alt={p.title}
                      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                    />
                  </div>

                  {/* Details */}
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <h4
                      style={{
                        fontSize: '0.875rem',
                        fontWeight: 800,
                        color: 'var(--color-forest)',
                        marginBottom: '0.2rem',
                        whiteSpace: 'nowrap',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                      }}
                    >
                      {p.title}
                    </h4>
                    <div style={{ fontSize: '0.95rem', fontWeight: 900, color: 'var(--color-forest)', marginBottom: '0.45rem' }}>
                      ₹{p.price}
                    </div>
                    <button
                      type="button"
                      className="btn-agri-primary btn-agri-sm"
                      onClick={() => handleAddToCart(p)}
                      style={{ width: '100%', padding: '0.35rem 0.75rem', fontSize: '0.7rem' }}
                    >
                      ADD TO CART
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
