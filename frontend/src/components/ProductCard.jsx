import React from 'react';
import { ShoppingCart, MapPin, CheckCircle } from 'lucide-react';
import { Button } from './Button';

/**
 * ProductCard Component:
 * Aspect-ratio 4/5, 2.5rem radius.
 * On hover: image scales 1.1x, "Quick Add" button rises 32px over rgba(1,71,46,0.3) blur overlay.
 */
export const ProductCard = ({
  name = 'Trichoderma viride 1% WP',
  category = 'Bio-Fungicide',
  validatedFor = 'Early Blight',
  priceRange = '₹180 - ₹220',
  distanceKm = 12,
  imageUrl = 'https://images.unsplash.com/photo-1585314062340-f1a5a7c9328d?auto=format&fit=crop&w=600&q=80',
  onQuickAdd,
  onViewDetails,
}) => {
  return (
    <div
      className="product-card"
      onClick={onViewDetails}
      style={{
        background: 'linear-gradient(135deg, rgba(233, 237, 201, 0.9) 0%, rgba(163, 177, 138, 0.7) 100%)',
      }}
    >
      <img
        src={imageUrl}
        alt={name}
        loading="lazy"
        className="product-card-image"
        onError={(e) => { e.target.style.display = 'none'; }}
      />

      {/* Top Badges */}
      <div
        style={{
          position: 'absolute',
          top: '1.25rem',
          left: '1.25rem',
          right: '1.25rem',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          zIndex: 2,
        }}
      >
        <span
          className="badge-fs badge-sage"
          style={{ fontSize: '0.68rem', letterSpacing: '0.15em' }}
        >
          {category}
        </span>
        <span
          style={{
            backgroundColor: 'rgba(255, 255, 255, 0.92)',
            color: 'var(--color-forest)',
            fontSize: '0.7rem',
            fontWeight: 700,
            padding: '0.25rem 0.6rem',
            borderRadius: 'var(--radius-pill)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.25rem',
          }}
        >
          <MapPin size={11} />
          <span>{distanceKm} km</span>
        </span>
      </div>

      {/* Static Lower Content Gradient */}
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          padding: '2.5rem 1.5rem 1.5rem',
          background: 'linear-gradient(to top, rgba(1, 71, 46, 0.95) 0%, rgba(1, 71, 46, 0.6) 60%, transparent 100%)',
          color: 'var(--color-cream)',
          zIndex: 1,
        }}
      >
        <div style={{ fontSize: '0.72rem', color: 'var(--color-sage)', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.15em', marginBottom: '0.2rem' }}>
          Validated for: {validatedFor}
        </div>
        <h4 style={{ fontSize: '1.15rem', color: '#ffffff', fontWeight: 700, marginBottom: '0.35rem', lineHeight: 1.2 }}>
          {name}
        </h4>
        <div style={{ fontSize: '1.1rem', fontFamily: 'var(--font-display)', color: 'var(--color-cream)', letterSpacing: '0.02em' }}>
          {priceRange}
        </div>
      </div>

      {/* Hover Overlay with Rising Quick Add */}
      <div className="product-card-overlay" style={{ zIndex: 3 }}>
        <div className="product-card-quickadd">
          <Button
            variant="secondary"
            icon={<ShoppingCart size={16} />}
            onClick={(e) => {
              e.stopPropagation();
              onQuickAdd && onQuickAdd();
            }}
            style={{ width: '100%', padding: '0.8rem 1rem' }}
          >
            Quick Add
          </Button>
        </div>
      </div>
    </div>
  );
};
