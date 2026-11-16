import React, { useState, useEffect } from "react";
import { useReducedMotion } from "framer-motion";
import { CheckCircle2, AlertTriangle, Sparkles } from "lucide-react";

export function ScanFrame({
  imageSrc,
  alt = "Real crop leaf in diagnostic scanner",
  width = 640,
  height = 480,
  samples = [
    { crop: "Tomato", condition: "Early Blight", pathogen: "Alternaria solani", status: "warning" },
    { crop: "Potato", condition: "Late Blight", pathogen: "Phytophthora infestans", status: "warning" },
    { crop: "Pepper", condition: "Healthy Leaf", pathogen: "Normal foliage", status: "healthy" },
  ]
}) {
  const reduce = useReducedMotion();
  const [index, setIndex] = useState(0);

  useEffect(() => {
    if (reduce) return;
    const interval = setInterval(() => {
      setIndex((prev) => (prev + 1) % samples.length);
    }, 3600);
    return () => clearInterval(interval);
  }, [reduce, samples.length]);

  const activeSample = samples[index] || samples[0];

  return (
    <div
      style={{
        position: "relative",
        width: "100%",
        maxWidth: "480px",
        margin: "0 auto",
      }}
    >
      {/* Outer Phone Shell */}
      <div
        style={{
          borderRadius: "2.25rem",
          padding: "10px",
          background: "linear-gradient(145deg, #ffffff 0%, #e2e8d8 100%)",
          boxShadow: "0 22px 50px rgba(13, 56, 35, 0.16), 0 4px 14px rgba(13, 56, 35, 0.06)",
          border: "1px solid rgba(13, 56, 35, 0.12)",
        }}
      >
        {/* Inner Phone Screen */}
        <div
          className={`scan`}
          style={{
            position: "relative",
            width: "100%",
            aspectRatio: "4 / 3",
            borderRadius: "1.75rem",
            overflow: "hidden",
            backgroundColor: "#072517",
          }}
        >
          {/* Real Leaf Image */}
          <img
            src={imageSrc}
            alt={alt}
            width={width}
            height={height}
            loading="eager"
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              display: "block",
            }}
          />

          {/* Scanner Grid Lines Overlay */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              backgroundImage:
                "linear-gradient(rgba(255, 255, 255, 0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, 0.07) 1px, transparent 1px)",
              backgroundSize: "28px 28px",
              pointerEvents: "none",
            }}
          />

          {/* Top Notch / Camera Indicator */}
          <div
            style={{
              position: "absolute",
              top: "12px",
              left: "50%",
              transform: "translateX(-50%)",
              width: "56px",
              height: "5px",
              borderRadius: "9999px",
              backgroundColor: "rgba(255, 255, 255, 0.35)",
              zIndex: 3,
            }}
          />

          {/* Live Scanning Status Badge */}
          <div
            style={{
              position: "absolute",
              top: "14px",
              left: "14px",
              backgroundColor: "rgba(13, 56, 35, 0.85)",
              backdropFilter: "blur(6px)",
              color: "#86efac",
              padding: "0.25rem 0.65rem",
              borderRadius: "9999px",
              fontSize: "0.72rem",
              fontWeight: 700,
              display: "inline-flex",
              alignItems: "center",
              gap: "0.35rem",
              zIndex: 3,
            }}
          >
            <span
              style={{
                width: "7px",
                height: "7px",
                borderRadius: "50%",
                backgroundColor: "#22c55e",
                boxShadow: "0 0 6px #22c55e",
              }}
            />
            <span>AI SCANNER</span>
          </div>

          {/* Floating Example Result Chip (Cycles through real samples) */}
          <div
            style={{
              position: "absolute",
              bottom: "14px",
              left: "14px",
              right: "14px",
              backgroundColor: "rgba(255, 255, 255, 0.95)",
              backdropFilter: "blur(8px)",
              border: "1px solid rgba(13, 56, 35, 0.12)",
              borderRadius: "1rem",
              padding: "0.6rem 0.85rem",
              boxShadow: "0 6px 20px rgba(0, 0, 0, 0.12)",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              zIndex: 4,
              transition: "all 0.3s ease",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "0.6rem" }}>
              <div
                style={{
                  width: "28px",
                  height: "28px",
                  borderRadius: "50%",
                  backgroundColor: activeSample.status === "healthy" ? "#dcfce7" : "#fef3c7",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                {activeSample.status === "healthy" ? (
                  <CheckCircle2 size={16} color="#15803d" />
                ) : (
                  <AlertTriangle size={16} color="#b45309" />
                )}
              </div>
              <div style={{ textAlign: "left", lineHeight: 1.25 }}>
                <div style={{ fontSize: "0.82rem", fontWeight: 800, color: "#0d3823" }}>
                  {activeSample.crop}: {activeSample.condition}
                </div>
                <div style={{ fontSize: "0.7rem", color: "#4b5e52" }}>
                  {activeSample.pathogen}
                </div>
              </div>
            </div>
            <span
              style={{
                fontSize: "0.68rem",
                fontWeight: 700,
                color: "#166534",
                backgroundColor: "#dcfce7",
                padding: "0.2rem 0.5rem",
                borderRadius: "9999px",
                whiteSpace: "nowrap",
              }}
            >
              Example
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
