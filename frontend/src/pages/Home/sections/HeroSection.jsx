import React, { useRef } from "react";
import { m, useScroll, useTransform, useReducedMotion } from "framer-motion";
import { Camera, Mic, Sprout, MapPin, Globe } from "lucide-react";
import { ScanFrame } from "../../../components/motion/ScanFrame";
import { CountUp } from "../../../components/motion/CountUp";
import { useApp } from "../../../context/AppContext";
import { homeTranslations } from "../i18n/translations";

export function HeroSection({
  t: propsT,
  language: propsLanguage,
  setLanguage: propsSetLanguage,
  onScanClick: propsOnScanClick,
  onVoiceClick: propsOnVoiceClick,
} = {}) {
  const app = useApp();
  const language = propsLanguage || app?.language || "English";
  const setLanguage = propsSetLanguage || app?.setLanguage;
  const t = propsT || homeTranslations[language]?.hero || homeTranslations.English.hero;
  const onScanClick = propsOnScanClick || (() => app?.setActiveTab && app.setActiveTab("diagnosis"));
  const onVoiceClick = propsOnVoiceClick || (() => app?.setIsChatbotOpen && app.setIsChatbotOpen(true));
  const containerRef = useRef(null);
  const reduce = useReducedMotion();

  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end start"],
  });

  const parallaxY = useTransform(scrollYProgress, [0, 1], ["0%", "14%"]);

  return (
    <section
      ref={containerRef}
      style={{
        position: "relative",
        maxWidth: "1240px",
        margin: "0 auto",
        padding: "6.5rem 1.5rem 2.5rem",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
          alignItems: "center",
          gap: "3rem",
          marginBottom: "2.5rem",
        }}
      >
        {/* Left Column: Headline, Sub, Action Buttons & Language Chips */}
        <div>
          {/* Plain Language Headline */}
          <h1
            id="home-hero-title"
            className="hero-display-title"
            style={{
              fontSize: "clamp(2.4rem, 5vw, 3.8rem)",
              marginBottom: "1.2rem",
              lineHeight: 1.05,
              color: "var(--color-forest)",
            }}
          >
            {t.headline}
          </h1>

          {/* One Plain Supporting Sentence */}
          <p
            style={{
              fontSize: "1.1rem",
              color: "var(--text-secondary)",
              lineHeight: 1.6,
              maxWidth: "520px",
              marginBottom: "1.75rem",
            }}
          >
            {t.sub}
          </p>

          {/* Action Buttons: Primary 'Scan a leaf' + Secondary 'Talk to Kisan AI' */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "1rem",
              flexWrap: "wrap",
              marginBottom: "2rem",
            }}
          >
            <button
              type="button"
              className="btn-agri-primary"
              onClick={onScanClick}
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "0.6rem",
                minHeight: "48px",
                padding: "0.85rem 1.75rem",
                fontSize: "1rem",
              }}
            >
              <Camera size={18} />
              <span>{t.ctaPrimary}</span>
            </button>

            <button
              type="button"
              className="btn-agri-secondary"
              onClick={onVoiceClick}
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "0.6rem",
                minHeight: "48px",
                padding: "0.85rem 1.75rem",
                fontSize: "1rem",
              }}
            >
              <Mic size={18} color="var(--color-forest)" />
              <span>{t.ctaSecondary}</span>
            </button>
          </div>

          {/* Language Chip Row: English, Marathi, Hindi */}
          <div>
            <div
              style={{
                fontSize: "0.78rem",
                fontWeight: 700,
                color: "var(--text-muted)",
                marginBottom: "0.5rem",
                textTransform: "uppercase",
                letterSpacing: "0.04em",
              }}
            >
              Language / भाषा:
            </div>
            <div
              style={{
                display: "inline-flex",
                gap: "0.45rem",
                backgroundColor: "#ffffff",
                padding: "0.3rem",
                borderRadius: "var(--radius-pill)",
                border: "1px solid var(--color-card-border)",
              }}
            >
              {[
                { id: "English", label: "English" },
                { id: "Marathi", label: "मराठी" },
                { id: "Hindi", label: "हिंदी" },
              ].map((lang) => {
                const isActive = language === lang.id;
                return (
                  <button
                    key={lang.id}
                    type="button"
                    onClick={() => setLanguage(lang.id)}
                    style={{
                      padding: "0.4rem 1rem",
                      borderRadius: "var(--radius-pill)",
                      border: "none",
                      backgroundColor: isActive ? "var(--color-forest)" : "transparent",
                      color: isActive ? "#ffffff" : "var(--text-secondary)",
                      fontWeight: isActive ? 800 : 600,
                      fontSize: "0.84rem",
                      cursor: "pointer",
                      transition: "all 0.2s ease",
                    }}
                  >
                    {lang.label}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* Right Column: Phone-style frame with Scan Line & cycling example chip */}
        <m.div style={{ y: reduce ? 0 : parallaxY }}>
          <ScanFrame
            imageSrc="/samples/tomato_early_blight.webp"
            alt="Tomato leaf with early blight specimen in scanner"
            width={640}
            height={480}
            samples={[
              {
                crop: language === "Marathi" ? "टोमॅटो" : language === "Hindi" ? "टमाटर" : "Tomato",
                condition: language === "Marathi" ? "करपा रोग" : language === "Hindi" ? "अगेती झुलसा" : "Early Blight",
                pathogen: "Alternaria solani",
                status: "warning",
              },
              {
                crop: language === "Marathi" ? "बटाटा" : language === "Hindi" ? "आलू" : "Potato",
                condition: language === "Marathi" ? "उशिरा येणारा करपा" : language === "Hindi" ? "पिछेती झुलसा" : "Late Blight",
                pathogen: "Phytophthora infestans",
                status: "warning",
              },
              {
                crop: language === "Marathi" ? "मिरची" : language === "Hindi" ? "मिर्च" : "Pepper (Chilli)",
                condition: language === "Marathi" ? "निरोगी पान" : language === "Hindi" ? "स्वस्थ पत्ती" : "Healthy Leaf",
                pathogen: "Normal vegetative foliage",
                status: "healthy",
              },
            ]}
          />
        </m.div>
      </div>

      {/* Verified Data Stats Strip Across Hero Bottom */}
      <div
        style={{
          backgroundColor: "#ffffff",
          borderRadius: "var(--radius-card)",
          border: "1px solid var(--color-card-border)",
          padding: "1.25rem 2rem",
          boxShadow: "var(--shadow-card)",
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: "1.5rem",
          alignItems: "center",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
          <div
            style={{
              width: "44px",
              height: "44px",
              borderRadius: "12px",
              backgroundColor: "#e8f5e9",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Sprout size={22} color="var(--color-accent-green)" />
          </div>
          <div>
            <div style={{ fontSize: "1.5rem", fontWeight: 900, color: "var(--color-forest)", lineHeight: 1.1 }}>
              <CountUp to={15} />+ Crops
            </div>
            <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontWeight: 600 }}>
              {t.statCrops}
            </div>
          </div>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
          <div
            style={{
              width: "44px",
              height: "44px",
              borderRadius: "12px",
              backgroundColor: "#ecfccb",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <MapPin size={22} color="#4d7c0f" />
          </div>
          <div>
            <div style={{ fontSize: "1.5rem", fontWeight: 900, color: "var(--color-forest)", lineHeight: 1.1 }}>
              <CountUp to={36} /> Districts
            </div>
            <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontWeight: 600 }}>
              {t.statDistricts}
            </div>
          </div>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
          <div
            style={{
              width: "44px",
              height: "44px",
              borderRadius: "12px",
              backgroundColor: "#fef3c7",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Globe size={22} color="#92400e" />
          </div>
          <div>
            <div style={{ fontSize: "1.5rem", fontWeight: 900, color: "var(--color-forest)", lineHeight: 1.1 }}>
              <CountUp to={3} /> Languages
            </div>
            <div style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontWeight: 600 }}>
              {t.statLanguages}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
