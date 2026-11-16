import React, { useRef } from "react";
import { m, useScroll, useSpring, useReducedMotion } from "framer-motion";

export function StickySteps({ steps = [] }) {
  const containerRef = useRef(null);
  const reduce = useReducedMotion();

  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start center", "end center"],
  });

  const scaleY = useSpring(scrollYProgress, {
    stiffness: 100,
    damping: 30,
    restDelta: 0.001,
  });

  return (
    <div ref={containerRef} style={{ position: "relative", maxWidth: "860px", margin: "0 auto" }}>
      {/* Vertical Track Background */}
      <div
        style={{
          position: "absolute",
          top: "32px",
          bottom: "32px",
          left: "24px",
          width: "4px",
          backgroundColor: "var(--color-card-border)",
          borderRadius: "9999px",
        }}
      >
        {/* Animated Fill Bar */}
        {!reduce && (
          <m.div
            style={{
              position: "absolute",
              top: 0,
              left: 0,
              right: 0,
              height: "100%",
              transformOrigin: "top",
              scaleY,
              backgroundColor: "var(--color-accent-green)",
              borderRadius: "9999px",
            }}
          />
        )}
      </div>

      {/* Step Cards List */}
      <div style={{ display: "flex", flexDirection: "column", gap: "2.5rem", position: "relative" }}>
        {steps.map((step, idx) => (
          <div
            key={idx}
            style={{
              display: "flex",
              alignItems: "flex-start",
              gap: "1.75rem",
              position: "relative",
            }}
          >
            {/* Step Number Dot */}
            <div
              style={{
                width: "48px",
                height: "48px",
                borderRadius: "50%",
                backgroundColor: "#ffffff",
                border: "2px solid var(--color-forest)",
                color: "var(--color-forest)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontWeight: 900,
                fontSize: "1.1rem",
                boxShadow: "0 4px 12px rgba(13, 56, 35, 0.1)",
                flexShrink: 0,
                zIndex: 2,
              }}
            >
              {idx + 1}
            </div>

            {/* Step Content Card */}
            <div
              style={{
                flex: 1,
                backgroundColor: "#ffffff",
                border: "1px solid var(--color-card-border)",
                borderRadius: "var(--radius-card)",
                padding: "1.5rem",
                boxShadow: "var(--shadow-card)",
                transition: "transform 0.2s ease, box-shadow 0.2s ease",
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: "0.6rem", marginBottom: "0.5rem" }}>
                {step.icon}
                <h3 style={{ fontSize: "1.15rem", fontWeight: 800, color: "var(--color-forest)", margin: 0 }}>
                  {step.title}
                </h3>
              </div>
              <p style={{ fontSize: "0.92rem", color: "var(--text-secondary)", lineHeight: 1.6, margin: "0 0 1rem" }}>
                {step.desc}
              </p>
              {step.visual && (
                <div
                  style={{
                    borderRadius: "12px",
                    overflow: "hidden",
                    backgroundColor: "#f8f9f3",
                    border: "1px solid var(--color-card-border)",
                  }}
                >
                  {step.visual}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
