import React from 'react';
import { AlertCircle } from 'lucide-react';

/**
 * Standard Status Badge Component
 * Variants: 'forest', 'sage', 'clay', 'amber'
 */
export const Badge = ({
  children,
  variant = 'forest',
  className = '',
  style = {},
}) => {
  return (
    <span className={`badge-fs badge-${variant} ${className}`} style={style}>
      {children}
    </span>
  );
};

/**
 * Prominent "Simulated" Badge
 * Required whenever is_simulated is true or output stems from untrained models (YOLO / XGBoost).
 */
export const SimulatedBadge = ({
  label = 'SIMULATED DATA',
  tooltip = 'Output simulated pending model training on field data',
  className = '',
  style = {},
}) => {
  return (
    <span
      className={`badge-fs badge-simulated ${className}`}
      title={tooltip}
      style={{
        cursor: 'help',
        ...style,
      }}
    >
      <AlertCircle size={13} strokeWidth={2.5} />
      <span>{label}</span>
    </span>
  );
};
