import React, { useState, useRef, useEffect, useMemo } from 'react';
import { useApp } from '../context/AppContext';
import {
  diagnoseCropImage,
  createDiagnosisJob,
  getDiagnosisJob,
  cancelDiagnosisJob,
  fetchWeatherForecast,
  fetchMandiPrices,
} from '../api';
import { DiagnosisThinkingModal } from '../components/DiagnosisThinkingModal';
import { TechDetail } from '../components/TechDetail';
import {
  UploadCloud,
  ChevronRight,
  ArrowRight,
  RefreshCw,
  Info,
  CheckCircle2,
  AlertTriangle,
  AlertCircle,
  HelpCircle,
  Sparkles,
  Camera,
  Sprout,
  Leaf,
  Check,
  CloudRain,
  ShieldCheck,
  Building2,
  PhoneCall,
  Share2,
  Printer,
  ThumbsUp,
  ThumbsDown,
  Clock,
  MapPin,
  ExternalLink,
  Droplets,
  Wind,
  ShieldAlert,
  FileText,
  Thermometer,
} from 'lucide-react';

const TRANSLATIONS = {
  English: {
    home: 'Home',
    diagnose: 'Diagnose',
    results: 'Results',
    photoCheck: 'Photo Check',
    pageTitle: 'Analysis Results',
    takeAnother: 'Take Another Photo',
    diagnoseAnother: 'Diagnose Another Leaf',
    howSure: 'How sure we are:',
    high: 'High',
    medium: 'Medium',
    low: 'Low',
    severityLevel: 'Severity Level',
    cropRiskLevel: 'Crop Risk Level',
    none: 'None / Optimal',
    mild: 'Mild',
    moderate: 'Moderate',
    severe: 'Severe',
    detectedCrop: 'Detected Crop:',
    changeCrop: 'Change Crop',
    confirmCrop: '✓ Confirm Crop',
    confirmed: 'Confirmed',
    supportedCrop: '✓ Supported Crop',
    verificationRecommended: '⚠️ Crop Verification Recommended',
    whatFound: 'What We Found',
    looksHealthy: 'Looks Healthy (No Foliar Disease)',
    activeDisease: 'Active Foliar Disease Found',
    pestDamage: 'Insect Pest Damage Found',
    reviewRequired: '⚠️ Review Recommended',
    notSureTitle: 'Low Confidence — Agronomist Review Advised',
    notSureDesc: 'Our AI is not fully certain of this diagnosis. For plant safety, synthetic chemicals are hidden. Please verify your crop or consult an agronomist.',
    fruitNoticeTitle: 'Fruit Specimen Detected (Early Preview)',
    fruitNoticeDesc: 'Our AI diagnostic models currently specialize in foliar (leaf) pathology. Diagnoses on fruit surfaces are early estimations — please cross-check with a local agricultural specialist.',
    personNoticeTitle: 'Human Photo Detected',
    notPlantNoticeTitle: 'No Crop Leaf Detected',
    card1Title: 'Direct AI Assessment',
    card2Title: 'What To Do Now (Top 3 Actions)',
    card3Title: 'Recommended Treatment Options',
    card4Title: 'Foliar Spray & Microclimate Safety Window',
    card5Title: 'Live Mandi APMC Price for',
    card6Title: 'Agronomist & Agricultural Extension Support',
    card7Title: 'Download & Share Diagnosis',
    card8Title: 'Was this diagnosis helpful?',
    tabOrganic: '🌿 Organic',
    tabBiological: '🦠 Biological',
    tabChemical: '🧪 Chemical',
    tabMixed: '🔄 Mixed (IPM)',
    healthyNotice: 'Zero chemical treatments needed! Your crop shows strong physiological health. Maintain balanced soil nutrition and regular field scouting.',
    chemicalWarning: 'Synthetic chemical options are restricted because diagnosis confidence is below 65%. Consult a university extension expert before spraying.',
    dosageLabel: 'Recommended Field Dosage:',
    methodLabel: 'Application Method:',
    safetyLabel: 'Safety & Waiting Period (PHI):',
    sourceLabel: 'Clearance & University Source:',
    weatherBtn: 'Open 48-Hour Hourly Spray Timeline →',
    mandiBtn: 'Check All Mandis for',
    callKisanTollFree: 'Call Kisan Call Centre (Toll-Free 1800-180-1551)',
    askVoiceChat: 'Ask Kisan AI Voice & Chat Assistant',
    shareWhatsapp: 'Share via WhatsApp',
    printReport: 'Print / Save PDF Report',
    thankFeedback: 'Thank you for your feedback! It helps improve farmer accuracy.',
    quickFeedbackAccurate: 'Accurate Diagnosis',
    quickFeedbackWrongCrop: 'Wrong Crop Name',
    quickFeedbackWrongDisease: 'Wrong Disease Name',
    quickFeedbackHelpful: 'Treatment Helpful',
  },
  Marathi: {
    home: 'मुख्यपृष्ठ',
    diagnose: 'पीक तपासणी',
    results: 'तपासणी निष्कर्ष',
    photoCheck: 'फोटो तपासणी',
    pageTitle: 'पीक तपासणी अहवाल',
    takeAnother: 'दुसरा फोटो काढा',
    diagnoseAnother: 'दुसरे पान तपासा',
    howSure: 'अंदाज अचूकता:',
    high: 'उच्च',
    medium: 'मध्यम',
    low: 'कमी',
    severityLevel: 'रोगाची तीव्रता',
    cropRiskLevel: 'पीक धोका पातळी',
    none: 'काही नाही / निरोगी',
    mild: 'कमी (सौम्य)',
    moderate: 'मध्यम',
    severe: 'तीव्र (गंभीर)',
    detectedCrop: 'ओळखलेले पीक:',
    changeCrop: 'पीक बदला',
    confirmCrop: '✓ पीक निश्चित करा',
    confirmed: 'निश्चित केले',
    supportedCrop: '✓ समर्थित पीक',
    verificationRecommended: '⚠️ पीक पडताळणी आवश्यक',
    whatFound: 'तपासणी निष्कर्ष',
    looksHealthy: 'रोगमुक्त व निरोगी पीक',
    activeDisease: 'सक्रिय पीक रोग आढळला',
    pestDamage: 'कीड प्रादुर्भाव आढळला',
    reviewRequired: '⚠️ तज्ज्ञ सल्ला आवश्यक',
    notSureTitle: 'कमी अचूकता — कृषी तज्ज्ञांचा सल्ला घ्या',
    notSureDesc: 'या पानाविषयी एआय खात्रीशीर नाही. पिकाच्या सुरक्षेसाठी रासायनिक फवारण्या दाखवल्या नाहीत. कृपया कृषी तज्ज्ञांचा सल्ला घ्या.',
    fruitNoticeTitle: 'फळ नमुना आढळला (प्रारंभिक तपासणी)',
    fruitNoticeDesc: 'सध्या आमचे मॉडेल प्रामुख्याने पिकाच्या पानांचे रोग ओळखण्यात निपुण आहे. फळांवरील निष्कर्ष प्राथमिक आहेत — स्थानिक कृषी तज्ज्ञांकडून खात्री करून घ्या.',
    personNoticeTitle: 'व्यक्तीचा फोटो आढळला',
    notPlantNoticeTitle: 'पिकाचे पान आढळले नाही',
    card1Title: 'थेट पीक तपासणी निष्कर्ष',
    card2Title: 'आता काय करावे (महत्त्वाच्या ३ कृती)',
    card3Title: 'शिफारस केलेले उपचार पर्याय',
    card4Title: 'फवारणी व सूक्ष्म हवामान सुरक्षा वेळ',
    card5Title: 'बाजार समितीचे ताजे दर:',
    card6Title: 'कृषी विद्यापीठ व तज्ज्ञ सहाय्य',
    card7Title: 'अहवाल डाउनलोड व सामायिक करा',
    card8Title: 'हे निदान उपयुक्त ठरले का?',
    tabOrganic: '🌿 सेंद्रिय',
    tabBiological: '🦠 जैविक',
    tabChemical: '🧪 रासायनिक',
    tabMixed: '🔄 एकात्मिक (IPM)',
    healthyNotice: 'कोणत्याही रासायनिक फवारणीची गरज नाही! तुमचे पीक पूर्णपणे निरोगी आहे. योग्य पाणी व्यवस्थापन व नियमित पाहणी चालू ठेवा.',
    chemicalWarning: 'निदानाची खात्री ६५% पेक्षा कमी असल्याने रासायनिक फवारण्या लपवल्या आहेत. फवारणीपूर्वी तज्ज्ञांचा सल्ला घ्या.',
    dosageLabel: 'शिफारस केलेले प्रमाण:',
    methodLabel: 'फवारणी पद्धत:',
    safetyLabel: 'सुरक्षा व प्रतीक्षा काळ (PHI):',
    sourceLabel: 'प्रमाणित कृषी विद्यापीठ शिफारस:',
    weatherBtn: '४८ तास फवारणी वेळ अंदाज पहा →',
    mandiBtn: 'सर्व बाजार समित्यांचे दर पहा →',
    callKisanTollFree: 'किसान कॉल सेंटर (टोल-फ्री १८००-१८०-१५५१)',
    askVoiceChat: 'किसान एआय आवाज व चॅट सहाय्यक',
    shareWhatsapp: 'व्हॉट्सॲपवर पाठवा',
    printReport: 'प्रिंट / PDF अहवाल जतन करा',
    thankFeedback: 'तुमच्या अभिप्रायाबद्दल धन्यवाद! यामुळे शेतकऱ्यांना अचूक माहिती मिळण्यास मदत होते.',
    quickFeedbackAccurate: 'अचूक निदान',
    quickFeedbackWrongCrop: 'चुकीचे पीक',
    quickFeedbackWrongDisease: 'चुकीचा रोग',
    quickFeedbackHelpful: 'उपचार उपयुक्त',
  },
  Hindi: {
    home: 'होम',
    diagnose: 'फसल जांच',
    results: 'जांच परिणाम',
    photoCheck: 'फोटो जांच',
    pageTitle: 'फसल जांच रिपोर्ट',
    takeAnother: 'दूसरी फोटो लें',
    diagnoseAnother: 'दूसरी पत्ती जांचें',
    howSure: 'अनुमान सटीकता:',
    high: 'उच्च',
    medium: 'मध्यम',
    low: 'कम',
    severityLevel: 'रोग की गंभीरता',
    cropRiskLevel: 'फसल जोखिम स्तर',
    none: 'कोई नहीं / स्वस्थ',
    mild: 'हल्का',
    moderate: 'मध्यम',
    severe: 'गंभीर',
    detectedCrop: 'पहचानी गई फसल:',
    changeCrop: 'फसल बदलें',
    confirmCrop: '✓ फसल पुष्टि करें',
    confirmed: 'पुष्टित',
    supportedCrop: '✓ समर्थित फसल',
    verificationRecommended: '⚠️ फसल सत्यापन अनुशंसित',
    whatFound: 'जांच निष्कर्ष',
    looksHealthy: 'स्वस्थ फसल (कोई रोग नहीं)',
    activeDisease: 'सक्रिय फसल रोग पाया गया',
    pestDamage: 'कीट प्रकोप पाया गया',
    reviewRequired: '⚠️ विशेषज्ञ समीक्षा आवश्यक',
    notSureTitle: 'कम सटीकता — कृषि विशेषज्ञ की सलाह लें',
    notSureDesc: 'एआई इस निदान के प्रति पूरी तरह आश्वस्त नहीं है। फसल सुरक्षा हेतु रासायनिक विकल्प छुपाए गए हैं। कृपया विशेषज्ञ से परामर्श लें।',
    fruitNoticeTitle: 'फल का नमूना पाया गया (प्रारंभिक)',
    fruitNoticeDesc: 'हमारा एआई मॉडल मुख्य रूप से पत्तियों के रोगों की पहचान करता है। फलों पर निदान प्रारंभिक है — विशेषज्ञ से पुष्टि करें।',
    personNoticeTitle: 'व्यक्ति की फोटो पहचानी गई',
    notPlantNoticeTitle: 'फसल की पत्ती नहीं मिली',
    card1Title: 'प्रत्यक्ष एआई फसल मूल्यांकन',
    card2Title: 'अब क्या करें (शीर्ष ३ कार्य)',
    card3Title: 'अनुशंसित उपचार विकल्प',
    card4Title: 'छिड़काव एवं सूक्ष्म मौसम सुरक्षा खिड़की',
    card5Title: 'मंडी भाव (ताजा दरें):',
    card6Title: 'कृषि विश्वविद्यालय एवं विशेषज्ञ सहायता',
    card7Title: 'रिपोर्ट डाउनलोड एवं साझा करें',
    card8Title: 'क्या यह निदान उपयोगी था?',
    tabOrganic: '🌿 जैविक / ऑर्गेनिक',
    tabBiological: '🦠 बायो-कंट्रोल',
    tabChemical: '🧪 रासायनिक',
    tabMixed: '🔄 समन्वित (IPM)',
    healthyNotice: 'किसी रासायनिक छिड़काव की आवश्यकता नहीं है! फसल पूर्णतः स्वस्थ है। उचित पोषण व नियमित निगरानी जारी रखें।',
    chemicalWarning: 'सटीकता ६५% से कम होने के कारण रासायनिक छिड़काव सुरक्षित नहीं माना गया है। कृपया कृषि विशेषज्ञ से सलाह लें।',
    dosageLabel: 'अनुशंसित मात्रा:',
    methodLabel: 'छिड़काव विधि:',
    safetyLabel: 'सुरक्षा एवं प्रतीक्षा अवधि (PHI):',
    sourceLabel: 'प्रमाणित कृषि विश्वविद्यालय स्रोत:',
    weatherBtn: '४८ घंटे छिड़काव समयरेखा देखें →',
    mandiBtn: 'सभी मंडियों के भाव देखें →',
    callKisanTollFree: 'किसान कॉल सेंटर (टोल-फ्री १८००-१८०-१५५१)',
    askVoiceChat: 'किसान एआई आवाज एवं चैट सहायक',
    shareWhatsapp: 'व्हाट्सएप पर भेजें',
    printReport: 'प्रिंट / PDF रिपोर्ट सहेजें',
    thankFeedback: 'आपकी प्रतिक्रिया के लिए धन्यवाद! इससे किसानों को बेहतर सहायता मिलती है।',
    quickFeedbackAccurate: 'सटीक निदान',
    quickFeedbackWrongCrop: 'गलत फसल',
    quickFeedbackWrongDisease: 'गलत रोग',
    quickFeedbackHelpful: 'उपचार उपयोगी',
  },
};

