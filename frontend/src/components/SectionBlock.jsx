import React from 'react';

/**
 * SectionBlock Component:
 * Full-width section block with clamp(2rem, 6vw, 5rem) corner curvature.
 * Themes: 'olive', 'sage', 'cream', 'forest'
 */
export const SectionBlock = ({
  children,
  theme = 'cream',
  topCorners = true,
  className = '',
  style = {},
  id,
  ...props
}) => {
  const themeClass = `section-${theme}`;

  return (
    <section
      id={id}
      className={`section-block ${themeClass} ${className}`}
      style={{
        borderTopLeftRadius: topCorners ? 'var(--radius-section)' : '0',
        borderTopRightRadius: topCorners ? 'var(--radius-section)' : '0',
        ...style,
      }}
      {...props}
    >
      <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
        {children}
      </div>
    </section>
  );
};
