import React from 'react';

/**
 * Form Input Component
 */
export const Input = ({
  label,
  type = 'text',
  value,
  onChange,
  placeholder,
  underline = false,
  disabled = false,
  error,
  className = '',
  style = {},
  ...props
}) => {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', width: '100%' }}>
      {label && <label className="label-tracked">{label}</label>}
      <input
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        disabled={disabled}
        className={`${underline ? 'fs-input-underline' : 'fs-input'} ${className}`}
        style={{
          borderColor: error ? 'var(--color-clay)' : undefined,
          ...style,
        }}
        {...props}
      />
      {error && (
        <span style={{ fontSize: '0.75rem', color: 'var(--color-clay)', fontWeight: 600 }}>
          {error}
        </span>
      )}
    </div>
  );
};

/**
 * Form Select Component
 */
export const Select = ({
  label,
  value,
  onChange,
  options = [],
  disabled = false,
  className = '',
  style = {},
  ...props
}) => {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', width: '100%' }}>
      {label && <label className="label-tracked">{label}</label>}
      <select
        value={value}
        onChange={onChange}
        disabled={disabled}
        className={`fs-select ${className}`}
        style={style}
        {...props}
      >
        {options.map((opt) => (
          <option key={opt.value ?? opt} value={opt.value ?? opt}>
            {opt.label ?? opt}
          </option>
        ))}
      </select>
    </div>
  );
};