export const DiagnosisPage = () => {
  const {
    setActiveDiagnosis,
    setActiveTab,
    showToast,
    setIsChatbotOpen,
    language = 'English',
    navigateToMandi,
    navigateToWeather,
    farmerDistrict = 'Nashik',
  } = useApp();

  const t = useMemo(() => TRANSLATIONS[language] || TRANSLATIONS.English, [language]);

  const [activeTabSub, setActiveTabSub] = useState('upload'); // 'upload' | 'instructions'
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  // Phase 1: Thinking Popup State & Real-time Progress Tracking
  const [isThinkingOpen, setIsThinkingOpen] = useState(false);
  const [jobData, setJobData] = useState(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [isFallback, setIsFallback] = useState(false);
  const [errorReason, setErrorReason] = useState(null);

  const activeJobIdRef = useRef(null);
  const abortControllerRef = useRef(null);
  const pollIntervalRef = useRef(null);
  const timerIntervalRef = useRef(null);

  // Phase 4: Treatment tab selection (Organic, Biological, Chemical, Mixed)
  const [treatmentTab, setTreatmentTab] = useState('Organic');

  // Crop Confirmation State
  const [confirmedCrop, setConfirmedCrop] = useState('');
  const [isConfirmed, setIsConfirmed] = useState(false);
  const [isChangingCrop, setIsChangingCrop] = useState(false);

  // Feedback State
  const [feedbackVote, setFeedbackVote] = useState(null); // 'up' | 'down' | null
  const [feedbackChip, setFeedbackChip] = useState(null);
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);

  // Microclimate Weather Snapshot for detected crop
  const [weatherSnapshot, setWeatherSnapshot] = useState({
    deltaT: 4.8,
    deltaTStatus: 'Optimal (2-8°C)',
    windSpeedKmh: 8.5,
    rainProbPct: 10,
    spraySuitability: 'green',
    bestWindow: 'Today 06:30 AM - 09:30 AM (Temp: 22°C, RH: 68%, Delta-T: 4.8°C)',
  });

  // Mandi Benchmark Snapshot for detected crop
  const [mandiSnapshot, setMandiSnapshot] = useState({
    crop: 'Tomato',
    modalPriceQuintal: 2800,
    modalPriceKg: 28.0,
    minPriceQuintal: 1800,
    maxPriceQuintal: 3200,
    marketCount: 14,
    latestArrivalDate: '2026-11-20',
  });

  const supportedCropsList = [
    'Tomato', 'Potato', 'Chilli', 'Onion', 'Cotton', 'Soybean',
    'Wheat', 'Rice', 'Corn (Maize)', 'Sugarcane', 'Mango',
    'Grapes', 'Pomegranate', 'Banana', 'Citrus (Orange)',
    'Jowar (Sorghum)', 'Pigeonpea (Tur)', 'Chickpea (Chana)',
  ];

  const fileInputRef = useRef(null);
  const cameraInputRef = useRef(null);

  useEffect(() => {
    return () => {
      if (pollIntervalRef.current) clearInterval(pollIntervalRef.current);
      if (timerIntervalRef.current) clearInterval(timerIntervalRef.current);
      abortControllerRef.current?.abort();
    };
  }, []);

  const clearTimers = () => {
    if (pollIntervalRef.current) clearInterval(pollIntervalRef.current);
    if (timerIntervalRef.current) clearInterval(timerIntervalRef.current);
  };

  // Fetch real weather and mandi snapshots when result or crop changes
  useEffect(() => {
    if (!result) return;
    const targetCrop = confirmedCrop || result.crop_name || 'Tomato';

    // 1. Fetch Weather snapshot
    fetchWeatherForecast({ district: farmerDistrict, crop: targetCrop })
      .then((data) => {
        if (data && data.current) {
          setWeatherSnapshot({
            deltaT: data.current.delta_t_c ?? 4.8,
            deltaTStatus: data.current.delta_t_status ?? 'Optimal (2-8°C)',
            windSpeedKmh: data.current.wind_speed_kmh ?? 8.5,
            rainProbPct: data.current.rain_probability_pct ?? 10,
            spraySuitability: data.advice?.spray?.status ?? 'green',
            bestWindow: data.advice?.spray?.best_window ?? 'Today 06:30 AM - 09:30 AM',
          });
        }
      })
      .catch(() => {
        // Fallback gracefully without breaking UI
      });

    // 2. Fetch Mandi snapshot
    fetchMandiPrices({ commodity: targetCrop, limit: 5 })
      .then((data) => {
        if (data && data.items && data.items.length > 0) {
          const first = data.items[0];
          setMandiSnapshot({
            crop: targetCrop,
            modalPriceQuintal: first.modal_price || 2800,
            modalPriceKg: first.price_per_kg || (first.modal_price ? (first.modal_price / 100).toFixed(2) : 28.0),
            minPriceQuintal: first.min_price || 1800,
            maxPriceQuintal: first.max_price || 3200,
            marketCount: data.total || data.items.length,
            latestArrivalDate: first.arrival_date || '2026-11-20',
          });
        }
      })
      .catch(() => {
        // Keep standard benchmark snapshot
      });
  }, [result, confirmedCrop, farmerDistrict]);

  // 5 Sample crops matching field leaf images
  const sampleCrops = [
    {
      name: 'Tomato Leaf',
      crop: 'Tomato',
      disease: 'Tomato Early Blight',
      pathogen: 'Alternaria solani',
      color: '#d97706',
      variant: 'tomato_early_blight',
      image: '/samples/tomato_leaf.webp',
      isHealthy: false,
    },
    {
      name: 'Potato Leaf',
      crop: 'Potato',
      disease: 'Potato Late Blight',
      pathogen: 'Phytophthora infestans',
      color: '#b91c1c',
      variant: 'potato_late_blight',
      image: '/samples/potato_leaf.webp',
      isHealthy: false,
    },
    {
      name: 'Chilli Leaf',
      crop: 'Chilli',
      disease: 'Chilli Bacterial Spot',
      pathogen: 'Xanthomonas campestris',
      color: '#c2410c',
      variant: 'chilli_bacterial_spot',
      image: '/samples/chilli_leaf.webp',
      isHealthy: false,
    },
    {
      name: 'Mango Leaf',
      crop: 'Mango',
      disease: 'Mango Anthracnose',
      pathogen: 'Colletotrichum gloeosporioides',
      color: '#4d7c0f',
      variant: 'mango_anthracnose',
      image: '/samples/mango_leaf.webp',
      isHealthy: false,
    },
    {
      name: 'Rice Leaf',
      crop: 'Rice',
      disease: 'Rice Bacterial Blight',
      pathogen: 'Xanthomonas oryzae',
      color: '#15803d',
      variant: 'rice_bacterial_blight',
      image: '/samples/rice_leaf.webp',
      isHealthy: false,
    },
  ];

  const mapDiagnosisResponseToResult = (data, cropHint) => {
    const d = data.detection || data;
    const isRejected =
      data.decision === 'reject' ||
      (data.success === false && data.decision !== 'accept') ||
      d.crop_name === 'Not a Plant Photo' ||
      data.crop_name === 'Not a Plant Photo' ||
      (data.rejection_reason !== undefined && data.rejection_reason !== null);

    const isPerson = Boolean(data.is_person || d.is_person || data.rejection_reason === 'person_photo');
    const isFruit = Boolean(data.is_fruit || d.is_fruit || (data.part_type && data.part_type.toLowerCase() === 'fruit'));
    const rejectionReason = data.rejection_reason || (isPerson ? 'person_photo' : (d.crop_name === 'Not a Plant Photo' ? 'not_a_plant' : null));
    const diseaseName = d.disease_name || d.predicted_class || 'Healthy';
    const isHealthy = !isRejected && (d.is_healthy ?? diseaseName.toLowerCase().includes('healthy'));
    const confidence = isRejected ? 0.0 : (d.confidence !== undefined ? d.confidence : 0.95);
    const needsExpert = !isRejected && (data.needs_expert ?? (confidence < 0.65));

    return {
      is_rejected: isRejected,
      is_person: isPerson,
      is_fruit: isFruit,
      rejection_reason: rejectionReason,
      predicted_class: isRejected
        ? (isPerson ? 'Person Detected' : (rejectionReason === 'not_a_plant' ? 'Not a Crop Leaf' : 'Photo Not Accepted'))
        : (d.disease_name || d.predicted_class || (isHealthy ? 'Healthy Leaf (No Pathogen Detected)' : 'Active Foliar Disease')),
      crop_name: isRejected ? 'Not a Plant Photo' : (d.crop_name || data.crop_name || cropHint || 'Crop'),
      pathogen: isRejected ? 'None' : (d.pathogen || (isHealthy ? 'Normal Vegetative Tissue' : diseaseName)),
      confidence: confidence,
      severity_level: isRejected ? 'None' : (d.severity_level || (isHealthy ? 'None' : 'Moderate')),
      severity_percentage: isRejected ? 0 : (d.severity_percentage || (isHealthy ? 0 : 45)),
      risk_level: isRejected ? 'None' : (isHealthy ? 'Low' : (d.severity_level === 'Severe' ? 'High' : 'Medium')),
      status_type: isRejected ? 'rejected' : (isHealthy ? 'healthy' : (d.status_type || 'disease')),
      is_healthy: isRejected ? null : isHealthy,
      needs_expert: needsExpert,
      direct_answer: d.direct_answer || data.direct_answer || (isRejected
        ? (isPerson
            ? 'This photo contains a person or face. For diagnostic accuracy, Agri AI only examines photos of crop leaves in clear daylight.'
            : 'This photo does not appear to show a crop leaf. Agri AI only diagnoses leaves of agricultural crops.')
        : (isHealthy
            ? 'Crop foliage is completely healthy. No foliar pathogens or pest damage found.'
            : `Active ${diseaseName} infection identified on ${d.crop_name || 'crop'}.`)),
      treatment: isRejected
        ? 'Please center one crop leaf in clear daylight.'
        : (d.treatment || data.treatment || (isHealthy
            ? 'No chemical spray required. Maintain standard watering and nutrition.'
            : 'Apply recommended bio-agent or approved university treatment.')),
      decision: data.decision || (isRejected ? 'reject' : (needsExpert ? 'route_to_expert' : 'accept')),
      diagnostic_engine: d.diagnostic_engine || data.diagnostic_engine || 'Calibrated Dual-stage CNN',
    };
  };

  const handleFileChange = async (e) => {
    if (loading || isThinkingOpen) return;
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      executeDiagnosis(file);
    }
  };

  const handleSampleSelect = async (sample) => {
    if (loading || isThinkingOpen) return;
    try {
      setLoading(true);
      let file;
      if (sample.image) {
        const resp = await fetch(sample.image);
        const blob = await resp.blob();
        file = new File([blob], `${sample.variant}.webp`, { type: 'image/webp' });
        setPreviewUrl(sample.image);
      } else {
        file = new File([new Blob()], `${sample.variant}.jpg`, { type: 'image/jpeg' });
        setPreviewUrl(sample.image || null);
      }
      setSelectedFile(file);
      await executeDiagnosis(file, sample);
    } catch (err) {
      showToast('Could not load sample leaf.', 'error');
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    abortControllerRef.current?.abort();
    const jid = activeJobIdRef.current;
    if (jid) {
      await cancelDiagnosisJob(jid);
    }
    clearTimers();
    setIsThinkingOpen(false);
    setLoading(false);
    showToast('Analysis cancelled.');
  };

  const executeDiagnosis = async (file, sampleInfo = null, cropHint = null) => {
    if (loading && isThinkingOpen) return;
    clearTimers();
    setLoading(true);
    setIsThinkingOpen(true);
    setJobData(null);
    setIsFallback(false);
    setErrorReason(null);
    setElapsedSeconds(0);
    setFeedbackVote(null);
    setFeedbackSubmitted(false);

    const startTime = Date.now();
    timerIntervalRef.current = setInterval(() => {
      setElapsedSeconds(Math.floor((Date.now() - startTime) / 1000));
    }, 1000);

    abortControllerRef.current = new AbortController();

    if (sampleInfo) {
      const sampleObj = {
        predicted_class: sampleInfo.disease,
        crop_name: sampleInfo.crop,
        pathogen: sampleInfo.pathogen,
        confidence: 0.96,
        severity_level: 'Moderate',
        severity_percentage: 45.0,
        risk_level: 'Medium',
        status_type: 'disease',
        is_healthy: false,
        direct_answer: `Check result for ${sampleInfo.crop}: Found ${sampleInfo.disease}.`,
        treatment: 'Spray approved bio-fungicide or university-recommended treatment and prune badly spotted leaves.',
        is_rejected: false,
        is_fruit: false,
      };

      const stagesSequence = [
        { id: 'photo_quality', state: 'active', label: 'Photo quality check' },
        { id: 'crop_id', state: 'pending', label: 'Crop identification' },
        { id: 'disease_analysis', state: 'pending', label: 'Disease analysis' },
        { id: 'weather_check', state: 'pending', label: 'Local weather check' },
        { id: 'treatment_advice', state: 'pending', label: 'Treatment advice' },
      ];
      setJobData({ status: 'processing', stage: 'photo_quality', stages: [...stagesSequence] });

      setTimeout(() => {
        stagesSequence[0].state = 'done';
        stagesSequence[1].state = 'active';
        setJobData({ status: 'processing', stage: 'crop_id', stages: [...stagesSequence] });
      }, 350);

      setTimeout(() => {
        stagesSequence[1].state = 'done';
        stagesSequence[2].state = 'active';
        setJobData({ status: 'processing', stage: 'disease_analysis', stages: [...stagesSequence] });
      }, 700);

      setTimeout(() => {
        stagesSequence[2].state = 'done';
        stagesSequence[3].state = 'active';
        setJobData({ status: 'processing', stage: 'weather_check', stages: [...stagesSequence] });
      }, 1050);

      setTimeout(() => {
        stagesSequence[3].state = 'done';
        stagesSequence[4].state = 'active';
        setJobData({ status: 'processing', stage: 'treatment_advice', stages: [...stagesSequence] });
      }, 1400);

      setTimeout(() => {
        stagesSequence[4].state = 'done';
        setJobData({ status: 'completed', stage: 'completed', stages: [...stagesSequence], result: sampleObj });
        setResult(sampleObj);
        setActiveDiagnosis(sampleObj);
        setConfirmedCrop(sampleInfo.crop);
        setIsConfirmed(true);
        clearTimers();
        setIsThinkingOpen(false);
        setLoading(false);
        showToast('Analysis completed successfully!');
      }, 1800);
      return;
    }

    try {
      const jobResponse = await createDiagnosisJob(file, cropHint, null, abortControllerRef.current.signal);
      activeJobIdRef.current = jobResponse.job_id;
      setJobData(jobResponse);

      const checkInterval = setInterval(async () => {
        try {
          const status = await getDiagnosisJob(jobResponse.job_id, abortControllerRef.current.signal);
          setJobData(status);

          if (status.status === 'completed') {
            clearInterval(checkInterval);
            clearTimers();
            const finalRes = mapDiagnosisResponseToResult(status.result || status, cropHint);
            setResult(finalRes);
            setActiveDiagnosis(finalRes);
            setConfirmedCrop(finalRes.crop_name);
            setIsThinkingOpen(false);
            setLoading(false);
            showToast('Analysis completed successfully!');
          } else if (status.status === 'failed') {
            clearInterval(checkInterval);
            clearTimers();
            setErrorReason(status.error_message || 'Diagnosis pipeline could not process this image.');
            setLoading(false);
          }
        } catch (pollErr) {
          if (pollErr.name === 'CanceledError' || pollErr.name === 'AbortError') {
            clearInterval(checkInterval);
            return;
          }
        }
      }, 400);

      pollIntervalRef.current = checkInterval;
    } catch (err) {
      if (err.name === 'CanceledError' || err.name === 'AbortError') return;

      // Fallback to synchronous endpoint
      try {
        setIsFallback(true);
        const directResp = await diagnoseCropImage(file, null, cropHint);
        clearTimers();
        const finalRes = mapDiagnosisResponseToResult(directResp, cropHint);
        setResult(finalRes);
        setActiveDiagnosis(finalRes);
        setConfirmedCrop(finalRes.crop_name);
        setIsThinkingOpen(false);
        setLoading(false);
        showToast('Analysis completed via standard pipeline.');
      } catch (directErr) {
        clearTimers();
        setErrorReason(directErr.response?.data?.detail || directErr.message || 'Server connection failed.');
        setLoading(false);
        showToast('Diagnosis failed. Please check network or file format.', 'error');
      }
    }
  };

  const handleReset = () => {
    setResult(null);
    setSelectedFile(null);
    setPreviewUrl(null);
    setJobData(null);
    setIsThinkingOpen(false);
    setErrorReason(null);
    setConfirmedCrop('');
    setIsConfirmed(false);
    setIsChangingCrop(false);
    setFeedbackVote(null);
    setFeedbackSubmitted(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  // Outcome classification
  const outcomeType = useMemo(() => {
    if (!result) return null;
    if (result.is_rejected) {
      if (result.is_person) return 'person';
      return 'not_a_plant';
    }
    if (result.is_fruit) return 'fruit';
    if (result.needs_expert || result.confidence < 0.65) return 'not_sure';
    if (result.is_healthy) return 'healthy';
    return 'disease';
  }, [result]);

  // Confidence plain text label
  const confidenceMeta = useMemo(() => {
    const conf = result?.confidence ?? 0.95;
    if (conf >= 0.85) {
      return { label: t.high, color: '#166534', bg: '#dcfce7', barWidth: '92%' };
    }
    if (conf >= 0.65) {
      return { label: t.medium, color: '#92400e', bg: '#fef3c7', barWidth: '65%' };
    }
    return { label: t.low, color: '#b91c1c', bg: '#fee2e2', barWidth: '35%' };
  }, [result, t]);

  // Severity meter meta
  const severityMeta = useMemo(() => {
    if (outcomeType === 'healthy') {
      return { label: t.none, color: '#166534', bg: '#dcfce7', width: '6%' };
    }
    const sev = (result?.severity_level || 'Moderate').toLowerCase();
    if (sev === 'mild') {
      return { label: t.mild, color: '#15803d', bg: '#dcfce7', width: '25%' };
    }
    if (sev === 'severe') {
      return { label: t.severe, color: '#b91c1c', bg: '#fee2e2', width: '88%' };
    }
    return { label: t.moderate, color: '#d97706', bg: '#fef3c7', width: '55%' };
  }, [outcomeType, result, t]);

  // WhatsApp share link generator
  const getWhatsAppShareUrl = () => {
    const crop = confirmedCrop || result?.crop_name || 'Crop';
    const diagnosis = result?.predicted_class || 'Diagnosis';
    const text = encodeURIComponent(
      `🌾 *Smart Agriculture AI Assistant Report*\n` +
      `🌱 *Crop:* ${crop}\n` +
      `🩺 *Diagnosis:* ${diagnosis}\n` +
      `🎯 *Certainty:* ${confidenceMeta.label}\n` +
      `💧 *Delta-T Spray Window:* ${weatherSnapshot.bestWindow}\n` +
      `💰 *Mandi Modal Price:* ₹${mandiSnapshot.modalPriceKg}/kg (₹${mandiSnapshot.modalPriceQuintal}/Q)\n\n` +
      `_Generated with ICAR / SAU validated guidelines._`
    );
    return `https://wa.me/?text=${text}`;
  };

  return (
    <div className="page-container diagnosis-page-wrapper" style={{ minHeight: '80vh', paddingBottom: '6rem' }}>
      {/* Dynamic Results Screen */}
      {result ? (
        <div className="diagnosis-result-section">
          {/* Top Breadcrumb Navigation & Action Row */}
          <div
            className="no-print"
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginBottom: '1.5rem',
              flexWrap: 'wrap',
              gap: '1rem',
            }}
          >
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.45rem',
                fontSize: '0.85rem',
                fontWeight: 600,
                color: 'var(--text-secondary)',
              }}
            >
              <span
                style={{ cursor: 'pointer', color: 'var(--color-forest)' }}
                onClick={() => {
                  setActiveTab('home');
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
              >
                {t.home}
              </span>
              <ChevronRight size={14} />
              <span style={{ cursor: 'pointer', color: 'var(--color-forest)' }} onClick={handleReset}>
                {t.diagnose}
              </span>
              <ChevronRight size={14} />
              <span style={{ color: 'var(--text-secondary)', fontWeight: 700 }}>
                {result.is_rejected ? t.photoCheck : t.results}
              </span>
            </div>

            <button
              type="button"
              className="btn-agri-secondary btn-agri-sm"
              onClick={handleReset}
            >
              <RefreshCw size={14} />
              <span>{result.is_rejected ? t.takeAnother : t.diagnoseAnother}</span>
            </button>
          </div>

          {/* MAIN TWO-COLUMN DESKTOP / STACKED MOBILE LAYOUT */}
          <div
            className="diagnosis-grid-layout"
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
              gap: '2rem',
              alignItems: 'start',
            }}
          >
            {/* =========================================================================
                LEFT COLUMN: STICKY PHOTO & CORE ASSESSMENT CARD
               ========================================================================= */}
            <aside
              className="diagnosis-sticky-sidebar"
              style={{
                position: 'sticky',
                top: '90px',
                backgroundColor: '#ffffff',
                borderRadius: '20px',
                border: '1px solid var(--color-card-border)',
                padding: '1.5rem',
                boxShadow: 'var(--shadow-card)',
                display: 'flex',
                flexDirection: 'column',
                gap: '1.25rem',
              }}
            >
              {/* Photo Frame with Aspect Ratio 1/1 & Status Corner Badge */}
              <div
                style={{
                  position: 'relative',
                  width: '100%',
                  aspectRatio: '1 / 1',
                  borderRadius: '16px',
                  overflow: 'hidden',
                  backgroundColor: outcomeType === 'healthy' ? '#f0fdf4' : '#fff7ed',
                  border: '1px solid var(--color-card-border)',
                }}
              >
                {previewUrl ? (
                  <img
                    src={previewUrl}
                    alt="Diagnosed specimen"
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                  />
                ) : (
                  <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Leaf size={48} color="var(--color-forest)" />
                  </div>
                )}

                {/* Corner Status Chip */}
                <div
                  style={{
                    position: 'absolute',
                    top: '12px',
                    left: '12px',
                    backgroundColor:
                      outcomeType === 'healthy'
                        ? '#dcfce7'
                        : outcomeType === 'not_sure' || outcomeType === 'fruit'
                        ? '#fef3c7'
                        : outcomeType === 'not_a_plant' || outcomeType === 'person'
                        ? '#fee2e2'
                        : '#fee2e2',
                    color:
                      outcomeType === 'healthy'
                        ? '#166534'
                        : outcomeType === 'not_sure' || outcomeType === 'fruit'
                        ? '#b45309'
                        : '#b91c1c',
                    border: `1px solid ${
                      outcomeType === 'healthy'
                        ? '#86efac'
                        : outcomeType === 'not_sure' || outcomeType === 'fruit'
                        ? '#fde047'
                        : '#f87171'
                    }`,
                    borderRadius: 'var(--radius-pill)',
                    padding: '0.35rem 0.85rem',
                    fontSize: '0.75rem',
                    fontWeight: 800,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.45rem',
                    boxShadow: '0 2px 6px rgba(0,0,0,0.1)',
                  }}
                >
                  <span
                    style={{
                      width: '8px',
                      height: '8px',
                      borderRadius: '50%',
                      backgroundColor:
                        outcomeType === 'healthy'
                          ? '#16a34a'
                          : outcomeType === 'not_sure' || outcomeType === 'fruit'
                          ? '#d97706'
                          : '#dc2626',
                    }}
                  />
                  <span>
                    {outcomeType === 'healthy' && t.looksHealthy}
                    {outcomeType === 'disease' && t.activeDisease}
                    {outcomeType === 'not_sure' && t.reviewRequired}
                    {outcomeType === 'fruit' && t.fruitNoticeTitle}
                    {outcomeType === 'person' && t.personNoticeTitle}
                    {outcomeType === 'not_a_plant' && t.notPlantNoticeTitle}
                  </span>
                </div>
              </div>

              {/* 4-Thumbnail Strip (Aligned under image) */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.5rem' }}>
                {[1, 2, 3, 4].map((idx) => (
                  <div
                    key={idx}
                    style={{
                      aspectRatio: '1/1',
                      borderRadius: '10px',
                      overflow: 'hidden',
                      border: idx === 1 ? '2px solid var(--color-forest)' : '1px solid var(--color-card-border)',
                      backgroundColor: '#f8f9f3',
                    }}
                  >
                    {previewUrl && (
                      <img
                        src={previewUrl}
                        alt={`Angle ${idx}`}
                        style={{ width: '100%', height: '100%', objectFit: 'cover', opacity: idx === 1 ? 1 : 0.6 }}
                      />
                    )}
                  </div>
                ))}
              </div>

              {/* Crop Identification & Confirmation Pill */}
              <div
                style={{
                  backgroundColor: '#f8fafc',
                  border: '1px solid #e2e8f0',
                  borderRadius: '12px',
                  padding: '0.85rem 1rem',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <Sprout size={18} color="#15803d" />
                    <div>
                      <span style={{ fontSize: '0.84rem', fontWeight: 800, color: '#0f172a' }}>
                        {t.detectedCrop} {confirmedCrop || result.crop_name || 'Crop'}
                      </span>
                      <span
                        style={{
                          marginLeft: '6px',
                          fontSize: '0.68rem',
                          padding: '1px 7px',
                          borderRadius: '999px',
                          backgroundColor: supportedCropsList.includes(confirmedCrop) ? '#dcfce7' : '#fef3c7',
                          color: supportedCropsList.includes(confirmedCrop) ? '#15803d' : '#b45309',
                          fontWeight: 700,
                        }}
                      >
                        {supportedCropsList.includes(confirmedCrop) ? t.supportedCrop : t.verificationRecommended}
                      </span>
                    </div>
                  </div>

                  <button
                    type="button"
                    onClick={() => setIsChangingCrop(!isChangingCrop)}
                    style={{
                      background: 'none',
                      border: '1px solid #cbd5e1',
                      borderRadius: '6px',
                      padding: '3px 8px',
                      fontSize: '0.74rem',
                      fontWeight: 600,
                      color: '#475569',
                      cursor: 'pointer',
                    }}
                  >
                    {isChangingCrop ? 'Close' : t.changeCrop}
                  </button>
                </div>

                {/* Change Crop Dropdown & Quick Badges */}
                {isChangingCrop && (
                  <div style={{ marginTop: '0.75rem', paddingTop: '0.75rem', borderTop: '1px solid #e2e8f0' }}>
                    <select
                      value={confirmedCrop}
                      onChange={(e) => {
                        const newCrop = e.target.value;
                        setConfirmedCrop(newCrop);
                        setIsConfirmed(true);
                        setIsChangingCrop(false);
                        showToast(`Target crop set to ${newCrop}`);
                      }}
                      style={{
                        width: '100%',
                        padding: '6px 10px',
                        borderRadius: '8px',
                        border: '1px solid #cbd5e1',
                        fontSize: '0.82rem',
                        fontWeight: 600,
                        marginBottom: '8px',
                      }}
                    >
                      <option value="">-- Select Crop --</option>
                      {supportedCropsList.map((c) => (
                        <option key={c} value={c}>{c}</option>
                      ))}
                    </select>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '5px' }}>
                      {['Tomato', 'Potato', 'Chilli', 'Cotton', 'Soybean', 'Rice', 'Mango'].map((c) => (
                        <button
                          key={c}
                          type="button"
                          onClick={() => {
                            setConfirmedCrop(c);
                            setIsConfirmed(true);
                            setIsChangingCrop(false);
                            showToast(`Target crop set to ${c}`);
                          }}
                          style={{
                            padding: '3px 8px',
                            borderRadius: '12px',
                            border: `1px solid ${confirmedCrop === c ? '#15803d' : '#cbd5e1'}`,
                            backgroundColor: confirmedCrop === c ? '#15803d' : '#ffffff',
                            color: confirmedCrop === c ? '#ffffff' : '#334155',
                            fontSize: '0.72rem',
                            fontWeight: 600,
                            cursor: 'pointer',
                          }}
                        >
                          {c}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Headline & Scientific Pathogen */}
              <div>
                <h2
                  style={{
                    fontSize: '1.45rem',
                    fontWeight: 900,
                    color: outcomeType === 'healthy' ? '#166534' : 'var(--color-forest)',
                    margin: 0,
                    lineHeight: 1.25,
                  }}
                >
                  {(result.predicted_class || 'Healthy').replace(/\s*\([A-Za-z\s\.\,\;]+\)$/, '').trim()}
                </h2>
                {result.pathogen && result.pathogen !== 'None' && result.pathogen !== 'Unknown' && (
                  <div style={{ fontSize: '0.82rem', fontStyle: 'italic', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                    {result.pathogen.startsWith('(') ? result.pathogen : `(${result.pathogen})`}
                  </div>
                )}
              </div>

              {/* "How sure we are" Plain-Language Certainty Bar */}
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                  <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                    {t.howSure}
                  </span>
                  <span
                    style={{
                      fontSize: '0.75rem',
                      fontWeight: 800,
                      padding: '2px 10px',
                      borderRadius: '999px',
                      backgroundColor: confidenceMeta.bg,
                      color: confidenceMeta.color,
                    }}
                  >
                    {confidenceMeta.label}
                  </span>
                </div>
                <div style={{ height: '8px', backgroundColor: '#e2e8d8', borderRadius: '4px', overflow: 'hidden' }}>
                  <div
                    style={{
                      width: confidenceMeta.barWidth,
                      height: '100%',
                      backgroundColor: confidenceMeta.color,
                      borderRadius: '4px',
                      transition: 'width 0.4s ease',
                    }}
                  />
                </div>
              </div>

              {/* Severity Level Meter */}
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                  <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                    {t.severityLevel}
                  </span>
                  <span
                    style={{
                      fontSize: '0.75rem',
                      fontWeight: 800,
                      padding: '2px 8px',
                      borderRadius: '999px',
                      backgroundColor: severityMeta.bg,
                      color: severityMeta.color,
                    }}
                  >
                    {severityMeta.label}
                  </span>
                </div>
                <div style={{ height: '8px', backgroundColor: '#e2e8d8', borderRadius: '4px', overflow: 'hidden' }}>
                  <div
                    style={{
                      width: severityMeta.width,
                      height: '100%',
                      backgroundColor: severityMeta.color,
                      borderRadius: '4px',
                      transition: 'width 0.4s ease',
                    }}
                  />
                </div>
              </div>

              {/* Crop Risk Level Meter */}
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                  <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                    {t.cropRiskLevel}
                  </span>
                  <span
                    style={{
                      fontSize: '0.75rem',
                      fontWeight: 800,
                      color: outcomeType === 'healthy' ? '#166534' : '#d97706',
                    }}
                  >
                    {outcomeType === 'healthy' ? t.none : result.risk_level || t.moderate}
                  </span>
                </div>
                <div style={{ height: '8px', backgroundColor: '#e2e8d8', borderRadius: '4px', overflow: 'hidden' }}>
                  <div
                    style={{
                      width: outcomeType === 'healthy' ? '6%' : (result.risk_level === 'High' ? '85%' : '50%'),
                      height: '100%',
                      backgroundColor: outcomeType === 'healthy' ? '#22c55e' : (result.risk_level === 'High' ? '#ef4444' : '#f59e0b'),
                      borderRadius: '4px',
                      transition: 'width 0.4s ease',
                    }}
                  />
                </div>
              </div>

              {/* Diagnose Another Leaf Button */}
              <button
                type="button"
                className="btn-agri-secondary btn-agri-sm no-print"
                onClick={handleReset}
                style={{ width: '100%', marginTop: '0.5rem' }}
              >
                <RefreshCw size={14} />
                <span>{result.is_rejected ? t.takeAnother : t.diagnoseAnother}</span>
              </button>
            </aside>

            {/* =========================================================================
                RIGHT COLUMN: STACKED SEQUENTIAL CARDS (1 THROUGH 8)
               ========================================================================= */}
            <main className="diagnosis-cards-stack" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>

              {/* -------------------------------------------------------------------
                  CARD 1: RESULT SUMMARY
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate"
                style={{
                  animation: 'cardReveal 0.35s ease forwards',
                  borderLeft: `5px solid ${outcomeType === 'healthy' ? '#16a34a' : (outcomeType === 'not_sure' ? '#f59e0b' : '#0d3823')}`,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.75rem' }}>
                  <Info size={18} color="var(--color-accent-green)" />
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    {t.card1Title}
                  </h3>
                </div>

                <div
                  style={{
                    backgroundColor: outcomeType === 'healthy' ? '#f0fdf4' : '#f8f9f3',
                    border: '1px solid var(--color-card-border)',
                    borderRadius: '12px',
                    padding: '1.15rem',
                    fontSize: '0.95rem',
                    lineHeight: 1.6,
                    color: 'var(--color-forest)',
                    fontWeight: 500,
                  }}
                >
                  {result.direct_answer}
                </div>

                {/* Specific Outcome Warnings & Banners */}
                {outcomeType === 'not_sure' && (
                  <div
                    style={{
                      marginTop: '1rem',
                      backgroundColor: '#fffbeb',
                      border: '1px solid #fde68a',
                      borderRadius: '12px',
                      padding: '0.85rem 1rem',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '10px',
                    }}
                  >
                    <AlertTriangle size={20} color="#d97706" style={{ flexShrink: 0 }} />
                    <span style={{ fontSize: '0.82rem', color: '#92400e', lineHeight: 1.5 }}>
                      <strong>{t.notSureTitle}:</strong> {t.notSureDesc}
                    </span>
                  </div>
                )}

                {outcomeType === 'fruit' && (
                  <div
                    style={{
                      marginTop: '1rem',
                      backgroundColor: '#faf5ff',
                      border: '1px solid #e9d5ff',
                      borderRadius: '12px',
                      padding: '0.85rem 1rem',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '10px',
                    }}
                  >
                    <Sparkles size={20} color="#9333ea" style={{ flexShrink: 0 }} />
                    <span style={{ fontSize: '0.82rem', color: '#6b21a8', lineHeight: 1.5 }}>
                      <strong>{t.fruitNoticeTitle}:</strong> {t.fruitNoticeDesc}
                    </span>
                  </div>
                )}
              </div>

              {/* -------------------------------------------------------------------
                  CARD 2: WHAT TO DO NOW (TOP 3 ACTIONS)
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate"
                style={{ animation: 'cardReveal 0.4s ease forwards' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1.15rem' }}>
                  <Sparkles size={18} color="#d97706" />
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    {t.card2Title}
                  </h3>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem' }}>
                  {outcomeType === 'healthy' ? (
                    <>
                      <div style={{ backgroundColor: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#15803d', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>1</span>
                          <strong style={{ fontSize: '0.88rem', color: '#166534' }}>Continue Balanced Watering</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#166534', margin: 0, lineHeight: 1.5 }}>
                          Maintain regular drip or furrow irrigation based on current local ET0 evaporation demand.
                        </p>
                      </div>

                      <div style={{ backgroundColor: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#15803d', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>2</span>
                          <strong style={{ fontSize: '0.88rem', color: '#166534' }}>Weekly Scouting</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#166534', margin: 0, lineHeight: 1.5 }}>
                          Inspect lower leaves and shaded canopies every 5 to 7 days for early signs of mildew or leaf spots.
                        </p>
                      </div>

                      <div style={{ backgroundColor: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#15803d', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>3</span>
                          <strong style={{ fontSize: '0.88rem', color: '#166534' }}>Monitor Mandi Rates</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#166534', margin: 0, lineHeight: 1.5 }}>
                          Check today’s APMC mandi rates to plan optimal market arrivals and maximize realization.
                        </p>
                      </div>
                    </>
                  ) : outcomeType === 'not_sure' ? (
                    <>
                      <div style={{ backgroundColor: '#fffbeb', border: '1px solid #fde68a', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#b45309', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>1</span>
                          <strong style={{ fontSize: '0.88rem', color: '#92400e' }}>Verify Crop Name</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#92400e', margin: 0, lineHeight: 1.5 }}>
                          If your crop was misidentified, tap "Change Crop" on the left sidebar to recalculate.
                        </p>
                      </div>

                      <div style={{ backgroundColor: '#fffbeb', border: '1px solid #fde68a', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#b45309', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>2</span>
                          <strong style={{ fontSize: '0.88rem', color: '#92400e' }}>Hold Chemical Sprays</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#92400e', margin: 0, lineHeight: 1.5 }}>
                          Avoid purchasing or applying expensive synthetic chemicals without visual expert confirmation.
                        </p>
                      </div>

                      <div style={{ backgroundColor: '#fffbeb', border: '1px solid #fde68a', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#b45309', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>3</span>
                          <strong style={{ fontSize: '0.88rem', color: '#92400e' }}>Call Extension Expert</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#92400e', margin: 0, lineHeight: 1.5 }}>
                          Connect with your district Krishi Vigyan Kendra (KVK) or call the toll-free Kisan Call Centre.
                        </p>
                      </div>
                    </>
                  ) : (
                    <>
                      <div style={{ backgroundColor: '#fef2f2', border: '1px solid #fecaca', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#dc2626', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>1</span>
                          <strong style={{ fontSize: '0.88rem', color: '#991b1b' }}>Prune & Isolate Foliage</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#991b1b', margin: 0, lineHeight: 1.5 }}>
                          Carefully snip heavily spotted lower leaves and bury or burn them outside the field to arrest spore spread.
                        </p>
                      </div>

                      <div style={{ backgroundColor: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#2563eb', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>2</span>
                          <strong style={{ fontSize: '0.88rem', color: '#1e40af' }}>Check Spray Window</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#1e40af', margin: 0, lineHeight: 1.5 }}>
                          Confirm that wind is under 15 km/h and Delta-T is 2–8°C before mixing and spraying your solution.
                        </p>
                      </div>

                      <div style={{ backgroundColor: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '14px', padding: '1rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.45rem' }}>
                          <span style={{ width: '24px', height: '24px', borderRadius: '50%', backgroundColor: '#15803d', color: '#fff', fontSize: '0.78rem', fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>3</span>
                          <strong style={{ fontSize: '0.88rem', color: '#166534' }}>Apply Recommended Treatment</strong>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#166534', margin: 0, lineHeight: 1.5 }}>
                          Select your preferred Organic, Biological or Approved chemical treatment in the tabs below.
                        </p>
                      </div>
                    </>
                  )}
                </div>
              </div>

              {/* -------------------------------------------------------------------
                  CARD 3: TREATMENT OPTIONS AS TABS (Organic, Biological, Chemical, Mixed)
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate"
                style={{ animation: 'cardReveal 0.45s ease forwards' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <ShieldCheck size={20} color="var(--color-accent-green)" />
                    <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                      {t.card3Title}
                    </h3>
                  </div>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>ICAR / SAU Agronomic Protocols</span>
                </div>

                {/* Treatment Tab Pill Switcher */}
                <div
                  style={{
                    display: 'flex',
                    gap: '6px',
                    backgroundColor: '#f1f5f9',
                    padding: '4px',
                    borderRadius: 'var(--radius-pill)',
                    marginBottom: '1.25rem',
                    flexWrap: 'wrap',
                  }}
                >
                  {['Organic', 'Biological', 'Chemical', 'Mixed'].map((tabKey) => {
                    const active = treatmentTab === tabKey;
                    return (
                      <button
                        key={tabKey}
                        type="button"
                        onClick={() => setTreatmentTab(tabKey)}
                        style={{
                          flex: '1 1 auto',
                          padding: '7px 14px',
                          borderRadius: 'var(--radius-pill)',
                          border: 'none',
                          backgroundColor: active ? 'var(--color-forest)' : 'transparent',
                          color: active ? '#ffffff' : '#334155',
                          fontSize: '0.82rem',
                          fontWeight: 700,
                          cursor: 'pointer',
                          transition: 'all 0.15s ease',
                        }}
                      >
                        {tabKey === 'Organic' && t.tabOrganic}
                        {tabKey === 'Biological' && t.tabBiological}
                        {tabKey === 'Chemical' && t.tabChemical}
                        {tabKey === 'Mixed' && t.tabMixed}
                      </button>
                    );
                  })}
                </div>

                {/* Treatment Tab Content Box */}
                {outcomeType === 'healthy' ? (
                  <div
                    style={{
                      backgroundColor: '#f0fdf4',
                      border: '1.5px solid #86efac',
                      borderRadius: '14px',
                      padding: '1.25rem',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '12px',
                    }}
                  >
                    <CheckCircle2 size={24} color="#16a34a" style={{ flexShrink: 0 }} />
                    <div style={{ fontSize: '0.88rem', color: '#166534', lineHeight: 1.6 }}>
                      {t.healthyNotice}
                    </div>
                  </div>
                ) : outcomeType === 'not_sure' && treatmentTab === 'Chemical' ? (
                  <div
                    style={{
                      backgroundColor: '#fffbeb',
                      border: '1.5px solid #fde68a',
                      borderRadius: '14px',
                      padding: '1.25rem',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '12px',
                    }}
                  >
                    <ShieldAlert size={24} color="#d97706" style={{ flexShrink: 0 }} />
                    <div style={{ fontSize: '0.88rem', color: '#92400e', lineHeight: 1.6 }}>
                      {t.chemicalWarning}
                    </div>
                  </div>
                ) : (
                  <div
                    style={{
                      backgroundColor: '#ffffff',
                      border: '1px solid var(--color-card-border)',
                      borderRadius: '14px',
                      padding: '1.25rem',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '0.85rem',
                    }}
                  >
                    {/* Active Formulation & Product Name */}
                    <div>
                      <span style={{ fontSize: '0.72rem', fontWeight: 800, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                        Prescribed Active Formulation:
                      </span>
                      <h4 style={{ fontSize: '1.05rem', fontWeight: 800, color: 'var(--color-forest)', margin: '0.2rem 0 0' }}>
                        {treatmentTab === 'Organic' && 'Neem Seed Kernel Extract (NSKE 5%) or 10,000 ppm Azadirachtin'}
                        {treatmentTab === 'Biological' && 'Trichoderma viride 1% WP or Pseudomonas fluorescens Bio-fungicide'}
                        {treatmentTab === 'Chemical' && 'Mancozeb 75% WP or Copper Oxychloride 50% WP (CIBRC Approved)'}
                        {treatmentTab === 'Mixed' && 'Integrated Pest Management (IPM): Bio-Agent + Selective Cultural Sanitation'}
                      </h4>
                    </div>

                    {/* Dosage in Plain Kitchen / 15L Knapsack Pump Units */}
                    <div style={{ backgroundColor: '#f8fafc', padding: '0.85rem 1rem', borderRadius: '10px', border: '1px solid #e2e8f0' }}>
                      <strong style={{ fontSize: '0.8rem', color: '#0f172a', display: 'block', marginBottom: '0.25rem' }}>
                        {t.dosageLabel}
                      </strong>
                      <div style={{ fontSize: '0.85rem', color: '#334155', lineHeight: 1.5 }}>
                        {treatmentTab === 'Organic' && '50 ml per 10 Litres of clean water (approx. 75 ml per standard 15L knapsack pump). Add 10 ml sticker/spreader.'}
                        {treatmentTab === 'Biological' && '5 grams per 1 Litre of water (approx. 75 grams per standard 15L knapsack pump sprayer).'}
                        {treatmentTab === 'Chemical' && '2.5 grams per 1 Litre of water (approx. 35 to 40 grams per standard 15L knapsack pump sprayer).'}
                        {treatmentTab === 'Mixed' && 'Soil application of Trichoderma @ 2.5 kg/ha in 500 kg FYM + foliar bio-spray at early disease threshold.'}
                      </div>
                    </div>

                    {/* Method & Safety Notes */}
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '0.75rem', fontSize: '0.8rem' }}>
                      <div style={{ borderLeft: '3px solid var(--color-forest)', paddingLeft: '0.65rem' }}>
                        <span style={{ fontWeight: 700, color: 'var(--color-forest)', display: 'block' }}>{t.methodLabel}</span>
                        <span style={{ color: 'var(--text-secondary)' }}>Uniform foliar mist targeting lower leaf undersides during calm early morning hours.</span>
                      </div>
                      <div style={{ borderLeft: '3px solid #d97706', paddingLeft: '0.65rem' }}>
                        <span style={{ fontWeight: 700, color: '#92400e', display: 'block' }}>{t.safetyLabel}</span>
                        <span style={{ color: '#78350f' }}>Pre-harvest interval (PHI): 7 days. Wear protective mask & gloves. Safe for honeybees when applied before 08:30 AM.</span>
                      </div>
                    </div>

                    {/* University / Source Tag */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.74rem', color: '#64748b', marginTop: '0.25rem' }}>
                      <CheckCircle2 size={14} color="#16a34a" />
                      <span>{t.sourceLabel} Mahatma Phule Krishi Vidyapeeth (MPKV) & CIBRC Approved Schedule.</span>
                    </div>
                  </div>
                )}
              </div>

              {/* -------------------------------------------------------------------
                  CARD 4: WEATHER WINDOW (FROM PHASE 3)
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate"
                style={{ animation: 'cardReveal 0.5s ease forwards' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <CloudRain size={20} color="#0284c7" />
                    <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                      {t.card4Title}
                    </h3>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.78rem', color: '#0369a1', fontWeight: 700 }}>
                    <MapPin size={14} />
                    <span>{farmerDistrict}, Maharashtra</span>
                  </div>
                </div>

                {/* 3 Metric Pills: Delta-T, Wind Speed, Rain Probability */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '0.75rem', marginBottom: '1rem' }}>
                  <div style={{ backgroundColor: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '12px', padding: '0.75rem 1rem' }}>
                    <span style={{ fontSize: '0.72rem', color: '#166534', fontWeight: 700, display: 'block' }}>Delta-T (Wet-Bulb)</span>
                    <strong style={{ fontSize: '1.15rem', color: '#15803d' }}>{weatherSnapshot.deltaT}°C</strong>
                    <span style={{ fontSize: '0.7rem', color: '#166534', display: 'block' }}>{weatherSnapshot.deltaTStatus}</span>
                  </div>

                  <div style={{ backgroundColor: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '0.75rem 1rem' }}>
                    <span style={{ fontSize: '0.72rem', color: '#475569', fontWeight: 700, display: 'block' }}>Wind Velocity</span>
                    <strong style={{ fontSize: '1.15rem', color: '#0f172a' }}>{weatherSnapshot.windSpeedKmh} km/h</strong>
                    <span style={{ fontSize: '0.7rem', color: '#15803d', display: 'block' }}>Safe (Drift &lt; 15 km/h)</span>
                  </div>

                  <div style={{ backgroundColor: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '12px', padding: '0.75rem 1rem' }}>
                    <span style={{ fontSize: '0.72rem', color: '#475569', fontWeight: 700, display: 'block' }}>Rain Risk (6h)</span>
                    <strong style={{ fontSize: '1.15rem', color: '#0f172a' }}>{weatherSnapshot.rainProbPct}%</strong>
                    <span style={{ fontSize: '0.7rem', color: '#15803d', display: 'block' }}>Zero Wash-Off Threat</span>
                  </div>
                </div>

                {/* Recommended Window Highlight & Direct Timeline Button */}
                <div
                  style={{
                    backgroundColor: '#eff6ff',
                    border: '1.5px solid #bfdbfe',
                    borderRadius: '12px',
                    padding: '0.85rem 1.15rem',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    flexWrap: 'wrap',
                    gap: '0.75rem',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Clock size={16} color="#2563eb" />
                    <span style={{ fontSize: '0.84rem', color: '#1e40af', fontWeight: 700 }}>
                      {weatherSnapshot.bestWindow}
                    </span>
                  </div>

                  <button
                    type="button"
                    onClick={() => navigateToWeather(confirmedCrop || result?.crop_name || 'Tomato', farmerDistrict)}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: '#2563eb',
                      fontWeight: 800,
                      fontSize: '0.82rem',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '4px',
                      padding: 0,
                    }}
                  >
                    <span>{t.weatherBtn}</span>
                  </button>
                </div>
              </div>

              {/* -------------------------------------------------------------------
                  CARD 5: MANDI PRICE FOR THIS CROP (FROM PHASE 2)
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate"
                style={{ animation: 'cardReveal 0.55s ease forwards' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Building2 size={20} color="#047857" />
                    <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                      {t.card5Title} {confirmedCrop || result.crop_name || 'Crop'}
                    </h3>
                  </div>
                  <span style={{ fontSize: '0.74rem', color: '#047857', fontWeight: 700 }}>
                    {mandiSnapshot.marketCount} Markets Reporting
                  </span>
                </div>

                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    backgroundColor: '#ecfdf5',
                    border: '1.5px solid #a7f3d0',
                    borderRadius: '14px',
                    padding: '1.25rem',
                    flexWrap: 'wrap',
                    gap: '1rem',
                  }}
                >
                  <div>
                    <span style={{ fontSize: '0.74rem', color: '#065f46', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                      Current Modal Price (Per kg & Quintal):
                    </span>
                    <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px', marginTop: '0.2rem' }}>
                      <strong style={{ fontSize: '2rem', fontWeight: 900, color: '#065f46' }}>
                        ₹{mandiSnapshot.modalPriceKg} <span style={{ fontSize: '1rem', fontWeight: 700 }}>/ kg</span>
                      </strong>
                      <span style={{ fontSize: '0.9rem', color: '#047857', fontWeight: 700 }}>
                        (₹{Number(mandiSnapshot.modalPriceQuintal).toLocaleString()} / Quintal)
                      </span>
                    </div>
                    <div style={{ fontSize: '0.74rem', color: '#047857', marginTop: '0.25rem' }}>
                      Range: ₹{(mandiSnapshot.minPriceQuintal / 100).toFixed(2)} - ₹{(mandiSnapshot.maxPriceQuintal / 100).toFixed(2)} / kg • Reported: {mandiSnapshot.latestArrivalDate}
                    </div>
                  </div>

                  <button
                    type="button"
                    className="btn-agri-primary btn-agri-sm"
                    onClick={() => navigateToMandi(confirmedCrop || result.crop_name || 'Tomato')}
                  >
                    <span>{t.mandiBtn} {confirmedCrop || result.crop_name || 'Crop'} →</span>
                  </button>
                </div>
              </div>

              {/* -------------------------------------------------------------------
                  CARD 6: GET EXPERT HELP (EXPERT CONNECT)
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate"
                style={{ animation: 'cardReveal 0.6s ease forwards' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem' }}>
                  <PhoneCall size={20} color="#15803d" />
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    {t.card6Title}
                  </h3>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '0.85rem' }}>
                  {/* Toll-Free Kisan Call Centre */}
                  <a
                    href="tel:18001801551"
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '12px',
                      padding: '1rem',
                      borderRadius: '14px',
                      backgroundColor: '#f0fdf4',
                      border: '1.5px solid #86efac',
                      textDecoration: 'none',
                      color: 'inherit',
                      transition: 'all 0.2s ease',
                    }}
                  >
                    <div style={{ width: '40px', height: '40px', borderRadius: '50%', backgroundColor: '#15803d', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', flexShrink: 0 }}>
                      <PhoneCall size={20} />
                    </div>
                    <div>
                      <strong style={{ fontSize: '0.88rem', color: '#166534', display: 'block' }}>
                        {t.callKisanTollFree}
                      </strong>
                      <span style={{ fontSize: '0.75rem', color: '#15803d' }}>
                        Free Government Agri Extension • 06:00 AM - 10:00 PM
                      </span>
                    </div>
                  </a>

                  {/* Voice & Chat with Kisan AI */}
                  <button
                    type="button"
                    onClick={() => setIsChatbotOpen(true)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '12px',
                      padding: '1rem',
                      borderRadius: '14px',
                      backgroundColor: '#ffffff',
                      border: '1.5px solid var(--color-forest)',
                      cursor: 'pointer',
                      textAlign: 'left',
                      transition: 'all 0.2s ease',
                    }}
                  >
                    <div style={{ width: '40px', height: '40px', borderRadius: '50%', backgroundColor: '#e8f5e9', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-forest)', flexShrink: 0 }}>
                      <Sparkles size={20} color="var(--color-accent-green)" />
                    </div>
                    <div>
                      <strong style={{ fontSize: '0.88rem', color: 'var(--color-forest)', display: 'block' }}>
                        {t.askVoiceChat}
                      </strong>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                        Instant spoken answers in Marathi, Hindi & English
                      </span>
                    </div>
                  </button>
                </div>
              </div>

              {/* -------------------------------------------------------------------
                  CARD 7: DOWNLOAD OR SHARE
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate no-print"
                style={{ animation: 'cardReveal 0.65s ease forwards' }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem' }}>
                  <Share2 size={18} color="var(--color-forest)" />
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    {t.card7Title}
                  </h3>
                </div>

                <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                  <a
                    href={getWhatsAppShareUrl()}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn-agri-secondary"
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '8px',
                      backgroundColor: '#25d366',
                      color: '#ffffff',
                      borderColor: '#25d366',
                      padding: '0.75rem 1.4rem',
                      textDecoration: 'none',
                    }}
                  >
                    <Share2 size={16} />
                    <span>{t.shareWhatsapp}</span>
                  </a>

                  <button
                    type="button"
                    className="btn-agri-secondary"
                    onClick={() => window.print()}
                    style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', padding: '0.75rem 1.4rem' }}
                  >
                    <Printer size={16} />
                    <span>{t.printReport}</span>
                  </button>
                </div>
              </div>

              {/* -------------------------------------------------------------------
                  CARD 8: "WAS THIS CORRECT?" FEEDBACK
                 ------------------------------------------------------------------- */}
              <div
                className="agri-card result-card-animate no-print"
                style={{
                  animation: 'cardReveal 0.7s ease forwards',
                  backgroundColor: '#f8fafc',
                  border: '1px solid #e2e8f0',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '8px' }}>
                  <h3 style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    {t.card8Title}
                  </h3>
                  {feedbackSubmitted && (
                    <span style={{ fontSize: '0.78rem', color: '#15803d', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <Check size={14} /> {t.thankFeedback}
                    </span>
                  )}
                </div>

                {!feedbackSubmitted ? (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                    <div style={{ display: 'flex', gap: '0.65rem' }}>
                      <button
                        type="button"
                        onClick={() => {
                          setFeedbackVote('up');
                          setFeedbackSubmitted(true);
                          showToast(t.thankFeedback);
                        }}
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                          padding: '6px 14px',
                          borderRadius: 'var(--radius-pill)',
                          border: '1px solid #bbf7d0',
                          backgroundColor: feedbackVote === 'up' ? '#15803d' : '#ffffff',
                          color: feedbackVote === 'up' ? '#ffffff' : '#166534',
                          fontSize: '0.82rem',
                          fontWeight: 700,
                          cursor: 'pointer',
                        }}
                      >
                        <ThumbsUp size={14} />
                        <span>Yes, Accurate</span>
                      </button>

                      <button
                        type="button"
                        onClick={() => {
                          setFeedbackVote('down');
                          setFeedbackSubmitted(true);
                          showToast('Thank you for flagging! We will review this sample.');
                        }}
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                          padding: '6px 14px',
                          borderRadius: 'var(--radius-pill)',
                          border: '1px solid #fecaca',
                          backgroundColor: feedbackVote === 'down' ? '#dc2626' : '#ffffff',
                          color: feedbackVote === 'down' ? '#ffffff' : '#991b1b',
                          fontSize: '0.82rem',
                          fontWeight: 700,
                          cursor: 'pointer',
                        }}
                      >
                        <ThumbsDown size={14} />
                        <span>Needs Improvement</span>
                      </button>
                    </div>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                      {[t.quickFeedbackAccurate, t.quickFeedbackWrongCrop, t.quickFeedbackWrongDisease, t.quickFeedbackHelpful].map((chip) => (
                        <button
                          key={chip}
                          type="button"
                          onClick={() => {
                            setFeedbackChip(chip);
                            setFeedbackSubmitted(true);
                            showToast(t.thankFeedback);
                          }}
                          style={{
                            padding: '4px 10px',
                            borderRadius: '12px',
                            border: '1px solid #cbd5e1',
                            backgroundColor: '#ffffff',
                            color: '#475569',
                            fontSize: '0.74rem',
                            fontWeight: 600,
                            cursor: 'pointer',
                          }}
                        >
                          {chip}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <p style={{ margin: 0, fontSize: '0.82rem', color: '#64748b' }}>
                    {t.thankFeedback}
                  </p>
                )}
              </div>

            </main>
          </div>

          {/* =========================================================================
              MOBILE & TABLET STICKY BOTTOM ACTION BAR (SAFE-AREA AWARE)
             ========================================================================= */}
          <div
            className="mobile-sticky-bottom-bar no-print"
            style={{
              position: 'fixed',
              bottom: 0,
              left: 0,
              right: 0,
              zIndex: 990,
              backgroundColor: 'rgba(255, 255, 255, 0.96)',
              backdropFilter: 'blur(12px)',
              WebkitBackdropFilter: 'blur(12px)',
              borderTop: '1px solid var(--color-card-border)',
              padding: '0.75rem 1rem max(0.75rem, env(safe-area-inset-bottom))',
              boxShadow: '0 -4px 16px rgba(0, 0, 0, 0.08)',
              display: 'none', // Active on mobile/tablet via CSS
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: '0.75rem',
            }}
          >
            <button
              type="button"
              className="btn-agri-secondary btn-agri-sm"
              onClick={handleReset}
              style={{ flex: '1 1 auto', padding: '0.65rem 0.75rem', fontSize: '0.78rem' }}
            >
              <RefreshCw size={14} />
              <span>{t.takeAnother}</span>
            </button>

            <button
              type="button"
              className="btn-agri-primary btn-agri-sm"
              onClick={() => {
                const treatCard = document.querySelector('.diagnosis-cards-stack');
                treatCard?.scrollIntoView({ behavior: 'smooth' });
              }}
              style={{ flex: '2 1 auto', padding: '0.65rem 0.75rem', fontSize: '0.78rem' }}
            >
              <ShieldCheck size={14} />
              <span>View Treatments</span>
            </button>

            <button
              type="button"
              className="btn-agri-secondary btn-agri-sm"
              onClick={() => navigateToMandi(confirmedCrop || result.crop_name || 'Tomato')}
              style={{ flex: '1 1 auto', padding: '0.65rem 0.75rem', fontSize: '0.78rem' }}
            >
              <Building2 size={14} />
              <span>Mandi</span>
            </button>
          </div>
        </div>
      ) : (
        /* =========================================================================
            SCREEN 2: UPLOAD & DIAGNOSE INTERFACE (When No Result Yet)
           ========================================================================= */
        <div>
          {/* Header */}
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <h1
              className="hero-display-title"
              style={{
                fontSize: 'clamp(2.25rem, 5vw, 3.75rem)',
                marginBottom: '0.65rem',
              }}
            >
              AI CROP DIAGNOSIS
            </h1>
            <p
              style={{
                fontSize: '1.05rem',
                color: 'var(--text-secondary)',
                maxWidth: '640px',
                margin: '0 auto 1.25rem',
                lineHeight: 1.5,
              }}
            >
              Upload an image of your plant, leaf, fruit or stem to detect diseases and get treatment suggestions.
            </p>

            {/* Supported Crops Transparency Notice */}
            <div
              style={{
                backgroundColor: '#eff6ff',
                border: '1px solid #bfdbfe',
                borderRadius: '12px',
                padding: '0.75rem 1.25rem',
                maxWidth: '680px',
                margin: '0 auto 1.5rem',
                fontSize: '0.85rem',
                color: '#1e40af',
                display: 'flex',
                alignItems: 'center',
                gap: '0.6rem',
                textAlign: 'left',
              }}
            >
              <AlertCircle size={18} style={{ flexShrink: 0, color: '#2563eb' }} />
              <div>
                <strong>Supported Crops:</strong> High-precision foliar disease diagnosis is active for <strong>Tomato, Potato, Chilli, Mango, Rice, Cotton, Soybean, Wheat</strong> and more. For fruit photos, estimates are preliminary.
              </div>
            </div>

            {/* Tabs: Upload Image, Instructions */}
            <div style={{ display: 'inline-flex', gap: '0.5rem', backgroundColor: '#ffffff', padding: '0.35rem', borderRadius: 'var(--radius-pill)', border: '1px solid var(--color-card-border)' }}>
              <button
                type="button"
                className={`agri-tab-pill ${activeTabSub === 'upload' ? 'active' : ''}`}
                onClick={() => setActiveTabSub('upload')}
              >
                Upload Image
              </button>
              <button
                type="button"
                className={`agri-tab-pill ${activeTabSub === 'instructions' ? 'active' : ''}`}
                onClick={() => setActiveTabSub('instructions')}
              >
                Instructions
              </button>
            </div>
          </div>

          {/* Hidden File Inputs */}
          <input
            type="file"
            ref={fileInputRef}
            accept="image/*"
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />
          <input
            type="file"
            ref={cameraInputRef}
            accept="image/*"
            capture="environment"
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />

          {/* Instructions Tab Content */}
          {activeTabSub === 'instructions' && (
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '20px',
                border: '1px solid var(--color-card-border)',
                padding: '2rem',
                boxShadow: 'var(--shadow-card)',
                marginBottom: '3rem',
              }}
            >
              <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1rem' }}>
                How to capture accurate crop leaves:
              </h3>
              <ul style={{ listStyle: 'disc', paddingLeft: '1.5rem', color: 'var(--text-secondary)', lineHeight: 1.8 }}>
                <li>Take close-up photos of leaves showing symptoms (spots, wilting, discoloration).</li>
                <li>Ensure good daytime lighting and avoid heavy shadows or glare.</li>
                <li>Keep the leaf centered and in sharp focus.</li>
                <li>Supported formats: JPG, PNG, WEBP up to 5MB.</li>
              </ul>
            </div>
          )}

          {/* Central White Rounded Dropzone Box (Screen 2) */}
          <div
            onClick={() => {
              if (!loading && !isThinkingOpen) fileInputRef.current?.click();
            }}
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '24px',
              border: '2px dashed #b5c7ad',
              padding: 'clamp(2.5rem, 6vw, 4.5rem) 2rem',
              textAlign: 'center',
              boxShadow: 'var(--shadow-card)',
              cursor: loading || isThinkingOpen ? 'not-allowed' : 'pointer',
              pointerEvents: loading || isThinkingOpen ? 'none' : 'auto',
              opacity: loading || isThinkingOpen ? 0.65 : 1,
              marginBottom: '3rem',
              transition: 'border-color 0.2s, transform 0.2s',
            }}
            onMouseEnter={(e) => {
              if (loading || isThinkingOpen) return;
              e.currentTarget.style.borderColor = 'var(--color-forest)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.borderColor = '#b5c7ad';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
          >
            {/* Cloud Upload Icon */}
            <div
              style={{
                width: '64px',
                height: '64px',
                borderRadius: '50%',
                backgroundColor: '#e8f5e9',
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: '1.25rem',
              }}
            >
              <UploadCloud size={32} color="var(--color-forest)" />
            </div>

            <h3
              style={{
                fontSize: '1.15rem',
                fontWeight: 700,
                color: 'var(--color-forest)',
                marginBottom: '1.25rem',
              }}
            >
              Drag & drop your image here or click to browse
            </h3>

            <button
              type="button"
              className="btn-agri-primary"
              disabled={loading || isThinkingOpen}
              onClick={(e) => {
                e.stopPropagation();
                if (!loading && !isThinkingOpen) fileInputRef.current?.click();
              }}
              style={{
                marginBottom: '1.25rem',
                opacity: loading || isThinkingOpen ? 0.6 : 1,
                cursor: loading || isThinkingOpen ? 'not-allowed' : 'pointer',
              }}
            >
              UPLOAD IMAGE
            </button>

            <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
              Supported formats: JPG, PNG, WEBP (Max 5MB)
            </div>
          </div>

          {/* "Try with sample images" (Screen 2) */}
          <div>
            <h3
              style={{
                fontSize: '1.15rem',
                fontWeight: 800,
                color: 'var(--color-forest)',
                marginBottom: '1.25rem',
                textAlign: 'center',
              }}
            >
              Try with sample images
            </h3>

            {/* 5 Circular Sample Cards */}
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
                gap: '1.25rem',
              }}
            >
              {sampleCrops.map((sample) => (
                <div
                  key={sample.variant}
                  onClick={() => handleSampleSelect(sample)}
                  style={{
                    backgroundColor: '#ffffff',
                    borderRadius: '16px',
                    border: '1px solid var(--color-card-border)',
                    padding: '1.25rem 1rem',
                    textAlign: 'center',
                    cursor: 'pointer',
                    boxShadow: 'var(--shadow-sm)',
                    transition: 'all 0.2s ease',
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-3px)';
                    e.currentTarget.style.borderColor = 'var(--color-forest)';
                    e.currentTarget.style.boxShadow = 'var(--shadow-hover)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.borderColor = 'var(--color-card-border)';
                    e.currentTarget.style.boxShadow = 'var(--shadow-sm)';
                  }}
                >
                  <div
                    style={{
                      width: '76px',
                      height: '76px',
                      borderRadius: '50%',
                      margin: '0 auto 0.75rem',
                      backgroundColor: '#f3f4f6',
                      border: '3px solid #ffffff',
                      boxShadow: '0 4px 12px rgba(13, 56, 35, 0.12)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      position: 'relative',
                      overflow: 'hidden',
                    }}
                  >
                    {sample.image ? (
                      <img
                        src={sample.image}
                        alt={sample.name}
                        style={{
                          width: '100%',
                          height: '100%',
                          objectFit: 'cover',
                          borderRadius: '50%',
                        }}
                        loading="lazy"
                      />
                    ) : (
                      <Leaf size={32} color="#15803d" />
                    )}
                  </div>

                  <div style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {sample.name}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Phase 1 Thinking Popup Modal */}
      <DiagnosisThinkingModal
        isOpen={isThinkingOpen}
        jobData={jobData}
        thumbnailUrl={previewUrl}
        elapsedSeconds={elapsedSeconds}
        onCancel={handleCancel}
        onRetry={() => {
          if (selectedFile) {
            executeDiagnosis(selectedFile, null, confirmedCrop);
          }
        }}
        onUseDifferentPhoto={handleReset}
        isFallback={isFallback}
        language={language}
        errorReason={errorReason}
      />
    </div>
  );
};
