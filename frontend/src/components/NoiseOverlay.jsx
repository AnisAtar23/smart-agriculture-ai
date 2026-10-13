import React from 'react';

/**
 * Fixed full-viewport SVG fractal-noise texture overlay at 0.04 opacity.
 * Hardware accelerated, pointer-events none to prevent any scroll impact.
 */
export const NoiseOverlay = () => {
  return (
    <svg
      className="noise-overlay"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <filter id="forest-sage-noise">
        <feTurbulence
          type="fractalNoise"
          baseFrequency="0.75"
          numOctaves="3"
          stitchTiles="stitch"
        />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100%" height="100%" filter="url(#forest-sage-noise)" />
    </svg>
  );
};
