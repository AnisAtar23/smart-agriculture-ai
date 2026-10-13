import React from 'react';

/**
 * Card Component:
 * 2.5rem radius, 1px Moss border, tinted soft shadow rgba(1, 71, 46, 0.16).
 * Surfaces: 'white', 'cream', 'olive', 'forest'
 */
export const Card = ({
  children,
  surface = 'white',
  interactive = false,
  className = '',
  style = {},
  onClick,
  ...props
}) => {
  const surfaceClass = surface !== 'white' ? `fs-card-${surface}` : '';
  const interactiveClass = interactive ? 'fs-card-interactive' : '';

  return (
    <div
      onClick={onClick}
      className={`fs-card ${surfaceClass} ${interactiveClass} ${className}`}
      style={{
        cursor: onClick ? 'pointer' : 'default',
        ...style,
      }}
      {...props}
    >
      {children}
    </div>
  );
};
