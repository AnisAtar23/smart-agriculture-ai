import React from "react";
import { Camera, CloudSun, TrendingUp, Users, BookOpen, ShoppingBag, ArrowRight } from "lucide-react";
import { Reveal } from "../../../components/motion/Reveal";
import { useApp } from "../../../context/AppContext";
import { homeTranslations } from "../i18n/translations";

export function QuickActionsSection({ t: propsT, onNavigate: propsOnNavigate } = {}) {
  const app = useApp();
  const language = app?.language || "English";
  const t = propsT || homeTranslations[language]?.quickActions || homeTranslations.English.quickActions;
  const onNavigate = propsOnNavigate || ((tab) => app?.setActiveTab && app.setActiveTab(tab));
  const actions = [
    {
      id: "diagnosis",
      title: t.scan,
      desc: t.scanDesc,
      icon: <Camera size={26} color="var(--color-accent-green)" />,
      badgeBg: "#e8f5e9",
    },
    {
      id: "risk",
      title: t.weather,
      desc: t.weatherDesc,
      icon: <CloudSun size={26} color="#0284c7" />,
      badgeBg: "#e0f2fe",
    },
    {
      id: "mandi",
      title: t.mandi,
      desc: t.mandiDesc,
      icon: <TrendingUp size={26} color="#16a34a" />,
      badgeBg: "#dcfce7",
    },
    {
      id: "experts",
      title: t.expert,
      desc: t.expertDesc,
      icon: <Users size={26} color="#7c3aed" />,
      badgeBg: "#f3e8ff",
    },
    {
      id: "knowledge",
      title: t.knowledge,
      desc: t.knowledgeDesc,
      icon: <BookOpen size={26} color="#d97706" />,
      badgeBg: "#fef3c7",
    },
    {
      id: "marketplace",
      title: t.shop,
      desc: t.shopDesc,
      icon: <ShoppingBag size={26} color="#ea580c" />,
      badgeBg: "#ffedd5",
    },
  ];

  return (
    <section
      style={{
        maxWidth: "1240px",
        margin: "0 auto",
        padding: "2.5rem 1.5rem",
      }}
      aria-label="Quick Actions"
    >
      <Reveal>
        <div style={{ marginBottom: "1.75rem" }}>
          <h2
            id="home-quick-actions-title"
            style={{
              fontFamily: "var(--font-display)",
              fontSize: "clamp(1.75rem, 3.5vw, 2.4rem)",
              textTransform: "uppercase",
              color: "var(--color-forest)",
              letterSpacing: "-0.01em",
              margin: 0,
            }}
          >
            {t.title}
          </h2>
        </div>
      </Reveal>

      {/* 6 Large Icon Cards */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "1.25rem",
        }}
      >
        {actions.map((act, idx) => (
          <Reveal key={act.id} delay={idx * 0.08}>
            <button
              type="button"
              onClick={() => onNavigate(act.id)}
              style={{
                width: "100%",
                minHeight: "160px",
                backgroundColor: "#ffffff",
                borderRadius: "var(--radius-card)",
                border: "1px solid var(--color-card-border)",
                padding: "1.5rem 1.25rem",
                boxShadow: "var(--shadow-card)",
                textAlign: "left",
                cursor: "pointer",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                transition: "transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease",
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = "translateY(-4px)";
                e.currentTarget.style.boxShadow = "var(--shadow-hover)";
                e.currentTarget.style.borderColor = "var(--color-forest)";
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = "translateY(0)";
                e.currentTarget.style.boxShadow = "var(--shadow-card)";
                e.currentTarget.style.borderColor = "var(--color-card-border)";
              }}
            >
              <div>
                <div
                  style={{
                    width: "52px",
                    height: "52px",
                    borderRadius: "14px",
                    backgroundColor: act.badgeBg,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    marginBottom: "1rem",
                  }}
                >
                  {act.icon}
                </div>
                <h3
                  style={{
                    fontSize: "1.1rem",
                    fontWeight: 800,
                    color: "var(--color-forest)",
                    marginBottom: "0.35rem",
                    lineHeight: 1.25,
                  }}
                >
                  {act.title}
                </h3>
                <p
                  style={{
                    fontSize: "0.82rem",
                    color: "var(--text-secondary)",
                    margin: 0,
                    lineHeight: 1.4,
                  }}
                >
                  {act.desc}
                </p>
              </div>

              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  marginTop: "1.25rem",
                  paddingTop: "0.75rem",
                  borderTop: "1px solid rgba(13, 56, 35, 0.06)",
                }}
              >
                <span style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--color-forest)" }}>
                  Open
                </span>
                <ArrowRight size={14} color="var(--color-forest)" />
              </div>
            </button>
          </Reveal>
        ))}
      </div>
    </section>
  );
}
