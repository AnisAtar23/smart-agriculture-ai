import React, { useEffect, useRef, useState } from 'react';
import {
  CheckCircle2,
  Clock,
  AlertCircle,
  XCircle,
  MinusCircle,
  RotateCcw,
  Image as ImageIcon,
  Sparkles,
  ShieldCheck,
  ChevronRight,
} from 'lucide-react';

const TRANSLATIONS = {
  English: {
    heading: 'Analyzing your photo',
    subheading: 'Our assistant is checking your photo and reviewing crop advice.',
    photoQuality: 'Photo quality check',
    cropId: 'Crop identification',
    diseaseAnalysis: 'Disease analysis',
    weatherCheck: 'Local weather check',
    treatmentAdvice: 'Treatment advice',
    pending: 'Waiting',
    active: 'In progress',
    done: 'Completed',
    skipped: 'Skipped',
    failed: 'Failed',
    elapsed: 'Elapsed time',
    cancel: 'Cancel Analysis',
    workingOnIt: 'Working on it...',
    honestFallbackNote: 'Checking your photo. Step-by-step updates will show shortly.',
    slowWarning: 'Still working. This can take longer on a slow internet connection.',
    timedOut: 'Analysis is taking longer than expected (60s). Please check your connection or retry.',
    retry: 'Retry Analysis',
    useDifferentPhoto: 'Use a different photo',
    retrying: 'Retrying...',
    escHint: 'Press Esc to cancel',
  },
  Marathi: {
    heading: 'तुमच्या फोटोचे विश्लेषण करत आहे',
    subheading: 'आमची प्रणाली तुमच्या पिकाच्या पानांचा फोटो तपासून योग्य सल्ला तयार करत आहे.',
    photoQuality: 'फोटो गुणवत्ता तपासणी',
    cropId: 'पीक ओळख',
    diseaseAnalysis: 'रोग निदान आणि विश्लेषण',
    weatherCheck: 'स्थानिक हवामान तपासणी',
    treatmentAdvice: 'उपचार आणि व्यवस्थापन सल्ला',
    pending: 'प्रतीक्षेत',
    active: 'प्रगतीपथावर',
    done: 'पूर्ण झाले',
    skipped: 'वगळले',
    failed: 'अयशस्वी',
    elapsed: 'वेळ',
    cancel: 'विश्लेषण रद्द करा',
    workingOnIt: 'काम सुरू आहे...',
    honestFallbackNote: 'तुमचा फोटो तपासत आहोत. प्रगती लवकरच दिसेल.',
    slowWarning: 'अजूनही काम सुरू आहे. इंटरनेट मंद असल्यास थोडा जास्त वेळ लागू शकतो.',
    timedOut: 'विश्लेषण वेळेत पूर्ण झाले नाही (६० सेकंद). कृपया इंटरनेट तपासा किंवा पुन्हा प्रयत्न करा.',
    retry: 'पुन्हा प्रयत्न करा',
    useDifferentPhoto: 'दुसरा फोटो वापरा',
    retrying: 'पुन्हा सुरू करत आहे...',
    escHint: 'रद्द करण्यासाठी Esc दाबा',
  },
  Hindi: {
    heading: 'आपकी फोटो का विश्लेषण किया जा रहा है',
    subheading: 'हमारा सहायक आपके पत्ते की फोटो देखकर सलाह तैयार कर रहा है।',
    photoQuality: 'फोटो गुणवत्ता जांच',
    cropId: 'फसल की पहचान',
    diseaseAnalysis: 'रोग निदान और विश्लेषण',
    weatherCheck: 'स्थानीय मौसम जांच',
    treatmentAdvice: 'उपचार और प्रबंधन सलाह',
    pending: 'प्रतीक्षारत',
    active: 'प्रगति पर',
    done: 'पूर्ण हुआ',
    skipped: 'छोड़ा गया',
    failed: 'विफल',
    elapsed: 'बीता समय',
    cancel: 'विश्लेषण रद्द करें',
    workingOnIt: 'काम जारी है...',
    honestFallbackNote: 'आपकी फोटो की जांच हो रही है। प्रगति जल्द दिखाई देगी।',
    slowWarning: 'अभी भी काम जारी है। इंटरनेट धीमा होने पर थोड़ा अधिक समय लग सकता है।',
    timedOut: 'विश्लेषण में अपेक्षा से अधिक समय लग रहा है (60s)। कृपया कनेक्शन जांचें या पुनः प्रयास करें।',
    retry: 'पुनः प्रयास करें',
    useDifferentPhoto: 'दूसरी फोटो चुनें',
    retrying: 'पुनः प्रयास जारी है...',
    escHint: 'रद्द करने के लिए Esc दबाएं',
  },
};

