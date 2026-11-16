import React from "react";

export function Marquee({ children, speedSeconds = 32, className = "", style = {} }) {
  return (
    <div className={`marquee ${className}`} style={style} role="region" aria-label="Scrolling items">
      <div
        className="marquee__track"
        style={{ animationDuration: `${speedSeconds}s` }}
      >
        {children}
      </div>
      <div
        className="marquee__track"
        style={{ animationDuration: `${speedSeconds}s` }}
        aria-hidden="true"
      >
        {children}
      </div>
    </div>
  );
}
