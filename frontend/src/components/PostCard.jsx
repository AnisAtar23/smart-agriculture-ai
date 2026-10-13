import React from 'react';
import { ArrowRight, BookOpen, Clock } from 'lucide-react';
import { Badge } from './Badge';

/**
 * PostCard Component (Template-derived from AgriCulture recent-posts and blog):
 * Image with crop name chip, bold title, meta row, tracked "Read more →" arrow.
 */
export const PostCard = ({
  crop = 'Tomato',
  title = 'Managing Alternaria solani with Bio-Control Formulations',
  readTime = '4 min read',
  evidence = 'Grade A Field Trial',
  imageUrl = 'https://images.unsplash.com/photo-1592417817098-8f3d6910985c?auto=format&fit=crop&w=600&q=80',
  onClick,
}) => {
  return (
    <article
      onClick={onClick}
      style={{
        borderRadius: 'var(--radius-card)',
        overflow: 'hidden',
        border: 'var(--border-moss)',
        backgroundColor: '#ffffff',
        boxShadow: 'var(--shadow-card)',
        display: 'flex',
        flexDirection: 'column',
        cursor: onClick ? 'pointer' : 'default',
        transition: 'transform 0.3s var(--ease-primary), box-shadow 0.3s var(--ease-primary)',
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.transform = 'translateY(-4px)';
        e.currentTarget.style.boxShadow = 'var(--shadow-deep)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.transform = 'none';
        e.currentTarget.style.boxShadow = 'var(--shadow-card)';
      }}
    >
      {/* Top Image Container with Crop Chip */}
      <div
        style={{
          position: 'relative',
          aspectRatio: '16/10',
          overflow: 'hidden',
          background: 'linear-gradient(135deg, rgba(233, 237, 201, 0.8) 0%, rgba(163, 177, 138, 0.6) 100%)',
        }}
      >
        <img
          src={imageUrl}
          alt={title}
          loading="lazy"
          onError={(e) => { e.target.style.display = 'none'; }}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            display: 'block',
          }}
        />
        {/* Crop Chip (Replaces date in template) */}
        <div style={{ position: 'absolute', top: '1.25rem', left: '1.25rem' }}>
          <Badge variant="sage">{crop}</Badge>
        </div>
      </div>

      {/* Body Content */}
      <div style={{ padding: '1.75rem', display: 'flex', flexDirection: 'column', flex: 1, justifyContent: 'space-between' }}>
        <div>
          {/* Metadata Row */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem', marginBottom: '0.85rem', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
              <Clock size={13} />
              <span>{readTime}</span>
            </span>
            <span>•</span>
            <span style={{ color: 'var(--color-forest)', fontWeight: 650 }}>{evidence}</span>
          </div>

          {/* Title */}
          <h3
            style={{
              fontSize: '1.15rem',
              fontWeight: 700,
              color: 'var(--color-forest)',
              lineHeight: 1.35,
              marginBottom: '1rem',
            }}
          >
            {title}
          </h3>
        </div>

        {/* Read More Link */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            color: 'var(--color-forest)',
            fontSize: '0.78rem',
            fontWeight: 800,
            textTransform: 'uppercase',
            letterSpacing: '0.2em',
            paddingTop: '1rem',
            borderTop: '1px solid rgba(163, 177, 138, 0.25)',
          }}
        >
          <span>Read Clinical Guide</span>
          <ArrowRight size={14} />
        </div>
      </div>
    </article>
  );
};
