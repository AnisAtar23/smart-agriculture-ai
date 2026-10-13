import React from 'react';

/**
 * ConfidenceRing Component:
 * Clean circular SVG progress meter.
 * Color thresholds: >= 0.70 Forest (#01472e), < 0.70 Clay (#b5532f).
 */
export const ConfidenceRing = ({
  confidence = 0.85, // 0.0 - 1.0
  size = 110,
  strokeWidth = 9,
  label = 'Match Confidence',
  className = '',
}) => {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const clamped = Math.min(1, Math.max(0, confidence));
  const strokeDashoffset = circumference - clamped * circumference;

  const isHighConfidence = clamped >= 0.70;
  const strokeColor = isHighConfidence ? 'var(--color-forest)' : 'var(--color-clay)';
  const trackColor = 'rgba(163, 177, 138, 0.25)';

  return (
    <div
      className={`confidence-ring-wrapper ${className}`}
      style={{
        display: 'inline-flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div style={{ position: 'relative', width: size, height: size }}>
        <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
          {/* Track */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke={trackColor}
            strokeWidth={strokeWidth}
          />
          {/* Animated Value */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke={strokeColor}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            style={{
              transition: 'stroke-dashoffset 1s var(--ease-primary)',
            }}
          />
        </svg>

        {/* Center Percentage Display */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <span
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: `${size * 0.24}px`,
              lineHeight: 1,
              color: strokeColor,
              letterSpacing: '-0.02em',
            }}
          >
            {(clamped * 100).toFixed(0)}%
          </span>
        </div>
      </div>

      {label && (
        <span
          className="label-tracked"
          style={{
            marginTop: '0.65rem',
            fontSize: '0.7rem',
            textAlign: 'center',
          }}
        >
          {label}
        </span>
      )}
    </div>
  );
};
