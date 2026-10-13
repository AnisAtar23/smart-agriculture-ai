import React, { useEffect, useRef, useState } from 'react';

/**
 * Reveal Component:
 * Animates children from translateY(100px) and opacity 0 to translateY(0) and opacity 1,
 * over 1.2s cubic-bezier(0.16, 1, 0.3, 1) via IntersectionObserver.
 * Bypasses immediately if user prefers reduced motion.
 */
export const Reveal = ({
  children,
  delay = 0,
  threshold = 0.15,
  className = '',
  style = {},
}) => {
  const ref = useRef(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    // Check prefers-reduced-motion
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    if (mediaQuery.matches) {
      setIsVisible(true);
      return;
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
          observer.unobserve(entry.target);
        }
      },
      { threshold }
    );

    const currentElem = ref.current;
    if (currentElem) {
      observer.observe(currentElem);
    }

    return () => {
      if (currentElem) observer.unobserve(currentElem);
    };
  }, [threshold]);

  return (
    <div
      ref={ref}
      className={`reveal-init ${isVisible ? 'reveal-visible' : ''} ${className}`}
      style={{
        ...style,
        transitionDelay: delay ? `${delay}s` : '0s',
      }}
    >
      {children}
    </div>
  );
};