const STAGE_KEYS = {
  photo_quality: 'photoQuality',
  crop_id: 'cropId',
  disease_analysis: 'diseaseAnalysis',
  weather_check: 'weatherCheck',
  treatment_advice: 'treatmentAdvice',
};

export const DiagnosisThinkingModal = ({
  isOpen,
  jobData,
  thumbnailUrl,
  elapsedSeconds = 0,
  onCancel,
  onRetry,
  onUseDifferentPhoto,
  isFallback = false,
  language = 'English',
  errorReason = null,
}) => {
  const modalRef = useRef(null);
  const cancelBtnRef = useRef(null);
  const [prefersReducedMotion, setPrefersReducedMotion] = useState(false);

  const t = TRANSLATIONS[language] || TRANSLATIONS.English;

  // Detect prefers-reduced-motion media query
  useEffect(() => {
    if (typeof window !== 'undefined' && window.matchMedia) {
      const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
      setPrefersReducedMotion(mediaQuery.matches);
      const listener = (e) => setPrefersReducedMotion(e.matches);
      mediaQuery.addEventListener?.('change', listener);
      return () => mediaQuery.removeEventListener?.('change', listener);
    }
  }, []);

  // Accessibility: Focus trap & Escape key listener
  useEffect(() => {
    if (!isOpen) return;

    // Focus cancel button or modal on mount
    const timer = setTimeout(() => {
      cancelBtnRef.current?.focus();
    }, 50);

    const handleKeyDown = (e) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        onCancel?.();
        return;
      }

      if (e.key === 'Tab') {
        const modal = modalRef.current;
        if (!modal) return;
        const focusable = modal.querySelectorAll(
          'button:not([disabled]), [tabindex]:not([tabindex="-1"])'
        );
        if (focusable.length === 0) return;

        const first = focusable[0];
        const last = focusable[focusable.length - 1];

        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => {
      clearTimeout(timer);
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [isOpen, onCancel]);

  if (!isOpen) return null;

  const isTimedOut = elapsedSeconds >= 60 && !errorReason && jobData?.status !== 'completed';
  const showSlowNotice = elapsedSeconds >= 15 && !isTimedOut && !errorReason && jobData?.status !== 'completed';

  const formatElapsed = (sec) => {
    const mins = Math.floor(sec / 60);
    const rem = Math.floor(sec % 60);
    return `${mins}:${rem < 10 ? '0' : ''}${rem}`;
  };

  const stagesList = jobData?.stages || [
    { id: 'photo_quality', state: 'pending', label: t.photoQuality },
    { id: 'crop_id', state: 'pending', label: t.cropId },
    { id: 'disease_analysis', state: 'pending', label: t.diseaseAnalysis },
    { id: 'weather_check', state: 'pending', label: t.weatherCheck },
    { id: 'treatment_advice', state: 'pending', label: t.treatmentAdvice },
  ];

  const currentStageItem = stagesList.find((s) => s.state === 'active') || stagesList.find((s) => s.state === 'failed');
  const liveStatusAnnouncement = currentStageItem
    ? `${t[STAGE_KEYS[currentStageItem.id]] || currentStageItem.label}: ${t[currentStageItem.state] || currentStageItem.state}`
    : t.heading;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="thinking-modal-heading"
      aria-describedby="thinking-modal-status"
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 9999,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: 'rgba(10, 24, 16, 0.65)',
        backdropFilter: 'blur(6px)',
        padding: '1rem',
        animation: prefersReducedMotion ? 'none' : 'fadeIn 0.2s ease-out',
      }}
    >
      {/* Hidden screen-reader live status announcer */}
      <div
        aria-live="polite"
        id="thinking-modal-status"
        style={{
          position: 'absolute',
          width: '1px',
          height: '1px',
          padding: 0,
          margin: '-1px',
          overflow: 'hidden',
          clip: 'rect(0, 0, 0, 0)',
          whiteSpace: 'nowrap',
          border: 0,
        }}
      >
        {liveStatusAnnouncement}
      </div>

      <div
        ref={modalRef}
        className="thinking-modal-sheet"
        style={{
          width: '100%',
          maxWidth: '460px',
          backgroundColor: '#ffffff',
          borderRadius: '24px',
          border: '1.5px solid var(--color-card-border)',
          boxShadow: '0 20px 45px -10px rgba(13, 56, 35, 0.25), 0 0 0 1px rgba(13, 56, 35, 0.05)',
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          maxHeight: '92vh',
        }}
      >
        {/* Header Ribbon */}
        <div
          style={{
            backgroundColor: 'var(--color-cream)',
            borderBottom: '1px solid var(--color-card-border)',
            padding: '1.25rem 1.5rem',
            display: 'flex',
            alignItems: 'center',
            gap: '1rem',
          }}
        >
          {/* Photo Thumbnail */}
          <div
            style={{
              position: 'relative',
              width: '56px',
              height: '56px',
              borderRadius: '14px',
              overflow: 'hidden',
              flexShrink: 0,
              backgroundColor: '#e2e8f0',
              border: '2px solid var(--color-card-border)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            {thumbnailUrl ? (
              <img
                src={thumbnailUrl}
                alt="Submitted leaf thumbnail"
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                }}
              />
            ) : (
              <ImageIcon size={24} color="#64748b" />
            )}
            <div
              style={{
                position: 'absolute',
                bottom: 2,
                right: 2,
                width: '14px',
                height: '14px',
                borderRadius: '50%',
                backgroundColor: 'var(--color-forest)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Sparkles size={8} color="#bbf7d0" />
            </div>
          </div>

          <div style={{ flex: 1, minWidth: 0 }}>
            <h2
              id="thinking-modal-heading"
              style={{
                fontSize: '1.15rem',
                fontWeight: 800,
                color: 'var(--color-forest)',
                margin: '0 0 0.25rem',
                letterSpacing: '-0.01em',
              }}
            >
              {t.heading}
            </h2>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.45rem',
                fontSize: '0.8rem',
                color: 'var(--text-muted)',
                fontWeight: 600,
              }}
            >
              <Clock size={13} color="var(--color-forest)" />
              <span>
                {t.elapsed}: <strong style={{ color: 'var(--color-forest)', fontVariantNumeric: 'tabular-nums' }}>{formatElapsed(elapsedSeconds)}</strong>
              </span>
            </div>
          </div>
        </div>

        {/* Modal Body / Stages */}
        <div
          style={{
            padding: '1.5rem',
            overflowY: 'auto',
            display: 'flex',
            flexDirection: 'column',
            gap: '1rem',
          }}
        >
          {/* Honest Indeterminate Fallback (No fake checkmarks or percentages) */}
          {isFallback ? (
            <div
              style={{
                backgroundColor: 'var(--color-cream)',
                borderRadius: '16px',
                padding: '1.5rem',
                textAlign: 'center',
                border: '1px solid var(--color-card-border)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '0.75rem',
              }}
            >
              {prefersReducedMotion ? (
                <div
                  style={{
                    fontWeight: 700,
                    color: 'var(--color-forest)',
                    fontSize: '1rem',
                  }}
                >
                  {t.workingOnIt}
                </div>
              ) : (
                <div
                  className="honest-spinner"
                  style={{
                    width: '36px',
                    height: '36px',
                    border: '3px solid #dcfce7',
                    borderTopColor: 'var(--color-accent-green)',
                    borderRadius: '50%',
                    animation: 'spin 0.9s linear infinite',
                  }}
                />
              )}
              <div style={{ fontWeight: 700, color: 'var(--color-forest)' }}>
                {t.workingOnIt}
              </div>
              <p
                style={{
                  fontSize: '0.8rem',
                  color: 'var(--text-secondary)',
                  margin: 0,
                  lineHeight: 1.45,
                }}
              >
                {t.honestFallbackNote}
              </p>
            </div>
          ) : (
            /* Real Stage Pipeline List */
            <div
              style={{
                display: 'flex',
                flexDirection: 'column',
                gap: '0.65rem',
              }}
            >
              {stagesList.map((st, idx) => {
                const stageKey = STAGE_KEYS[st.id] || st.id;
                const localizedLabel = t[stageKey] || st.label;

                let iconComponent = null;
                let borderColor = '#f1f5f9';
                let bgColor = '#ffffff';
                let textColor = '#64748b';
                let badgeText = t[st.state] || st.state;
                let badgeBg = '#f1f5f9';
                let badgeColor = '#64748b';

                if (st.state === 'done') {
                  borderColor = '#bbf7d0';
                  bgColor = '#f0fdf4';
                  textColor = 'var(--color-forest)';
                  badgeBg = '#dcfce7';
                  badgeColor = '#15803d';
                  iconComponent = <CheckCircle2 size={18} color="#16a34a" />;
                } else if (st.state === 'active') {
                  borderColor = '#86efac';
                  bgColor = '#f0fdf4';
                  textColor = 'var(--color-forest)';
                  badgeBg = 'var(--color-forest)';
                  badgeColor = '#ffffff';
                  iconComponent = prefersReducedMotion ? (
                    <div
                      style={{
                        width: '16px',
                        height: '16px',
                        borderRadius: '50%',
                        backgroundColor: 'var(--color-accent-green)',
                      }}
                    />
                  ) : (
                    <div
                      style={{
                        width: '16px',
                        height: '16px',
                        border: '2.5px solid #bbf7d0',
                        borderTopColor: 'var(--color-accent-green)',
                        borderRadius: '50%',
                        animation: 'spin 0.8s linear infinite',
                      }}
                    />
                  );
                } else if (st.state === 'skipped') {
                  borderColor = '#e2e8f0';
                  bgColor = '#f8fafc';
                  textColor = '#94a3b8';
                  badgeBg = '#e2e8f0';
                  badgeColor = '#64748b';
                  iconComponent = <MinusCircle size={18} color="#94a3b8" />;
                } else if (st.state === 'failed') {
                  borderColor = '#fecaca';
                  bgColor = '#fef2f2';
                  textColor = '#991b1b';
                  badgeBg = '#fee2e2';
                  badgeColor = '#b91c1c';
                  iconComponent = <XCircle size={18} color="#dc2626" />;
                } else {
                  // pending
                  iconComponent = <Clock size={16} color="#cbd5e1" />;
                }

                return (
                  <div
                    key={st.id}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '0.65rem 0.85rem',
                      borderRadius: '12px',
                      border: `1.5px solid ${borderColor}`,
                      backgroundColor: bgColor,
                      transition: prefersReducedMotion ? 'none' : 'all 0.25s ease',
                      gap: '0.75rem',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', minWidth: 0, flex: 1 }}>
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', width: '20px', flexShrink: 0 }}>
                        {iconComponent}
                      </div>
                      <div style={{ minWidth: 0 }}>
                        <div
                          style={{
                            fontSize: '0.88rem',
                            fontWeight: st.state === 'active' || st.state === 'done' ? 700 : 500,
                            color: textColor,
                            lineHeight: 1.25,
                          }}
                        >
                          {localizedLabel}
                        </div>
                        {st.details && (
                          <div
                            style={{
                              fontSize: '0.74rem',
                              color: st.state === 'failed' ? '#b91c1c' : '#166534',
                              fontWeight: 500,
                              marginTop: '2px',
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {st.details}
                          </div>
                        )}
                      </div>
                    </div>

                    <span
                      style={{
                        fontSize: '0.72rem',
                        fontWeight: 700,
                        padding: '2px 8px',
                        borderRadius: '999px',
                        backgroundColor: badgeBg,
                        color: badgeColor,
                        flexShrink: 0,
                        textTransform: 'capitalize',
                      }}
                    >
                      {badgeText}
                    </span>
                  </div>
                );
              })}
            </div>
          )}

          {/* 15s Slow Warning Alert Box */}
          {showSlowNotice && (
            <div
              style={{
                backgroundColor: '#fffbeb',
                border: '1px solid #fde68a',
                borderRadius: '12px',
                padding: '0.75rem 1rem',
                fontSize: '0.8rem',
                color: '#92400e',
                display: 'flex',
                alignItems: 'flex-start',
                gap: '0.5rem',
                lineHeight: 1.4,
              }}
            >
              <AlertCircle size={16} color="#d97706" style={{ flexShrink: 0, marginTop: '2px' }} />
              <div>{t.slowWarning}</div>
            </div>
          )}

          {/* 60s Timeout Alert Box */}
          {isTimedOut && (
            <div
              style={{
                backgroundColor: '#fef2f2',
                border: '1.5px solid #fca5a5',
                borderRadius: '12px',
                padding: '0.85rem 1rem',
                fontSize: '0.82rem',
                color: '#991b1b',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.65rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.5rem' }}>
                <AlertCircle size={16} color="#dc2626" style={{ flexShrink: 0, marginTop: '2px' }} />
                <div style={{ fontWeight: 600 }}>{t.timedOut}</div>
              </div>
              <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
                <button
                  type="button"
                  className="btn-agri-primary btn-agri-sm"
                  onClick={onRetry}
                  style={{ flex: 1, padding: '0.5rem' }}
                >
                  <RotateCcw size={13} />
                  <span>{t.retry}</span>
                </button>
                <button
                  type="button"
                  className="btn-agri-secondary btn-agri-sm"
                  onClick={onUseDifferentPhoto}
                  style={{ flex: 1, padding: '0.5rem' }}
                >
                  <span>{t.useDifferentPhoto}</span>
                </button>
              </div>
            </div>
          )}

          {/* Specific Rejection / Failure Notice (e.g. Blurry photo or Non-plant) */}
          {errorReason && (
            <div
              style={{
                backgroundColor: '#fef2f2',
                border: '1.5px solid #fca5a5',
                borderRadius: '12px',
                padding: '0.85rem 1rem',
                fontSize: '0.82rem',
                color: '#991b1b',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.5rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.5rem' }}>
                <XCircle size={16} color="#dc2626" style={{ flexShrink: 0, marginTop: '2px' }} />
                <div>
                  <strong style={{ display: 'block', marginBottom: '2px' }}>Analysis Warning</strong>
                  {errorReason}
                </div>
              </div>
              <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
                <button
                  type="button"
                  className="btn-agri-secondary btn-agri-sm"
                  onClick={onUseDifferentPhoto}
                  style={{ width: '100%', padding: '0.5rem' }}
                >
                  <span>{t.useDifferentPhoto}</span>
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer Ribbon with Cancel & Keyboard Hint */}
        <div
          style={{
            backgroundColor: '#f8fafc',
            borderTop: '1px solid var(--color-card-border)',
            padding: '1rem 1.5rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '1rem',
          }}
        >
          <span
            style={{
              fontSize: '0.74rem',
              color: '#94a3b8',
              fontWeight: 500,
            }}
          >
            {t.escHint}
          </span>

          <button
            ref={cancelBtnRef}
            type="button"
            className="btn-agri-secondary btn-agri-sm"
            onClick={onCancel}
            style={{
              padding: '0.55rem 1.15rem',
              fontWeight: 700,
            }}
          >
            {t.cancel}
          </button>
        </div>
      </div>

      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        @keyframes fadeIn {
          from { opacity: 0; transform: scale(0.97); }
          to { opacity: 1; transform: scale(1); }
        }
        @media (max-width: 480px) {
          .thinking-modal-sheet {
            max-width: 100% !important;
            height: 94vh !important;
            border-bottom-left-radius: 0 !important;
            border-bottom-right-radius: 0 !important;
            margin-top: auto !important;
          }
        }
      `}</style>
    </div>
  );
};

export default DiagnosisThinkingModal;

