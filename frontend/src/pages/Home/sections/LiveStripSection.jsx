import React from "react";
import { CloudRain, Wind, Droplets, CheckCircle2, AlertTriangle, ArrowRight, Calendar, Building2 } from "lucide-react";
import { Reveal } from "../../../components/motion/Reveal";
import { useApp } from "../../../context/AppContext";
import { useHomeLiveStrip } from "../hooks/useHomeLiveStrip";
import { homeTranslations } from "../i18n/translations";

export function LiveStripSection(props = {}) {
  const app = useApp();
  const language = app?.language || "English";
  const defaultDistrict = app?.profile?.district || "Kolhapur";
  const hookData = useHomeLiveStrip(defaultDistrict);

  const t = props.t || homeTranslations[language]?.liveStrip || homeTranslations.English.liveStrip;
  const weatherData = props.weatherData !== undefined ? props.weatherData : hookData.weatherData;
  const weatherLoading = props.weatherLoading !== undefined ? props.weatherLoading : hookData.weatherLoading;
  const mandiPrices = props.mandiPrices !== undefined ? props.mandiPrices : hookData.mandiPrices;
  const mandiDate = props.mandiDate !== undefined ? props.mandiDate : hookData.mandiDate;
  const mandiLoading = props.mandiLoading !== undefined ? props.mandiLoading : hookData.mandiLoading;
  const district = props.district || hookData.district || defaultDistrict;
  const onNavigateMandi = props.onNavigateMandi || (() => app?.setActiveTab && app.setActiveTab("mandi"));

  // If neither weather nor mandi is available, hide the entire section gracefully
  if (!weatherLoading && !mandiLoading && !weatherData && (!mandiPrices || mandiPrices.length === 0)) {
    return null;
  }

  return (
    <section
      style={{
        maxWidth: "1240px",
        margin: "0 auto",
        padding: "1rem 1.5rem 3rem",
      }}
      aria-live="polite"
    >
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
          gap: "1.5rem",
          alignItems: "stretch",
        }}
      >
        {/* 3(a). Live Weather & Spray Window */}
        {(weatherLoading || weatherData) && (
          <Reveal>
            <div
              style={{
                backgroundColor: "#ffffff",
                borderRadius: "var(--radius-card)",
                border: "1px solid var(--color-card-border)",
                padding: "1.5rem",
                boxShadow: "var(--shadow-card)",
                height: "100%",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
              }}
            >
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "1rem" }}>
                  <div>
                    <span
                      style={{
                        fontSize: "0.75rem",
                        fontWeight: 800,
                        color: "var(--color-accent-green)",
                        backgroundColor: "var(--color-accent-light)",
                        padding: "0.2rem 0.6rem",
                        borderRadius: "9999px",
                        display: "inline-block",
                        marginBottom: "0.4rem",
                      }}
                    >
                      {district} District
                    </span>
                    <h3 style={{ fontSize: "1.15rem", fontWeight: 800, color: "var(--color-forest)", margin: 0 }}>
                      {t.weatherTitle}
                    </h3>
                  </div>

                  {weatherData && (
                    <div style={{ display: "flex", alignItems: "center", gap: "0.35rem", fontSize: "0.78rem", color: "var(--text-muted)" }}>
                      <Calendar size={13} />
                      <span>{t.asOf}: {weatherData.recordedDate}</span>
                    </div>
                  )}
                </div>

                {weatherLoading ? (
                  <div style={{ padding: "2rem 0", textAlign: "center", color: "var(--text-muted)" }}>
                    Loading weather forecast...
                  </div>
                ) : weatherData ? (
                  <>
                    {/* Metrics Strip */}
                    <div
                      style={{
                        display: "grid",
                        gridTemplateColumns: "repeat(3, 1fr)",
                        gap: "0.75rem",
                        backgroundColor: "#f8f9f3",
                        padding: "0.85rem",
                        borderRadius: "12px",
                        marginBottom: "1rem",
                        textAlign: "center",
                      }}
                    >
                      <div>
                        <div style={{ fontSize: "1.25rem", fontWeight: 900, color: "var(--color-forest)" }}>
                          {weatherData.tempMax}° / {weatherData.tempMin}°C
                        </div>
                        <div style={{ fontSize: "0.72rem", color: "var(--text-muted)", fontWeight: 600 }}>
                          Temperature
                        </div>
                      </div>
                      <div style={{ borderLeft: "1px solid var(--color-card-border)", borderRight: "1px solid var(--color-card-border)" }}>
                        <div style={{ fontSize: "1.25rem", fontWeight: 900, color: "var(--color-forest)" }}>
                          {weatherData.humidity}%
                        </div>
                        <div style={{ fontSize: "0.72rem", color: "var(--text-muted)", fontWeight: 600 }}>
                          Humidity
                        </div>
                      </div>
                      <div>
                        <div style={{ fontSize: "1.25rem", fontWeight: 900, color: "var(--color-forest)" }}>
                          {weatherData.windSpeedKmh} km/h
                        </div>
                        <div style={{ fontSize: "0.72rem", color: "var(--text-muted)", fontWeight: 600 }}>
                          Wind
                        </div>
                      </div>
                    </div>

                    {/* Spray Window Banner */}
                    <div
                      style={{
                        padding: "0.75rem 1rem",
                        borderRadius: "12px",
                        backgroundColor: weatherData.isFavorable ? "#dcfce7" : "#fef3c7",
                        border: `1px solid ${weatherData.isFavorable ? "#86efac" : "#fde047"}`,
                        display: "flex",
                        alignItems: "center",
                        gap: "0.6rem",
                        color: weatherData.isFavorable ? "#14532d" : "#78350f",
                        fontSize: "0.86rem",
                        fontWeight: 700,
                      }}
                    >
                      {weatherData.isFavorable ? (
                        <CheckCircle2 size={18} color="#16a34a" style={{ flexShrink: 0 }} />
                      ) : (
                        <AlertTriangle size={18} color="#d97706" style={{ flexShrink: 0 }} />
                      )}
                      <span>{weatherData.isFavorable ? t.favorable : t.unfavorable}</span>
                    </div>
                  </>
                ) : (
                  <div style={{ fontSize: "0.85rem", color: "var(--text-muted)", padding: "1rem 0" }}>
                    {t.noDataWeather}
                  </div>
                )}
              </div>
            </div>
          </Reveal>
        )}

        {/* 3(b). Today's Top Mandi Rates */}
        {(mandiLoading || (mandiPrices && mandiPrices.length > 0)) && (
          <Reveal delay={0.1}>
            <div
              style={{
                backgroundColor: "#ffffff",
                borderRadius: "var(--radius-card)",
                border: "1px solid var(--color-card-border)",
                padding: "1.5rem",
                boxShadow: "var(--shadow-card)",
                height: "100%",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
              }}
            >
              <div>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "1rem" }}>
                  <div>
                    <span
                      style={{
                        fontSize: "0.75rem",
                        fontWeight: 800,
                        color: "#0369a1",
                        backgroundColor: "#e0f2fe",
                        padding: "0.2rem 0.6rem",
                        borderRadius: "9999px",
                        display: "inline-block",
                        marginBottom: "0.4rem",
                      }}
                    >
                      Official Market Feed
                    </span>
                    <h3 style={{ fontSize: "1.15rem", fontWeight: 800, color: "var(--color-forest)", margin: 0 }}>
                      {t.mandiTitle}
                    </h3>
                  </div>

                  {mandiDate && (
                    <div style={{ display: "flex", alignItems: "center", gap: "0.35rem", fontSize: "0.78rem", color: "var(--text-muted)" }}>
                      <Calendar size={13} />
                      <span>{t.asOf}: {mandiDate}</span>
                    </div>
                  )}
                </div>

                {mandiLoading ? (
                  <div style={{ padding: "2rem 0", textAlign: "center", color: "var(--text-muted)" }}>
                    Loading market arrivals...
                  </div>
                ) : mandiPrices && mandiPrices.length > 0 ? (
                  <div style={{ display: "flex", flexDirection: "column", gap: "0.55rem" }}>
                    {mandiPrices.map((p, idx) => (
                      <div
                        key={idx}
                        style={{
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "space-between",
                          padding: "0.55rem 0.75rem",
                          borderRadius: "10px",
                          backgroundColor: "#f8f9f3",
                          border: "1px solid var(--color-card-border)",
                        }}
                      >
                        <div>
                          <div style={{ fontSize: "0.88rem", fontWeight: 800, color: "var(--color-forest)" }}>
                            {p.commodity}
                          </div>
                          <div style={{ fontSize: "0.74rem", color: "var(--text-muted)" }}>
                            {p.market} ({p.district})
                          </div>
                        </div>

                        <div style={{ textAlign: "right" }}>
                          <div style={{ fontSize: "0.95rem", fontWeight: 900, color: "#166534" }}>
                            ₹{p.modal_price?.toLocaleString("en-IN") || p.modal_price}
                          </div>
                          <div style={{ fontSize: "0.7rem", color: "var(--text-muted)" }}>
                            per Quintal
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div style={{ fontSize: "0.85rem", color: "var(--text-muted)", padding: "1rem 0" }}>
                    {t.noDataMandi}
                  </div>
                )}
              </div>

              <div style={{ marginTop: "1rem", paddingTop: "0.75rem", borderTop: "1px solid rgba(13, 56, 35, 0.06)" }}>
                <button
                  type="button"
                  onClick={onNavigateMandi}
                  style={{
                    background: "none",
                    border: "none",
                    color: "var(--color-forest)",
                    fontSize: "0.84rem",
                    fontWeight: 700,
                    cursor: "pointer",
                    display: "flex",
                    alignItems: "center",
                    gap: "0.4rem",
                    padding: 0,
                  }}
                >
                  <span>{t.viewMandi}</span>
                  <ArrowRight size={14} />
                </button>
              </div>
            </div>
          </Reveal>
        )}
      </div>
    </section>
  );
}
