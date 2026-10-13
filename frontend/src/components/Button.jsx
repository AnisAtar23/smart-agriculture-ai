import React from 'react';

/**
 * Button Component:
 * Strict uppercase, tracked 0.25em, 44px minimum touch target.
 * Variants: 'primary' (Forest), 'secondary' (Cream/Moss), 'outline', 'danger' (Clay)
 */
export const Button = ({
  children,
  variant = 'primary',
  size = 'md',
  onClick,
  disabled = false,
  type = 'button',
  icon = null,
  className = '',
  style = {},
  ...props
}) => {
  const variantClass = `btn-fs-${variant}`;
  const sizeClass = size === 'sm' ? 'btn-fs-sm' : '';

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`btn-fs ${variantClass} ${sizeClass} ${className}`}
      style={style}
      {...props}
    >
      {icon && <span style={{ display: 'inline-flex' }}>{icon}</span>}
      <span>{children}</span>
    </button>
  );
};
