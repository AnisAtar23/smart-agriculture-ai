import React from "react";
import { Camera, Search, CloudSun, ShieldCheck } from "lucide-react";
import { StickySteps } from "../../../components/motion/StickySteps";
import { Reveal } from "../../../components/motion/Reveal";
import { useApp } from "../../../context/AppContext";
import { homeTranslations } from "../i18n/translations";

export function HowItWorksSection({ t: propsT } = {}) {
  const app = useApp();
  const language = app?.language || "English";
  const t = propsT || homeTranslations[language]?.howItWorks || homeTranslations.English.howItWorks;
  const steps = [
    {
      title: t.step1Title,
      desc: t.step1Desc,
      icon: <Camera size={20} color="var(--color-accent-green)" />,
      visual: (
        <div style={{ padding: "1.25rem", textAlign: "center" }}>
          <div
            style={{
              width: "120px",
              height: "90px",
              margin: "0 auto 0.75rem",
              borderRadius: "10px",
              border: "2px dashed var(--color-accent-green)",
              backgroundColor: "#e8f5e9",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Camera size={36} color="var(--color-accent-green)" />
          </div>
          <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontWeight: 600 }}>
            Center one leaf with daylight
          </div>
        </div>
      ),
    },
    {
      title: t.step2Title,
      desc: t.step2Desc,
      icon: <Search size={20} color="#0284c7" />,
      visual: (
        <div style={{ padding: "1.25rem", textAlign: "center" }}>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "0.5rem",
              padding: "0.5rem 1rem",
              borderRadius: "9999px",
              backgroundColor: "#dcfce7",
              color: "#166534",
              fontSize: "0.85rem",
              fontWeight: 800,
              marginBottom: "0.5rem",
            }}
          >
            <span>How sure we are: High</span>
          </div>
          <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontWeight: 600 }}>
            Checked with university crop pathology database
          </div>
        </div>
      ),
    },
    {
      title: t.step3Title,
      desc: t.step3Desc,
      icon: <CloudSun size={20} color="#d97706" />,
      visual: (
        <div style={{ padding: "1.25rem", textAlign: "center" }}>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "0.5rem",
              padding: "0.5rem 1rem",
              borderRadius: "9999px",
              backgroundColor: "#e0f2fe",
              color: "#0369a1",
              fontSize: "0.85rem",
              fontWeight: 800,
              marginBottom: "0.5rem",
            }}
          >
            <span>Safe Spray Window: 48h Clear</span>
          </div>
          <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontWeight: 600 }}>
            Wind under 15 km/h • No rain forecast
          </div>
        </div>
      ),
    },
    {
      title: t.step4Title,
      desc: t.step4Desc,
      icon: <ShieldCheck size={20} color="#16a34a" />,
      visual: (
        <div style={{ padding: "1.25rem", textAlign: "center" }}>
          <div style={{ display: "flex", justifyContent: "center", gap: "0.5rem", flexWrap: "wrap" }}>
            <span style={{ fontSize: "0.78rem", fontWeight: 700, padding: "0.3rem 0.65rem", borderRadius: "9999px", backgroundColor: "#e8f5e9", color: "#166534" }}>
              Organic Care
            </span>
            <span style={{ fontSize: "0.78rem", fontWeight: 700, padding: "0.3rem 0.65rem", borderRadius: "9999px", backgroundColor: "#fef3c7", color: "#92400e" }}>
              Biological Control
            </span>
            <span style={{ fontSize: "0.78rem", fontWeight: 700, padding: "0.3rem 0.65rem", borderRadius: "9999px", backgroundColor: "#ede9fe", color: "#6b21a8" }}>
              Approved Sprays
            </span>
          </div>
          <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontWeight: 600, marginTop: "0.6rem" }}>
            Always with pre-harvest waiting days
          </div>
        </div>
      ),
    },
  ];

  return (
    <section
      style={{
        maxWidth: "1240px",
        margin: "0 auto",
        padding: "3rem 1.5rem",
      }}
      aria-label="How it works"
    >
      <Reveal>
        <div style={{ textAlign: "center", marginBottom: "3rem" }}>
          <h2
            id="home-how-it-works-title"
            style={{
              fontFamily: "var(--font-display)",
              fontSize: "clamp(1.75rem, 3.5vw, 2.5rem)",
              textTransform: "uppercase",
              color: "var(--color-forest)",
              letterSpacing: "-0.01em",
              marginBottom: "0.5rem",
            }}
          >
            {t.title}
          </h2>
          <p style={{ fontSize: "1.05rem", color: "var(--text-secondary)", margin: 0 }}>
            {t.sub}
          </p>
        </div>
      </Reveal>

      <StickySteps steps={steps} />
    </section>
  );
}
