import React, { useRef, useState } from 'react';
import { ArrowLeft, ArrowRight } from 'lucide-react';

/**
 * PhotoCarousel Component (Template-derived from AgriCulture services-2 section):
 * Square rounded photos (2.5rem radius), square prev/next buttons, bullet pagination,
 * native CSS scroll-snap (zero Swiper dependency).
 */
export const PhotoCarousel = ({
  items = [
    {
      crop: 'Tomato',
      scientific: 'Solanum lycopersicum',
      diseases: 'Early Blight, Late Blight, Bacterial Spot',
      image: 'https://images.unsplash.com/photo-1592417817098-8f3d6910985c?auto=format&fit=crop&w=600&q=80',
    },
    {
      crop: 'Potato',
      scientific: 'Solanum tuberosum',
      diseases: 'Early Blight, Late Blight, Healthy Foliage',
      image: 'https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=600&q=80',
    },
    {
      crop: 'Pepper Bell',
      scientific: 'Capsicum annuum',
      diseases: 'Bacterial Spot, Healthy Canopy',
      image: 'https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?auto=format&fit=crop&w=600&q=80',
    },
    {
      crop: 'Corn (Maize)',
      scientific: 'Zea mays',
      diseases: 'Cercospora Leaf Spot, Common Rust, Northern Leaf Blight',
      image: 'https://images.unsplash.com/photo-1551754655-cd27e38d2076?auto=format&fit=crop&w=600&q=80',
    },
    {
      crop: 'Rice',
      scientific: 'Oryza sativa',
      diseases: 'Brown Spot, Leaf Blast, Bacterial Blight',
      image: 'https://images.unsplash.com/photo-1536657464919-892534f60d6e?auto=format&fit=crop&w=600&q=80',
    },
  ],
}) => {
  const containerRef = useRef(null);
  const [activeIndex, setActiveIndex] = useState(0);

  const scrollToIndex = (index) => {
    if (!containerRef.current) return;
    const clampedIndex = Math.max(0, Math.min(items.length - 1, index));
    const container = containerRef.current;
    const cardWidth = container.firstElementChild?.offsetWidth || 320;
    container.scrollTo({
      left: clampedIndex * (cardWidth + 24),
      behavior: 'smooth',
    });
    setActiveIndex(clampedIndex);
  };

  const handlePrev = () => scrollToIndex(activeIndex - 1);
  const handleNext = () => scrollToIndex(activeIndex + 1);

  return (
    <div style={{ position: 'relative', width: '100%' }}>
      {/* Top Controls Row */}
      <div style={{ display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', marginBottom: '2rem' }}>
        <div>
          <span className="label-tracked" style={{ display: 'block', marginBottom: '0.5rem' }}>
            Multi-Crop Pathology Portfolio
          </span>
          <h3
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: 'clamp(2rem, 4vw, 3.2rem)',
              textTransform: 'uppercase',
              letterSpacing: '-0.02em',
              lineHeight: 1,
            }}
          >
            Crops We Cover
          </h3>
        </div>

        {/* Square Prev/Next Buttons */}
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button
            type="button"
            onClick={handlePrev}
            disabled={activeIndex === 0}
            aria-label="Previous crop"
            style={{
              width: '48px',
              height: '48px',
              borderRadius: '1rem',
              backgroundColor: activeIndex === 0 ? 'rgba(163, 177, 138, 0.2)' : 'var(--color-forest)',
              color: activeIndex === 0 ? 'var(--color-moss)' : 'var(--color-cream)',
              border: 'none',
              cursor: activeIndex === 0 ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: 'var(--shadow-sm)',
              transition: 'all 0.2s ease',
            }}
          >
            <ArrowLeft size={20} />
          </button>
          <button
            type="button"
            onClick={handleNext}
            disabled={activeIndex === items.length - 1}
            aria-label="Next crop"
            style={{
              width: '48px',
              height: '48px',
              borderRadius: '1rem',
              backgroundColor: activeIndex === items.length - 1 ? 'rgba(163, 177, 138, 0.2)' : 'var(--color-forest)',
              color: activeIndex === items.length - 1 ? 'var(--color-moss)' : 'var(--color-cream)',
              border: 'none',
              cursor: activeIndex === items.length - 1 ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: 'var(--shadow-sm)',
              transition: 'all 0.2s ease',
            }}
          >
            <ArrowRight size={20} />
          </button>
        </div>
      </div>

      {/* Snap Scroll Container */}
      <div
        ref={containerRef}
        style={{
          display: 'flex',
          gap: '1.5rem',
          overflowX: 'auto',
          scrollSnapType: 'x mandatory',
          paddingBottom: '1.5rem',
          scrollbarWidth: 'none',
          msOverflowStyle: 'none',
        }}
      >
        {items.map((item, idx) => (
          <div
            key={idx}
            style={{
              flex: '0 0 clamp(280px, 30vw, 360px)',
              scrollSnapAlign: 'start',
              position: 'relative',
              borderRadius: 'var(--radius-card)',
              overflow: 'hidden',
              boxShadow: 'var(--shadow-card)',
              border: 'var(--border-moss)',
              backgroundColor: '#ffffff',
            }}
          >
            {/* Square Image */}
            <div style={{ aspectRatio: '1/1', overflow: 'hidden', position: 'relative' }}>
              <img
                src={item.image}
                alt={item.crop}
                loading="lazy"
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  display: 'block',
                }}
              />
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  background: 'linear-gradient(to top, rgba(1, 71, 46, 0.85) 0%, transparent 60%)',
                }}
              />
              <div
                style={{
                  position: 'absolute',
                  bottom: '1.25rem',
                  left: '1.5rem',
                  right: '1.5rem',
                  color: 'var(--color-cream)',
                }}
              >
                <div
                  style={{
                    fontFamily: 'var(--font-display)',
                    fontSize: '1.75rem',
                    textTransform: 'uppercase',
                    lineHeight: 1,
                    letterSpacing: '-0.02em',
                  }}
                >
                  {item.crop}
                </div>
                <div style={{ fontSize: '0.8rem', opacity: 0.85, fontStyle: 'italic', marginTop: '0.2rem' }}>
                  {item.scientific}
                </div>
              </div>
            </div>

            {/* Bottom Info Bar */}
            <div style={{ padding: '1.25rem 1.5rem', backgroundColor: 'var(--color-cream)' }}>
              <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.3rem' }}>
                Key Target Pathogens:
              </div>
              <div style={{ fontSize: '0.825rem', color: 'var(--color-forest)', fontWeight: 600 }}>
                {item.diseases}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Bullet Pagination */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: '0.5rem', marginTop: '1rem' }}>
        {items.map((_, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => scrollToIndex(idx)}
            aria-label={`Go to slide ${idx + 1}`}
            style={{
              width: activeIndex === idx ? '28px' : '9px',
              height: '9px',
              borderRadius: '9999px',
              backgroundColor: activeIndex === idx ? 'var(--color-forest)' : 'var(--color-moss)',
              border: 'none',
              cursor: 'pointer',
              transition: 'all 0.3s ease',
            }}
          />
        ))}
      </div>
    </div>
  );
};
