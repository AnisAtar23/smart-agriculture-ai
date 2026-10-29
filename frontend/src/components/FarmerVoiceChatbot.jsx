import React, { useState, useEffect, useRef } from 'react';
import { useApp } from '../context/AppContext';
import {
  sendFarmerChatMessage,
  transcribeAudio,
  sendVoiceChat,
  sendFieldInterviewTurn,
} from '../api';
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
  ClipboardList,
  ShieldCheck,
  Check,
  Radio,
} from 'lucide-react';

export const FarmerVoiceChatbot = ({ isOpen, onClose }) => {
  const { activeDiagnosis, setActiveTab } = useApp();

  // Mode: 'chat' (Standard Advisory) vs 'interview' (Structured Field Intake)
  const [activeMode, setActiveMode] = useState('chat');
  const [language, setLanguage] = useState('English'); // 'English', 'Hindi', 'Marathi'
  const [sessionId, setSessionId] = useState(() => 'sess_' + Math.random().toString(36).substring(2, 11));

  // Chat conversation state
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'assistant',
      text: 'Namaste! I am Kisan AI, your agricultural advisory assistant. You can speak or chat with me in English, Hindi, or Marathi to ask about crop diseases, organic remedies, fertilizers, and farm management.',
      audio_hint: 'Namaste! I am Kisan AI, your agricultural advisory assistant. How can I help with your crop today?',
      sources: ['ICAR Package of Practices', 'Bharat GAP Standard'],
      time: 'Just now',
    },
  ]);
  const [inputText, setInputText] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [transcriptionNotice, setTranscriptionNotice] = useState(null);

  // Audio Recording & Speech State
  const [isListening, setIsListening] = useState(false);
  const [micError, setMicError] = useState(null);
  const [currentlySpeakingId, setCurrentlySpeakingId] = useState(null);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(true);

  // Field Interview State
  const [interviewConsent, setInterviewConsent] = useState(false);
  const [interviewState, setInterviewState] = useState({
    crop: null,
    crop_stage: null,
    land_area: null,
    irrigation_type: null,
    soil_type: null,
    symptom_onset_days: null,
    symptom_spread_pct: null,
    recent_sprays: null,
    observed_weather: null,
    is_complete: false,
  });

  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  // Check Web Speech API availability
  useEffect(() => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setSpeechSupported(false);
    }
  }, []);

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isSubmitting, isTranscribing]);

  // Clean up speech synthesis & recorders on unmount
  useEffect(() => {
    return () => {
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort();
        } catch (_) {}
      }
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
        try {
          mediaRecorderRef.current.stop();
        } catch (_) {}
      }
    };
  }, []);

  // ---------------------------------------------------------------------------
  // Voice Recording with MediaRecorder + Groq Whisper Fallback
  // ---------------------------------------------------------------------------

  const startRecording = async () => {
    setMicError(null);
    setTranscriptionNotice(null);

    // Stop current TTS
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
      setCurrentlySpeakingId(null);
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      audioChunksRef.current = [];

      let mimeType = 'audio/webm';
      if (!MediaRecorder.isTypeSupported('audio/webm')) {
        if (MediaRecorder.isTypeSupported('audio/mp4')) {
          mimeType = 'audio/mp4';
        } else {
          mimeType = '';
        }
      }

      const recorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      recorder.onstop = async () => {
        // Stop audio tracks to release microphone
        stream.getTracks().forEach((track) => track.stop());

        if (audioChunksRef.current.length > 0) {
          const audioBlob = new Blob(audioChunksRef.current, { type: mimeType || 'audio/webm' });
          await handleSendAudioToWhisper(audioBlob);
        }
      };

      mediaRecorderRef.current = recorder;
      recorder.start(250); // Slice every 250ms
      setIsListening(true);

      // Also start Web Speech API for instantaneous interim preview if available
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRecognition) {
        try {
          const recognition = new SpeechRecognition();
          recognition.continuous = true;
          recognition.interimResults = true;
          recognition.lang = language === 'Marathi' ? 'mr-IN' : language === 'Hindi' ? 'hi-IN' : 'en-IN';

          recognition.onresult = (event) => {
            const transcript = Array.from(event.results)
              .map((res) => res[0].transcript)
              .join('');
            if (transcript.trim()) {
              setInputText(transcript);
            }
          };

          recognition.onerror = (e) => {
            console.warn('Web Speech interim error (will rely on Groq Whisper):', e.error);
          };

          recognition.start();
          recognitionRef.current = recognition;
        } catch (recErr) {
          console.warn('Could not start Web Speech preview:', recErr);
        }
      }
    } catch (err) {
      console.error('Microphone access failed:', err);
      setIsListening(false);
      setMicError(
        language === 'Marathi'
          ? 'मायक्रोफोन परवानगी नाकारली गेली आहे. कृपया ब्राउझर सेटिंग्जमध्ये मायक्रोफोन सुरू करा किंवा खाली टाइप करा.'
          : language === 'Hindi'
          ? 'माइक्रोफ़ोन एक्सेस अस्वीकृत कर दिया गया है। कृपया ब्राउज़र सेटिंग्स में अनुमति दें या नीचे टाइप करें।'
          : 'Microphone permission was denied. Please allow microphone in browser settings or type your question.'
      );
    }
  };

  const stopRecording = () => {
    setIsListening(false);

    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch (_) {}
      recognitionRef.current = null;
    }

    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      try {
        mediaRecorderRef.current.stop();
      } catch (err) {
        console.error('Error stopping MediaRecorder:', err);
      }
    }
  };

  const toggleListening = () => {
    if (isListening) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const handleSendAudioToWhisper = async (audioBlob) => {
    setIsTranscribing(true);
    try {
      const formData = new FormData();
      formData.append('file', audioBlob, 'farmer_speech.webm');
      formData.append('language_hint', language === 'Marathi' ? 'mr' : language === 'Hindi' ? 'hi' : 'en');

      const result = await transcribeAudio(formData);
      if (result && result.text) {
        setInputText(result.text.trim());
        setTranscriptionNotice(
          language === 'Marathi'
            ? `✓ व्हिस्पर द्वारे अचूक ऐकले (${result.language_name}) - पाठवण्यापूर्वी तपासा किंवा बदला`
            : language === 'Hindi'
            ? `✓ व्हिस्पर द्वारा सटीक ट्रांसक्रिप्ट (${result.language_name}) - भेजने से पहले जांचें या बदलें`
            : `✓ Transcribed via Groq Whisper (${result.language_name}) - you can edit before sending`
        );
      }
    } catch (err) {
      console.warn('Backend Whisper transcription fallback error:', err);
      // If Web Speech API already captured text, keep it; otherwise show helpful message
      if (!inputText.trim()) {
        setTranscriptionNotice('Could not reach Whisper server. You can type your question directly.');
      }
    } finally {
      setIsTranscribing(false);
    }
  };

  // ---------------------------------------------------------------------------
  // Text-To-Speech Playback with Server Clean Audio Hint
  // ---------------------------------------------------------------------------

  const handleSpeakText = (id, text, audioHint = null) => {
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

    // Use clean server audioHint if present, otherwise strip markdown/emojis
    let spoken = audioHint || text;
    spoken = spoken
      .replace(/[*_#`~[\]()]/g, '')
      .replace(/https?:\/\/\S+/g, '')
      .trim();

    const utterance = new SpeechSynthesisUtterance(spoken);
    utterance.lang = language === 'Marathi' ? 'mr-IN' : language === 'Hindi' ? 'hi-IN' : 'en-IN';
    utterance.rate = 0.95;

    utterance.onend = () => setCurrentlySpeakingId(null);
    utterance.onerror = () => setCurrentlySpeakingId(null);

    setCurrentlySpeakingId(id);
    window.speechSynthesis.speak(utterance);
  };

  // ---------------------------------------------------------------------------
  // Message Submissions (Advisory Chat vs Field Interview)
  // ---------------------------------------------------------------------------

  const handleSendMessage = async (customText = null) => {
    const textToSend = customText || inputText;
    if (!textToSend.trim() || isSubmitting) return;

    if (isListening) {
      stopRecording();
    }

    setTranscriptionNotice(null);
    setMicError(null);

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
      if (activeMode === 'interview') {
        // Field Interview Mode
        const interviewRes = await sendFieldInterviewTurn({
          session_id: sessionId,
          user_input: textToSend.trim(),
          current_interview: interviewState,
          language,
          consent_given: interviewConsent,
        });

        if (interviewRes.interview_state) {
          setInterviewState(interviewRes.interview_state);
        }

        const botReply = {
          id: Date.now() + 1,
          role: 'assistant',
          text: interviewRes.reply,
          audio_hint: interviewRes.audio_hint,
          is_interview: true,
          is_complete: interviewRes.is_complete,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };

        setMessages((prev) => [...prev, botReply]);

        if (autoSpeak) {
          handleSpeakText(botReply.id, botReply.text, botReply.audio_hint);
        }
      } else {
        // Standard Advisory Chat Mode
        const historyTurns = messages
          .filter((m) => m.role === 'user' || m.role === 'assistant')
          .slice(-6)
          .map((m) => ({ role: m.role, content: m.text }));

        let diagContext = null;
        if (activeDiagnosis && activeDiagnosis.detection) {
          diagContext = `${activeDiagnosis.detection.crop_name} diagnosed with ${activeDiagnosis.detection.disease_name} (Confidence: ${Math.round(activeDiagnosis.detection.confidence * 100)}%, Severity: ${activeDiagnosis.detection.severity_level})`;
        }

        const res = await sendFarmerChatMessage({
          message: textToSend.trim(),
          session_id: sessionId,
          crop: activeDiagnosis?.detection?.crop_name || interviewState.crop || 'General Crop',
          language,
          diagnosis_context: diagContext,
          conversation_history: historyTurns,
        });

        const botReply = {
          id: Date.now() + 1,
          role: 'assistant',
          text: res.reply,
          audio_hint: res.audio_hint,
          sources: res.sources || ['ICAR Package of Practices'],
          suggested_followups: res.suggested_followups || [],
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };

        setMessages((prev) => [...prev, botReply]);

        if (autoSpeak) {
          handleSpeakText(botReply.id, botReply.text, botReply.audio_hint);
        }
      }
    } catch (err) {
      console.error('Chat error:', err);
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

  const handleResetSession = () => {
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
    setSessionId('sess_' + Math.random().toString(36).substring(2, 11));
    setInterviewState({
      crop: null,
      crop_stage: null,
      land_area: null,
      irrigation_type: null,
      soil_type: null,
      symptom_onset_days: null,
      symptom_spread_pct: null,
      recent_sprays: null,
      observed_weather: null,
      is_complete: false,
    });
    setMessages([
      {
        id: Date.now(),
        role: 'assistant',
        text:
          language === 'Marathi'
            ? 'नमस्कार! मी किसान एआय आहे. नवीन संभाषण सुरू केले आहे. आपण पिकाविषयी विचारू शकता किंवा पीक पाहणी मुलाखत सुरू करू शकता.'
            : language === 'Hindi'
            ? 'नमस्ते! मैं किसान एआई हूँ। नया सत्र शुरू किया गया है। आप अपनी फसल के बारे में पूछ सकते हैं।'
            : 'Session refreshed. Kisan AI is ready to assist you. Ask a question or start a field interview.',
        time: 'Just now',
      },
    ]);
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
          maxWidth: '820px',
          height: '90vh',
          maxHeight: '880px',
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
            padding: '1rem 1.5rem',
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
                width: '44px',
                height: '44px',
                borderRadius: '14px',
                backgroundColor: 'rgba(255, 255, 255, 0.2)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
              }}
            >
              <Sprout size={24} color="#86efac" />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <h2 style={{ fontSize: '1.2rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>
                  Kisan AI • AI Agronomist
                </h2>
                <span
                  style={{
                    fontSize: '0.7rem',
                    padding: '2px 8px',
                    backgroundColor: 'rgba(255, 255, 255, 0.25)',
                    borderRadius: '999px',
                    fontWeight: 700,
                    textTransform: 'uppercase',
                  }}
                >
                  Whisper Voice
                </span>
              </div>
              <p style={{ margin: 0, fontSize: '0.8rem', opacity: 0.9 }}>
                ICAR Package of Practices & Bharat GAP Clinical Advisory
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            {/* Mode Switcher */}
            <div
              style={{
                display: 'flex',
                backgroundColor: 'rgba(0, 0, 0, 0.2)',
                borderRadius: '10px',
                padding: '2px',
              }}
            >
              <button
                type="button"
                onClick={() => setActiveMode('chat')}
                style={{
                  background: activeMode === 'chat' ? '#ffffff' : 'transparent',
                  color: activeMode === 'chat' ? '#166534' : '#ffffff',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '4px 10px',
                  fontSize: '0.75rem',
                  fontWeight: 700,
                  cursor: 'pointer',
                  transition: 'all 0.15s',
                }}
              >
                Advisory Chat
              </button>
              <button
                type="button"
                onClick={() => setActiveMode('interview')}
                style={{
                  background: activeMode === 'interview' ? '#ffffff' : 'transparent',
                  color: activeMode === 'interview' ? '#166534' : '#ffffff',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '4px 10px',
                  fontSize: '0.75rem',
                  fontWeight: 700,
                  cursor: 'pointer',
                  transition: 'all 0.15s',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                }}
              >
                <ClipboardList size={13} />
                <span>Field Intake</span>
              </button>
            </div>

            {/* Language Selector */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                backgroundColor: 'rgba(255, 255, 255, 0.15)',
                borderRadius: '10px',
                padding: '3px 8px',
                gap: '4px',
              }}
            >
              <Languages size={14} color="#bbf7d0" />
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                style={{
                  background: 'transparent',
                  color: '#ffffff',
                  border: 'none',
                  fontSize: '0.78rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  outline: 'none',
                }}
              >
                <option value="English" style={{ color: '#0f172a' }}>English</option>
                <option value="Hindi" style={{ color: '#0f172a' }}>हिंदी</option>
                <option value="Marathi" style={{ color: '#0f172a' }}>मराठी</option>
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
                padding: '5px 8px',
                display: 'flex',
                alignItems: 'center',
                gap: '4px',
                fontSize: '0.75rem',
                fontWeight: 700,
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              {autoSpeak ? <Volume2 size={15} /> : <VolumeX size={15} />}
              <span>{autoSpeak ? 'ON' : 'OFF'}</span>
            </button>

            {/* Reset */}
            <button
              type="button"
              onClick={handleResetSession}
              title="New Conversation"
              style={{
                background: 'rgba(255, 255, 255, 0.15)',
                border: 'none',
                color: '#ffffff',
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
              }}
            >
              <RotateCcw size={15} />
            </button>

            {/* Close */}
            <button
              type="button"
              onClick={onClose}
              style={{
                background: 'rgba(255, 255, 255, 0.15)',
                border: 'none',
                color: '#ffffff',
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
              }}
            >
              <X size={18} />
            </button>
          </div>
        </div>

        {/* Diagnosis Awareness Banner (if available) */}
        {activeDiagnosis && activeDiagnosis.detection && (
          <div
            style={{
              backgroundColor: '#ecfdf5',
              borderBottom: '1px solid #a7f3d0',
              padding: '0.5rem 1.25rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              fontSize: '0.8rem',
              color: '#065f46',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <CheckCircle2 size={15} color="#059669" />
              <span>
                <strong>Diagnosis Linked:</strong> {activeDiagnosis.detection.crop_name} •{' '}
                {activeDiagnosis.detection.disease_name} (
                {Math.round(activeDiagnosis.detection.confidence * 100)}% certainty)
              </span>
            </div>
            <span style={{ fontSize: '0.72rem', fontWeight: 600, color: '#047857' }}>
              Advisories calibrated to this sample
            </span>
          </div>
        )}

        {/* Field Intake Progress Header (Active when in interview mode) */}
        {activeMode === 'interview' && (
          <div
            style={{
              backgroundColor: '#f8fafc',
              borderBottom: '1px solid #e2e8f0',
              padding: '0.65rem 1.25rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
              <span style={{ fontSize: '0.8rem', fontWeight: 700, color: '#334155' }}>
                Field Context Intake (पीक पाहणी नोंद):
              </span>
              <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.75rem', color: '#475569', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={interviewConsent}
                  onChange={(e) => setInterviewConsent(e.target.checked)}
                />
                <ShieldCheck size={14} color={interviewConsent ? '#15803d' : '#64748b'} />
                <span>Save anonymized crop context (Consent)</span>
              </label>
            </div>
            <div style={{ display: 'flex', gap: '8px', overflowX: 'auto', paddingBottom: '2px' }}>
              <span
                style={{
                  fontSize: '0.72rem',
                  padding: '3px 8px',
                  borderRadius: '6px',
                  backgroundColor: interviewState.crop ? '#dcfce7' : '#f1f5f9',
                  color: interviewState.crop ? '#15803d' : '#64748b',
                  fontWeight: 600,
                }}
              >
                Crop: {interviewState.crop || 'Pending...'}
              </span>
              <span
                style={{
                  fontSize: '0.72rem',
                  padding: '3px 8px',
                  borderRadius: '6px',
                  backgroundColor: interviewState.symptom_onset_days !== null ? '#dcfce7' : '#f1f5f9',
                  color: interviewState.symptom_onset_days !== null ? '#15803d' : '#64748b',
                  fontWeight: 600,
                }}
              >
                Onset: {interviewState.symptom_onset_days !== null ? `${interviewState.symptom_onset_days}d ago` : 'Pending...'}
              </span>
              <span
                style={{
                  fontSize: '0.72rem',
                  padding: '3px 8px',
                  borderRadius: '6px',
                  backgroundColor: interviewState.symptom_spread_pct !== null ? '#dcfce7' : '#f1f5f9',
                  color: interviewState.symptom_spread_pct !== null ? '#15803d' : '#64748b',
                  fontWeight: 600,
                }}
              >
                Spread: {interviewState.symptom_spread_pct !== null ? `${interviewState.symptom_spread_pct}%` : 'Pending...'}
              </span>
              <span
                style={{
                  fontSize: '0.72rem',
                  padding: '3px 8px',
                  borderRadius: '6px',
                  backgroundColor: interviewState.crop_stage ? '#dcfce7' : '#f1f5f9',
                  color: interviewState.crop_stage ? '#15803d' : '#64748b',
                  fontWeight: 600,
                }}
              >
                Stage: {interviewState.crop_stage || 'Pending...'}
              </span>
              {interviewState.is_complete && (
                <span
                  style={{
                    fontSize: '0.72rem',
                    padding: '3px 8px',
                    borderRadius: '6px',
                    backgroundColor: '#16a34a',
                    color: '#ffffff',
                    fontWeight: 700,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                  }}
                >
                  <Check size={12} /> Ready for Diagnosis
                </span>
              )}
            </div>
          </div>
        )}

        {/* Microphone Access Error Alert */}
        {micError && (
          <div
            style={{
              backgroundColor: '#fef2f2',
              color: '#991b1b',
              padding: '0.6rem 1.25rem',
              fontSize: '0.82rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              borderBottom: '1px solid #fee2e2',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <AlertCircle size={16} />
              <span>{micError}</span>
            </div>
            <button
              type="button"
              onClick={() => setMicError(null)}
              style={{ background: 'transparent', border: 'none', color: '#991b1b', cursor: 'pointer' }}
            >
              <X size={14} />
            </button>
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
                        onClick={() => handleSpeakText(msg.id, msg.text, msg.audio_hint)}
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

          {/* Whisper Transcribing Spinner */}
          {isTranscribing && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <div
                style={{
                  width: '36px',
                  height: '36px',
                  borderRadius: '12px',
                  backgroundColor: '#0284c7',
                  color: '#ffffff',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Radio size={18} />
              </div>
              <div
                style={{
                  backgroundColor: '#ffffff',
                  borderRadius: '20px 20px 20px 4px',
                  padding: '0.75rem 1.25rem',
                  border: '1px solid #bae6fd',
                  color: '#0369a1',
                  fontSize: '0.85rem',
                  fontWeight: 600,
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                }}
              >
                <Sparkles size={16} className="animate-spin" />
                <span>
                  {language === 'Marathi'
                    ? 'व्हिस्पर ऑडिओचे शब्दात रूपांतर करत आहे...'
                    : language === 'Hindi'
                    ? 'व्हिस्पर आपकी आवाज़ को प्रोसेस कर रहा है...'
                    : 'Groq Whisper is transcribing your speech...'}
                </span>
              </div>
            </div>
          )}

          {/* Submitting LLM Indicator */}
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

        {/* Quick Suggestion Chips (in chat mode) */}
        {activeMode === 'chat' && (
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
                onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#dcfce7')}
                onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = '#f0fdf4')}
              >
                <HelpCircle size={13} />
                <span>{q}</span>
              </button>
            ))}
          </div>
        )}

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
              <span style={{ color: '#b91c1c', fontStyle: 'italic' }}>({language})</span>
            </div>
            <button
              type="button"
              onClick={stopRecording}
              style={{
                backgroundColor: '#dc2626',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                padding: '4px 12px',
                fontSize: '0.75rem',
                fontWeight: 700,
                cursor: 'pointer',
              }}
            >
              Done Speaking
            </button>
          </div>
        )}

        {/* Whisper Transcribe Notice Banner (Editable prompt) */}
        {transcriptionNotice && !isListening && (
          <div
            style={{
              backgroundColor: '#eff6ff',
              color: '#1e40af',
              padding: '0.4rem 1.25rem',
              fontSize: '0.78rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              borderTop: '1px solid #dbeafe',
            }}
          >
            <span>{transcriptionNotice}</span>
            <button
              type="button"
              onClick={() => setTranscriptionNotice(null)}
              style={{ background: 'transparent', border: 'none', color: '#1e40af', cursor: 'pointer' }}
            >
              <X size={12} />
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

          {/* Text Input with live transcript preview & editing */}
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={
              activeMode === 'interview'
                ? language === 'Marathi'
                  ? 'पीक, लक्षणे, किंवा दिवसांची संख्या सांगा (उदा. ऊस, ३ दिवसांपूर्वी, २५% प्रादुर्भाव)...'
                  : language === 'Hindi'
                  ? 'फसल, लक्षण, या दिनों की संख्या बताएं (उदा. गन्ना, ३ दिन पहले, २५% असर)...'
                  : 'State crop, days since symptoms, or % spread (e.g. Sugarcane, 3 days ago, 25%)...'
                : language === 'Marathi'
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
            disabled={!inputText.trim() || isSubmitting || isTranscribing}
            title="Send Message"
            style={{
              width: '46px',
              height: '46px',
              borderRadius: '14px',
              border: 'none',
              backgroundColor: !inputText.trim() || isSubmitting || isTranscribing ? '#e2e8f0' : '#15803d',
              color: !inputText.trim() || isSubmitting || isTranscribing ? '#94a3b8' : '#ffffff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              cursor: !inputText.trim() || isSubmitting || isTranscribing ? 'not-allowed' : 'pointer',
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
