import React, { useEffect, useState } from 'react';

/**
 * FloatingImage Component:
 * Features @keyframes float, 3rem corner radius, tinted deep shadow,
 * and passive scroll parallax (factor 0.05). Respects prefers-reduced-motion.
 */
export const FloatingImage = ({
  src,
  alt = 'Agricultural Specimen',
  width = '100%',
  height = 'auto',
  delayed = false,
  className = '',
  style = {},
}) => {
  const [scrollY, setScrollY] = useState(0);
  const [prefersReducedMotion] = useState(() => {
    if (typeof window !== 'undefined') {
      return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    }
    return false;
  });

  useEffect(() => {
    if (prefersReducedMotion) return;

    let ticking = false;
    const handleScroll = () => {
      if (!ticking) {
        window.requestAnimationFrame(() => {
          setScrollY(window.scrollY);
          ticking = false;
        });
        ticking = true;
      }
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const parallaxOffset = prefersReducedMotion ? 0 : scrollY * 0.05;

  return (
    <div
      className={`${delayed ? 'animate-float-delayed' : 'animate-float'} ${className}`}
      style={{
        borderRadius: 'var(--radius-floating)',
        overflow: 'hidden',
        boxShadow: 'var(--shadow-floating)',
        border: 'var(--border-moss)',
        transform: prefersReducedMotion ? 'none' : `translateY(${parallaxOffset}px)`,
        transition: 'transform 0.1s linear',
        display: 'inline-block',
        ...style,
      }}
    >
      <img
        src={src}
        alt={alt}
        loading="lazy"
        style={{
          width,
          height,
          objectFit: 'cover',
          display: 'block',
          borderRadius: 'var(--radius-floating)',
        }}
      />
    </div>
  );
};
