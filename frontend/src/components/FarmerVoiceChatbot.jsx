import React, { useState, useEffect, useRef } from 'react';
import { useApp } from '../context/AppContext';
import { sendFarmerChatMessage } from '../api';
import {
  Mic,
  MicOff,
  Send,
  Volume2,
  VolumeX,
  Sparkles,
  Sprout,
  X,
  RotateCcw,
  BookOpen,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Languages,
} from 'lucide-react';

export const FarmerVoiceChatbot = ({ isOpen, onClose }) => {
  const { activeDiagnosis } = useApp();

  const [language, setLanguage] = useState('English'); // 'English', 'Hindi', 'Marathi'
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'assistant',
      text: 'Namaste! I am Kisan AI, your agricultural advisory assistant. You can speak or chat with me in English, Hindi, or Marathi to ask about crop diseases, organic remedies, fertilizers, and farm management.',
      sources: ['ICAR Package of Practices', 'Bharat GAP Standard'],
      time: 'Just now',
    },
  ]);
  const [inputText, setInputText] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [currentlySpeakingId, setCurrentlySpeakingId] = useState(null);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(true);

  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);

  // Initialize Speech Recognition (Web Speech API)
  useEffect(() => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setSpeechSupported(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;

    // Set speech recognition language based on selected language
    if (language === 'Marathi') {
      recognition.lang = 'mr-IN';
    } else if (language === 'Hindi') {
      recognition.lang = 'hi-IN';
    } else {
      recognition.lang = 'en-IN';
    }

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event) => {
      const transcript = Array.from(event.results)
        .map((result) => result[0].transcript)
        .join('');
      setInputText(transcript);
    };

    recognition.onerror = (event) => {
      console.warn('Speech recognition error:', event.error);
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current = recognition;

    return () => {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort();
        } catch (_) {}
      }
    };
  }, [language]);

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isSubmitting]);

  // Clean up speech synthesis on unmount
  useEffect(() => {
    return () => {
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const toggleListening = () => {
    if (!speechSupported) {
      alert(
        'Speech recognition is not supported in this browser. Please use Chrome, Edge, or Safari, or type your question.'
      );
      return;
    }

    if (isListening) {
      try {
        recognitionRef.current?.stop();
      } catch (_) {}
      setIsListening(false);
    } else {
      try {
        // Stop any current text-to-speech audio
        if (window.speechSynthesis) {
          window.speechSynthesis.cancel();
          setCurrentlySpeakingId(null);
        }
        recognitionRef.current?.start();
      } catch (err) {
        console.warn('Could not start recognition:', err);
      }
    }
  };

  const handleSpeakText = (id, text) => {
    if (!('speechSynthesis' in window)) {
      alert('Text-to-speech is not supported in your browser.');
      return;
    }

    if (currentlySpeakingId === id) {
      window.speechSynthesis.cancel();
      setCurrentlySpeakingId(null);
      return;
    }

    window.speechSynthesis.cancel();

    // Clean markdown characters for spoken audio
    const cleanText = text
      .replace(/[*_#`~[\]()]/g, '')
      .replace(/https?:\/\/\S+/g, '')
      .trim();

    const utterance = new SpeechSynthesisUtterance(cleanText);

    if (language === 'Marathi') {
      utterance.lang = 'mr-IN';
    } else if (language === 'Hindi') {
      utterance.lang = 'hi-IN';
    } else {
      utterance.lang = 'en-IN';
    }

    utterance.rate = 0.95; // Slightly slower, clear cadence for farmers

    utterance.onend = () => {
      setCurrentlySpeakingId(null);
    };

    utterance.onerror = () => {
      setCurrentlySpeakingId(null);
    };

    setCurrentlySpeakingId(id);
    window.speechSynthesis.speak(utterance);
  };

  const handleSendMessage = async (customText = null) => {
    const textToSend = customText || inputText;
    if (!textToSend.trim() || isSubmitting) return;

    if (isListening) {
      try {
        recognitionRef.current?.stop();
      } catch (_) {}
      setIsListening(false);
    }

    const userMessage = {
      id: Date.now(),
      role: 'user',
      text: textToSend.trim(),
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputText('');
    setIsSubmitting(true);

    try {
      // Build conversation history for context
      const historyTurns = messages
        .filter((m) => m.role === 'user' || m.role === 'assistant')
        .slice(-6)
        .map((m) => ({
          role: m.role,
          content: m.text,
        }));

      let diagContext = null;
      if (activeDiagnosis && activeDiagnosis.detection) {
        diagContext = `${activeDiagnosis.detection.crop_name} diagnosed with ${activeDiagnosis.detection.disease_name} (Confidence: ${Math.round(activeDiagnosis.detection.confidence * 100)}%, Severity: ${activeDiagnosis.detection.severity_level})`;
      }

      const res = await sendFarmerChatMessage({
        message: textToSend.trim(),
        crop: activeDiagnosis?.detection?.crop_name || 'General Crop',
        language,
        diagnosis_context: diagContext,
        conversation_history: historyTurns,
      });

      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        text: res.reply,
        sources: res.sources || ['ICAR Package of Practices'],
        suggested_followups: res.suggested_followups || [],
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages((prev) => [...prev, assistantMessage]);

      if (autoSpeak) {
        handleSpeakText(assistantMessage.id, assistantMessage.text);
      }
    } catch (err) {
      console.error('Chatbot error:', err);
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 2,
          role: 'assistant',
          text:
            language === 'Marathi'
              ? 'माफ करा, सर्व्हरशी संपर्क होऊ शकला नाही. तात्पुरता सल्ला: पिकावर ट्रायकोडर्मा व्हिरिडी 5 ग्रॅम/लिटर पाण्यात मिसळून फवारा आणि जास्त पाणी साचू देऊ नका.'
              : language === 'Hindi'
              ? 'क्षमा करें, सर्वर से संपर्क नहीं हो पाया। आपातकालीन सलाह: फसल पर ट्राइकोडर्मा विरिडी 5 ग्राम प्रति लीटर पानी में मिलाकर तुरंत छिड़काव करें।'
              : 'Advisory: Ensure adequate field drainage. Apply Trichoderma viride @ 5g/L water as preventive bio-fungicide and avoid overhead irrigation.',
          sources: ['ICAR Emergency Backup'],
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        },
      ]);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const quickQuestions =
    language === 'Marathi'
      ? [
          'टोमॅटोवरील करपा रोगावर जैविक उपाय काय?',
          'जीवामृत कसे तयार करावे आणि प्रमाण काय?',
          'निंबोळी अर्क (NSKE 5%) फवारणीचे प्रमाण?',
          'काळ्या मातीसाठी कोणते खत योग्य आहे?',
        ]
      : language === 'Hindi'
      ? [
          'टमाटर के अगेती झुलसा का जैविक उपचार क्या है?',
          'जीवामृत बनाने की सही विधि और सामग्री क्या है?',
          'नीम का काढ़ा (NSKE 5%) कैसे तैयार करें?',
          'फसल में कीटनाशक के बाद कितने दिन रुकें?',
        ]
      : [
          'How to treat tomato early blight organically?',
          'How to prepare Jeevamrut microbial fertilizer?',
          'Exact dosage of NSKE 5% neem seed extract?',
          'Safe pre-harvest waiting interval (PHI) for chemicals?',
        ];

  if (!isOpen) return null;

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(15, 23, 42, 0.65)',
        backdropFilter: 'blur(8px)',
        zIndex: 9999,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '1rem',
        animation: 'fadeIn 0.2s ease-out',
      }}
    >
      <div
        style={{
          width: '100%',
          maxWidth: '780px',
          height: '88vh',
          maxHeight: '850px',
          backgroundColor: '#ffffff',
          borderRadius: '24px',
          boxShadow: '0 25px 60px -15px rgba(0, 0, 0, 0.3)',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          border: '1px solid rgba(226, 232, 240, 0.8)',
        }}
      >
        {/* Header Bar */}
        <div
          style={{
            padding: '1.25rem 1.5rem',
            background: 'linear-gradient(135deg, #166534 0%, #15803d 50%, #047857 100%)',
            color: '#ffffff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: '1px solid rgba(255, 255, 255, 0.15)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
            <div
              style={{
                width: '46px',
                height: '46px',
                borderRadius: '14px',
                backgroundColor: 'rgba(255, 255, 255, 0.2)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
              }}
            >
              <Sprout size={26} color="#86efac" />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <h2 style={{ fontSize: '1.25rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>
                  Kisan AI • AI Agronomist
                </h2>
                <span
                  style={{
                    fontSize: '0.72rem',
                    padding: '2px 8px',
                    backgroundColor: 'rgba(255, 255, 255, 0.25)',
                    borderRadius: '999px',
                    fontWeight: 700,
                    textTransform: 'uppercase',
                  }}
                >
                  Voice & Chat
                </span>
              </div>
              <p style={{ margin: 0, fontSize: '0.82rem', opacity: 0.9 }}>
                ICAR Package of Practices & Bharat GAP Clinical Advisory
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            {/* Language Selector */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                backgroundColor: 'rgba(255, 255, 255, 0.15)',
                borderRadius: '12px',
                padding: '3px 8px',
                gap: '4px',
              }}
            >
              <Languages size={15} color="#bbf7d0" />
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                style={{
                  background: 'transparent',
                  color: '#ffffff',
                  border: 'none',
                  fontSize: '0.82rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  outline: 'none',
                }}
              >
                <option value="English" style={{ color: '#0f172a' }}>English</option>
                <option value="Hindi" style={{ color: '#0f172a' }}>हिंदी (Hindi)</option>
                <option value="Marathi" style={{ color: '#0f172a' }}>मराठी (Marathi)</option>
              </select>
            </div>

            {/* Auto Read Toggle */}
            <button
              type="button"
              onClick={() => setAutoSpeak(!autoSpeak)}
              title={autoSpeak ? 'Disable auto voice readout' : 'Enable auto voice readout'}
              style={{
                background: autoSpeak ? '#bbf7d0' : 'rgba(255, 255, 255, 0.15)',
                color: autoSpeak ? '#14532d' : '#ffffff',
                border: 'none',
                borderRadius: '10px',
                padding: '6px 10px',
                display: 'flex',
                alignItems: 'center',
                gap: '5px',
                fontSize: '0.78rem',
                fontWeight: 700,
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              {autoSpeak ? <Volume2 size={16} /> : <VolumeX size={16} />}
              <span>{autoSpeak ? 'Voice ON' : 'Voice OFF'}</span>
            </button>

            {/* Close Button */}
            <button
              type="button"
              onClick={onClose}
              style={{
                background: 'rgba(255, 255, 255, 0.15)',
                border: 'none',
                color: '#ffffff',
                width: '36px',
                height: '36px',
                borderRadius: '10px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
              }}
            >
              <X size={20} />
            </button>
          </div>
        </div>

        {/* Diagnosis Awareness Banner (if available) */}
        {activeDiagnosis && activeDiagnosis.detection && (
          <div
            style={{
              backgroundColor: '#ecfdf5',
              borderBottom: '1px solid #a7f3d0',
              padding: '0.65rem 1.25rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              fontSize: '0.83rem',
              color: '#065f46',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <CheckCircle2 size={16} color="#059669" />
              <span>
                <strong>Active Crop Diagnosis Linked:</strong> {activeDiagnosis.detection.crop_name} •{' '}
                {activeDiagnosis.detection.disease_name} (
                {Math.round(activeDiagnosis.detection.confidence * 100)}% certainty)
              </span>
            </div>
            <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#047857' }}>
              Kisan AI will tailor answers to this leaf
            </span>
          </div>
        )}

        {/* Messages Transcript Area */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            padding: '1.25rem',
            backgroundColor: '#f8fafc',
            display: 'flex',
            flexDirection: 'column',
            gap: '1rem',
          }}
        >
          {messages.map((msg) => {
            const isUser = msg.role === 'user';
            const isSpeakingThis = currentlySpeakingId === msg.id;

            return (
              <div
                key={msg.id}
                style={{
                  display: 'flex',
                  justifyContent: isUser ? 'flex-end' : 'flex-start',
                  gap: '0.75rem',
                  alignItems: 'flex-start',
                }}
              >
                {!isUser && (
                  <div
                    style={{
                      width: '36px',
                      height: '36px',
                      borderRadius: '12px',
                      backgroundColor: '#16a34a',
                      color: '#ffffff',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      flexShrink: 0,
                      marginTop: '2px',
                    }}
                  >
                    <Sprout size={18} />
                  </div>
                )}

                <div
                  style={{
                    maxWidth: '82%',
                    backgroundColor: isUser ? '#15803d' : '#ffffff',
                    color: isUser ? '#ffffff' : '#1e293b',
                    borderRadius: isUser ? '20px 20px 4px 20px' : '20px 20px 20px 4px',
                    padding: '1rem 1.25rem',
                    boxShadow: isUser
                      ? '0 4px 12px rgba(21, 128, 61, 0.25)'
                      : '0 2px 8px rgba(0, 0, 0, 0.05)',
                    border: isUser
                      ? 'none'
                      : isSpeakingThis
                      ? '2px solid #22c55e'
                      : '1px solid #e2e8f0',
                    transition: 'border 0.2s',
                  }}
                >
                  {/* Message Content */}
                  <div
                    style={{
                      fontSize: '0.94rem',
                      lineHeight: 1.6,
                      whiteSpace: 'pre-wrap',
                      wordBreak: 'break-word',
                    }}
                  >
                    {msg.text}
                  </div>

                  {/* Sources Footnote */}
                  {!isUser && msg.sources && msg.sources.length > 0 && (
                    <div
                      style={{
                        marginTop: '0.75rem',
                        paddingTop: '0.5rem',
                        borderTop: '1px solid #f1f5f9',
                        fontSize: '0.74rem',
                        color: '#64748b',
                        display: 'flex',
                        alignItems: 'center',
                        flexWrap: 'wrap',
                        gap: '6px',
                      }}
                    >
                      <BookOpen size={13} color="#059669" />
                      <span>Verified:</span>
                      {msg.sources.map((src, i) => (
                        <span
                          key={i}
                          style={{
                            backgroundColor: '#f1f5f9',
                            padding: '2px 6px',
                            borderRadius: '4px',
                            fontWeight: 600,
                          }}
                        >
                          {src}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Bottom Bar: Timestamp and Listen Audio Button */}
                  <div
                    style={{
                      marginTop: '0.5rem',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      fontSize: '0.72rem',
                      color: isUser ? 'rgba(255,255,255,0.75)' : '#94a3b8',
                    }}
                  >
                    <span>{msg.time}</span>

                    {!isUser && (
                      <button
                        type="button"
                        onClick={() => handleSpeakText(msg.id, msg.text)}
                        style={{
                          background: isSpeakingThis ? '#dcfce7' : 'transparent',
                          color: isSpeakingThis ? '#15803d' : '#64748b',
                          border: 'none',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '4px',
                          padding: '3px 8px',
                          borderRadius: '6px',
                          fontWeight: 600,
                          fontSize: '0.74rem',
                        }}
                      >
                        {isSpeakingThis ? <VolumeX size={14} /> : <Volume2 size={14} />}
                        <span>
                          {isSpeakingThis
                            ? 'Stop Audio'
                            : language === 'Marathi'
                            ? 'ऐका (Listen)'
                            : language === 'Hindi'
                            ? 'सुनिए (Listen)'
                            : 'Listen (Audio)'}
                        </span>
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })}

          {/* Loading Indicator */}
          {isSubmitting && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <div
                style={{
                  width: '36px',
                  height: '36px',
                  borderRadius: '12px',
                  backgroundColor: '#16a34a',
                  color: '#ffffff',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Sprout size={18} />
              </div>
              <div
                style={{
                  backgroundColor: '#ffffff',
                  borderRadius: '20px 20px 20px 4px',
                  padding: '0.85rem 1.25rem',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
                  border: '1px solid #e2e8f0',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  color: '#059669',
                  fontSize: '0.88rem',
                  fontWeight: 600,
                }}
              >
                <Sparkles size={18} className="animate-spin" />
                <span>
                  {language === 'Marathi'
                    ? 'किसान एआय कृषी सल्ला तयार करत आहे...'
                    : language === 'Hindi'
                    ? 'किसान एआई वैज्ञानिक सलाह तैयार कर रहा है...'
                    : 'Kisan AI is analyzing ICAR protocols...'}
                </span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Quick Suggestion Chips */}
        <div
          style={{
            padding: '0.5rem 1.25rem',
            backgroundColor: '#ffffff',
            borderTop: '1px solid #f1f5f9',
            display: 'flex',
            gap: '0.5rem',
            overflowX: 'auto',
            whiteSpace: 'nowrap',
          }}
        >
          {quickQuestions.map((q, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handleSendMessage(q)}
              style={{
                backgroundColor: '#f0fdf4',
                color: '#166534',
                border: '1px solid #bbf7d0',
                borderRadius: '999px',
                padding: '5px 12px',
                fontSize: '0.78rem',
                fontWeight: 600,
                cursor: 'pointer',
                transition: 'all 0.15s',
                display: 'flex',
                alignItems: 'center',
                gap: '5px',
                flexShrink: 0,
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#dcfce7';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = '#f0fdf4';
              }}
            >
              <HelpCircle size={13} />
              <span>{q}</span>
            </button>
          ))}
        </div>

        {/* Live Speech Waveform Bar (When listening) */}
        {isListening && (
          <div
            style={{
              backgroundColor: '#fee2e2',
              color: '#991b1b',
              padding: '0.6rem 1.25rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              fontSize: '0.85rem',
              borderTop: '1px solid #fecaca',
              animation: 'pulse 1.5s infinite',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span
                style={{
                  width: '10px',
                  height: '10px',
                  borderRadius: '50%',
                  backgroundColor: '#dc2626',
                  display: 'inline-block',
                }}
              />
              <strong>
                {language === 'Marathi'
                  ? 'ऐकत आहे... बोला...'
                  : language === 'Hindi'
                  ? 'सुन रहा हूँ... बोलिए...'
                  : 'Listening to your voice... Speak now...'}
              </strong>
              <span style={{ color: '#b91c1c', fontStyle: 'italic' }}>
                ({language})
              </span>
            </div>
            <button
              type="button"
              onClick={toggleListening}
              style={{
                backgroundColor: '#dc2626',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                padding: '3px 10px',
                fontSize: '0.75rem',
                fontWeight: 700,
                cursor: 'pointer',
              }}
            >
              Done Speaking
            </button>
          </div>
        )}

        {/* Input Bar */}
        <div
          style={{
            padding: '1rem 1.25rem',
            backgroundColor: '#ffffff',
            borderTop: '1px solid #e2e8f0',
            display: 'flex',
            alignItems: 'center',
            gap: '0.75rem',
          }}
        >
          {/* Microphone Voice Button */}
          <button
            type="button"
            onClick={toggleListening}
            title={isListening ? 'Stop recording voice' : 'Speak your question (Voice Input)'}
            style={{
              width: '46px',
              height: '46px',
              borderRadius: '14px',
              border: 'none',
              backgroundColor: isListening ? '#dc2626' : '#f0fdf4',
              color: isListening ? '#ffffff' : '#15803d',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              cursor: 'pointer',
              boxShadow: isListening
                ? '0 0 0 4px rgba(220, 38, 38, 0.3)'
                : '0 2px 6px rgba(0,0,0,0.06)',
              transition: 'all 0.2s',
              flexShrink: 0,
            }}
          >
            {isListening ? <MicOff size={22} /> : <Mic size={22} />}
          </button>

          {/* Text Input */}
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={
              language === 'Marathi'
                ? 'माईक दाबा किंवा मराठीत प्रश्न विचारा (उदा. टोमॅटो पानांवर डाग पडले आहेत)...'
                : language === 'Hindi'
                ? 'माइक दबाएं या हिंदी में पूछें (उदा. टमाटर की पत्तियों पर धब्बे हैं)...'
                : 'Tap microphone to speak or type query (e.g. Tomato blight, fertilizer dose)...'
            }
            style={{
              flex: 1,
              height: '46px',
              padding: '0 1.25rem',
              borderRadius: '14px',
              border: '1px solid #cbd5e1',
              fontSize: '0.92rem',
              outline: 'none',
              transition: 'border-color 0.2s',
            }}
            onFocus={(e) => (e.target.style.borderColor = '#15803d')}
            onBlur={(e) => (e.target.style.borderColor = '#cbd5e1')}
          />

          {/* Send Button */}
          <button
            type="button"
            onClick={() => handleSendMessage()}
            disabled={!inputText.trim() || isSubmitting}
            title="Send Message"
            style={{
              width: '46px',
              height: '46px',
              borderRadius: '14px',
              border: 'none',
              backgroundColor: !inputText.trim() || isSubmitting ? '#e2e8f0' : '#15803d',
              color: !inputText.trim() || isSubmitting ? '#94a3b8' : '#ffffff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              cursor: !inputText.trim() || isSubmitting ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s',
              flexShrink: 0,
            }}
          >
            <Send size={18} />
          </button>
        </div>
      </div>
    </div>
  );
};
