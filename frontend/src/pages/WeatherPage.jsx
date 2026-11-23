import React, { useState, useEffect, useMemo } from 'react';
import { useApp } from '../context/AppContext';
import {
  fetchWeatherForecast,
  fetchWeatherDistricts,
} from '../api';
import {
  Sun,
  Cloud,
  CloudRain,
  CloudLightning,
  CloudSun,
  Wind,
  Droplets,
  Thermometer,
  ShieldCheck,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Clock,
  Calendar,
  MapPin,
  Activity,
  Sparkles,
  RefreshCw,
  Info,
  ChevronRight,
  Sprout,
  Share2,
  Navigation,
} from 'lucide-react';

const TRANSLATIONS = {
  English: {
    pageTitle: 'Agrometeorological Weather & Precision Advisory',
    subtitle: 'High-resolution microclimate forecasts, Delta-T spraying safety, ET0 irrigation demand, and disease prevention rules.',
    districtLabel: 'District',
    cropLabel: 'Target Crop',
    stageLabel: 'Growth Stage',
    refresh: 'Refresh Forecast',
    usingGps: 'Locating...',
    useGps: 'Use Current GPS',
    liveBadge: 'Live Microclimate',
    offlineBadge: 'Climatological Baseline',
    currentWeather: 'Current Weather',
    deltaTTitle: 'Delta-T (Wet Bulb Depression)',
    deltaTTooltip: 'Delta-T between 2°C and 8°C is optimal for foliar spray. Below 2°C fine droplets survive too long and drift; above 8°C droplets evaporate in mid-air before absorption.',
    sprayWindowTitle: 'Foliar Spraying Window',
    bestWindow: 'Recommended Spray Window',
    hourlyTimelineTitle: '48-Hour Hourly Spray Suitability Timeline',
    hourlyTimelineSub: 'Scrub or click hours to inspect hourly microclimate factors and safety justification.',
    sevenDayTitle: '7-Day Agronomic Forecast',
    diseaseRiskTitle: 'Pathogen Multiplication Risk Gauge',
    adviceCardsTitle: 'Agrometeorological Operations Advisory',
    sprayCard: 'Spraying Guidance',
    irrigationCard: 'Irrigation & Moisture (ET0)',
    fieldworkCard: 'Fieldwork & Soil Trafficability',
    harvestCard: 'Harvesting & Produce Drying',
    shareWhatsapp: 'Share Weather Advisory via WhatsApp',
    whyThisAdvice: 'Why this advice:',
    actionSteps: 'Preventative Agronomic Actions:',
    optimal: 'Optimal to Spray',
    caution: 'Marginal / Exercise Caution',
    unsafe: 'Do Not Spray / Unsafe',
    rainRisk: 'Rain Risk',
    windSpeed: 'Wind Velocity',
    humidity: 'Relative Humidity',
    evapoTrans: 'ET0 Evaporation',
    maxTemp: 'High',
    minTemp: 'Low',
  },
  Marathi: {
    pageTitle: 'कृषी हवामान व अचूक फवारणी सल्लागार',
    subtitle: 'स्थानिक हवामान अंदाज, डेल्टा-टी फवारणी सुरक्षा, बाष्पीभवन (ET0) सिंचन सल्ला आणि पीक रोग प्रतिबंधक नियम.',
    districtLabel: 'जिल्हा निवडा',
    cropLabel: 'लक्ष्य पीक',
    stageLabel: 'वाढीची अवस्था',
    refresh: 'ताजे अंदाज पहा',
    usingGps: 'स्थान शोधत आहे...',
    useGps: 'सध्याचे स्थान वापरा',
    liveBadge: 'थेट उपग्रह माहिती',
    offlineBadge: 'ऐतिहासिक हवामान आधार',
    currentWeather: 'सध्याचे हवामान',
    deltaTTitle: 'डेल्टा-टी (Delta-T निर्देशांक)',
    deltaTTooltip: 'फवारणीसाठी २°C ते ८°C डेल्टा-टी अत्यंत उत्तम मानला जातो. २°C पेक्षा कमी असल्यास थेंब वाहून जातात; ८°C पेक्षा जास्त असल्यास थेंब हवेतच सुकतात.',
    sprayWindowTitle: 'औषध फवारणी अनुकूलता',
    bestWindow: 'उत्कृष्ट फवारणी वेळ',
    hourlyTimelineTitle: '४८-तासांची तासनिहाय फवारणी वेळापत्रक',
    hourlyTimelineSub: 'प्रत्येक तासाचे तापमान, वारा आणि फवारणी योग्यता पाहण्यासाठी क्लिक करा.',
    sevenDayTitle: '७ दिवसांचा शेती हवामान अंदाज',
    diseaseRiskTitle: 'रोग प्रादुर्भाव व वाढीचा धोका',
    adviceCardsTitle: 'शेतकाम व व्यवस्थापन सल्ला',
    sprayCard: 'फवारणी मार्गदर्शन',
    irrigationCard: 'सिंचन व पाणी व्यवस्थापन (ET0)',
    fieldworkCard: 'मशागत व शेतातील कामे',
    harvestCard: 'काढणी व धान्य साठवणूक',
    shareWhatsapp: 'व्हॉट्सअ‍ॅपवर सल्ला शेअर करा',
    whyThisAdvice: 'सल्ल्यामागील शास्त्रीय कारण:',
    actionSteps: 'करावयाची प्रतिबंधक उपाययोजना:',
    optimal: 'फवारणीसाठी उत्तम',
    caution: 'सावधगिरी बाळगा',
    unsafe: 'फवारणी करू नका / धोका',
    rainRisk: 'पावसाची शक्यता',
    windSpeed: 'वाऱ्याचा वेग',
    humidity: 'हवेतील आर्द्रता',
    evapoTrans: 'दैनिक बाष्पीभवन',
    maxTemp: 'कमाल',
    minTemp: 'किमान',
  },
  Hindi: {
    pageTitle: 'कृषि मौसम एवं सटीक छिड़काव सलाहकार',
    subtitle: 'सटीक मौसम पूर्वानुमान, डेल्टा-टी स्प्रे सुरक्षा, वाष्पोत्सर्जन (ET0) सिंचाई मांग एवं रोग रोकथाम नियम।',
    districtLabel: 'जिला चुनें',
    cropLabel: 'फसल चुनें',
    stageLabel: 'फसल की अवस्था',
    refresh: 'पूर्वानुमान ताज़ा करें',
    usingGps: 'स्थान खोज रहे हैं...',
    useGps: 'वर्तमान स्थान उपयोग करें',
    liveBadge: 'लाइव मौसम डेटा',
    offlineBadge: 'मौसम सांख्यिकी आधार',
    currentWeather: 'वर्तमान मौसम',
    deltaTTitle: 'डेल्टा-टी (Delta-T इंडेक्स)',
    deltaTTooltip: 'छिड़काव हेतु 2°C से 8°C डेल्टा-टी सर्वोत्तम होता है। 2°C से नीचे दवा बह जाती है; 8°C से ऊपर बूंदें पत्ती तक पहुँचने से पहले ही सूख जाती हैं।',
    sprayWindowTitle: 'कीटनाशक/टॉनिक छिड़काव खिड़की',
    bestWindow: 'सर्वोत्तम छिड़काव समय',
    hourlyTimelineTitle: '48-घंटे की प्रति घंटा छिड़काव अनुकूलता समयरेखा',
    hourlyTimelineSub: 'प्रति घंटा मौसम, हवा गति और छिड़काव सुरक्षा कारणों की जाँच करें।',
    sevenDayTitle: '7-दिवसीय कृषि मौसम पूर्वानुमान',
    diseaseRiskTitle: 'रोग फैलाव एवं प्रकोप मीटर',
    adviceCardsTitle: 'कृषि कार्य एवं प्रबंधन सलाह',
    sprayCard: 'छिड़काव मार्गदर्शन',
    irrigationCard: 'सिंचाई एवं जल प्रबंधन (ET0)',
    fieldworkCard: 'खेत जुताई एवं कृषि कार्य',
    harvestCard: 'कटाई एवं भंडारण सुरक्षा',
    shareWhatsapp: 'व्हाट्सएप पर मौसम सलाह शेयर करें',
    whyThisAdvice: 'इस सलाह का वैज्ञानिक कारण:',
    actionSteps: 'रोकथाम हेतु महत्वपूर्ण कदम:',
    optimal: 'छिड़काव हेतु अनुकूल',
    caution: 'सावधानी बरतें',
    unsafe: 'छिड़काव न करें / नुकसान',
    rainRisk: 'बारिश की संभावना',
    windSpeed: 'हवा की गति',
    humidity: 'सापेक्षिक आर्द्रता',
    evapoTrans: 'दैनिक वाष्पीकरण',
    maxTemp: 'अधिकतम',
    minTemp: 'न्यूनतम',
  },
};

const COMMON_CROPS = [
  'Tomato',
  'Cotton',
  'Soybean',
  'Grapes',
  'Rice',
  'Wheat',
  'Sugarcane',
  'Onion',
  'Chilli',
  'Pomegranate',
  'Corn',
  'Potato',
];

const GROWTH_STAGES = [
  'Vegetative',
  'Flowering',
  'Fruiting',
  'Maturity / Harvest',
  'Seedling',
];

export const WeatherPage = () => {
  const { language, farmerDistrict, setFarmerDistrict, weatherTargetCrop } = useApp();
  const t = TRANSLATIONS[language] || TRANSLATIONS.English;

  // State
  const [districtsList, setDistrictsList] = useState([]);
  const [selectedDistrict, setSelectedDistrict] = useState(farmerDistrict || 'Nashik');
  const [selectedCrop, setSelectedCrop] = useState(weatherTargetCrop || 'Tomato');
  const [selectedStage, setSelectedStage] = useState('Vegetative');
  const [gpsCoords, setGpsCoords] = useState(null);
  const [isLocating, setIsLocating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [weatherData, setWeatherData] = useState(null);
  const [selectedHourIndex, setSelectedHourIndex] = useState(0);
  const [lastUpdated, setLastUpdated] = useState('');

  // 1. Fetch available Maharashtra districts on mount
  useEffect(() => {
    let isMounted = true;
    const loadDistricts = async () => {
      try {
        const data = await fetchWeatherDistricts();
        if (isMounted && Array.isArray(data) && data.length > 0) {
          setDistrictsList(data);
        }
      } catch (err) {
        console.warn('Could not load districts registry:', err);
      }
    };
    loadDistricts();
    return () => {
      isMounted = false;
    };
  }, []);

  // Update target crop if passed from diagnosis navigation
  useEffect(() => {
    if (weatherTargetCrop) {
      setSelectedCrop(weatherTargetCrop);
    }
  }, [weatherTargetCrop]);

  // 2. Fetch Forecast & Advisories
  const loadForecast = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        district: selectedDistrict,
        crop: selectedCrop,
        growth_stage: selectedStage,
      };
      if (gpsCoords) {
        params.latitude = gpsCoords.lat;
        params.longitude = gpsCoords.lon;
      }

      const res = await fetchWeatherForecast(params);
      if (res && res.status === 'success') {
        setWeatherData(res);
        setLastUpdated(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
      } else {
        setError('Weather telemetry currently unavailable. Please retry.');
      }
    } catch (err) {
      console.error('Weather load error:', err);
      setError('Could not connect to agrometeorological service.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadForecast();
  }, [selectedDistrict, selectedCrop, selectedStage, gpsCoords]);

  // Handle browser GPS geolocation
  const handleUseCurrentLocation = () => {
    if (!navigator.geolocation) {
      alert('Geolocation is not supported by your browser.');
      return;
    }
    setIsLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setGpsCoords({
          lat: pos.coords.latitude,
          lon: pos.coords.longitude,
        });
        setIsLocating(false);
      },
      (err) => {
        console.warn('GPS error:', err);
        setIsLocating(false);
        alert('Could not determine GPS coordinates. Reverting to selected district.');
      },
      { timeout: 8000 }
    );
  };

  // WhatsApp Share text generator
  const handleShareWhatsapp = () => {
    if (!weatherData) return;
    const current = weatherData.current || {};
    const advice = weatherData.advice || {};
    const spray = advice.spray || {};
    const text = `🌾 *Smart Agri AI Weather & Spray Advisory*
📍 *Location:* ${weatherData.district}
🌡️ *Temp:* ${current.temp_c}°C | *RH:* ${current.humidity_pct}%
💨 *Wind:* ${current.wind_speed_kmh} km/h | *Rain Prob:* ${current.rain_probability_pct}%
🎯 *Delta-T:* ${current.delta_t_c}°C (${current.delta_t_status})
🚜 *Spraying:* ${spray.badge} - ${spray.plain_reason}
⏰ *Best Window:* ${spray.best_window}`;

    window.open(`https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`, '_blank');
  };

  const current = weatherData?.current || {};
  const advice = weatherData?.advice || {};
  const spray = advice?.spray || {};
  const irrig = advice?.irrigation || {};
  const field = advice?.fieldwork || {};
  const diseaseRisk = advice?.disease_risk || {};
  const daily = weatherData?.daily || [];
  const hourly = weatherData?.hourly || [];

  const selectedHour = hourly[selectedHourIndex] || hourly[0] || {};

  // Status Chip Colors
  const getStatusColor = (status) => {
    if (status === 'green' || status === 'optimal' || status === 'favorable' || status === 'normal') {
      return { bg: '#dcfce7', text: '#15803d', border: '#86efac' };
    }
    if (status === 'amber' || status === 'caution' || status === 'delay' || status === 'reduce' || status === 'Moderate') {
      return { bg: '#fef3c7', text: '#b45309', border: '#fcd34d' };
    }
    return { bg: '#fee2e2', text: '#b91c1c', border: '#fca5a5' };
  };

  return (
    <div className="weather-page-container" style={{ maxWidth: '1240px', margin: '0 auto', padding: '24px 16px 80px' }}>
      {/* 1. Header & Title Banner */}
      <div style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--color-forest)', marginBottom: '6px' }}>
          <CloudSun size={28} color="var(--color-accent-green)" />
          <h1 style={{ fontSize: '1.85rem', fontWeight: 800, margin: 0, letterSpacing: '-0.02em' }}>
            {t.pageTitle}
          </h1>
        </div>
        <p style={{ color: '#4b5563', fontSize: '0.96rem', margin: 0, maxWidth: '850px' }}>
          {t.subtitle}
        </p>
      </div>

      {/* 2. Controls & Filter Bar (Sticky & Responsive) */}
      <div
        className="weather-controls-bar card"
        style={{
          background: '#ffffff',
          borderRadius: '16px',
          padding: '16px 20px',
          boxShadow: '0 4px 16px rgba(13, 56, 35, 0.06)',
          border: '1px solid var(--color-card-border)',
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '14px',
          alignItems: 'center',
          marginBottom: '24px',
        }}
      >
        {/* District Selector */}
        <div>
          <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 700, color: '#374151', marginBottom: '4px' }}>
            <MapPin size={13} style={{ display: 'inline', marginRight: '4px', verticalAlign: '-1px' }} />
            {t.districtLabel}
          </label>
          <select
            value={selectedDistrict}
            onChange={(e) => {
              setSelectedDistrict(e.target.value);
              setFarmerDistrict(e.target.value);
              setGpsCoords(null);
            }}
            style={{
              width: '100%',
              padding: '9px 12px',
              borderRadius: '10px',
              border: '1.5px solid #d1d5db',
              fontSize: '0.92rem',
              fontWeight: 600,
              color: 'var(--color-forest)',
              background: '#f9fafb',
            }}
          >
            {districtsList.map((d) => (
              <option key={d.name} value={d.name}>
                {d.name}
              </option>
            ))}
          </select>
        </div>

        {/* Target Crop Selector */}
        <div>
          <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 700, color: '#374151', marginBottom: '4px' }}>
            <Sprout size={13} style={{ display: 'inline', marginRight: '4px', verticalAlign: '-1px' }} />
            {t.cropLabel}
          </label>
          <select
            value={selectedCrop}
            onChange={(e) => setSelectedCrop(e.target.value)}
            style={{
              width: '100%',
              padding: '9px 12px',
              borderRadius: '10px',
              border: '1.5px solid #d1d5db',
              fontSize: '0.92rem',
              fontWeight: 600,
              color: 'var(--color-forest)',
              background: '#f9fafb',
            }}
          >
            {COMMON_CROPS.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        {/* Growth Stage Selector */}
        <div>
          <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 700, color: '#374151', marginBottom: '4px' }}>
            <Activity size={13} style={{ display: 'inline', marginRight: '4px', verticalAlign: '-1px' }} />
            {t.stageLabel}
          </label>
          <select
            value={selectedStage}
            onChange={(e) => setSelectedStage(e.target.value)}
            style={{
              width: '100%',
              padding: '9px 12px',
              borderRadius: '10px',
              border: '1.5px solid #d1d5db',
              fontSize: '0.92rem',
              fontWeight: 600,
              color: 'var(--color-forest)',
              background: '#f9fafb',
            }}
          >
            {GROWTH_STAGES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>

        {/* Action Buttons: GPS & Refresh */}
        <div style={{ display: 'flex', gap: '8px', alignSelf: 'flex-end', height: '42px' }}>
          <button
            type="button"
            onClick={handleUseCurrentLocation}
            disabled={isLocating}
            style={{
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '6px',
              background: gpsCoords ? '#e0f2fe' : '#f3f4f6',
              color: gpsCoords ? '#0369a1' : '#374151',
              border: '1px solid #d1d5db',
              borderRadius: '10px',
              fontWeight: 600,
              fontSize: '0.85rem',
              cursor: 'pointer',
              transition: 'all 0.2s',
            }}
            title="Locate via device GPS"
          >
            <Navigation size={14} />
            <span>{isLocating ? t.usingGps : t.useGps}</span>
          </button>

          <button
            type="button"
            onClick={loadForecast}
            style={{
              padding: '0 16px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              background: 'var(--color-forest)',
              color: '#ffffff',
              border: 'none',
              borderRadius: '10px',
              cursor: 'pointer',
              fontWeight: 600,
              fontSize: '0.88rem',
            }}
            title={t.refresh}
          >
            <RefreshCw size={15} style={{ animation: loading ? 'spin 1s linear infinite' : 'none' }} />
          </button>
        </div>
      </div>

      {/* 3. Severe Weather Alert Banner (If Applicable) */}
      {(current.rain_probability_pct >= 60 || current.wind_speed_kmh >= 22 || current.temp_c >= 38) && (
        <div
          style={{
            background: '#fff1f2',
            border: '1.5px solid #fecdd3',
            borderRadius: '14px',
            padding: '14px 18px',
            marginBottom: '24px',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            boxShadow: '0 4px 12px rgba(225, 29, 72, 0.08)',
          }}
        >
          <AlertTriangle size={24} color="#e11d48" style={{ flexShrink: 0 }} />
          <div style={{ flex: 1 }}>
            <strong style={{ color: '#9f1239', fontSize: '0.94rem' }}>
              Microclimate Warning for {selectedDistrict}:
            </strong>
            <p style={{ margin: '2px 0 0', color: '#be123c', fontSize: '0.88rem' }}>
              {current.temp_c >= 38 && `Extreme heat (${current.temp_c}°C) warning for farm workers. `}
              {current.rain_probability_pct >= 60 && `High rain wash-off risk (${current.rain_probability_pct}% probability). `}
              {current.wind_speed_kmh >= 22 && `High wind drift hazard (${current.wind_speed_kmh} km/h). `}
              Review the detailed advice cards below before commencing field applications.
            </p>
          </div>
        </div>
      )}

      {/* Loading Skeleton */}
      {loading && !weatherData && (
        <div style={{ padding: '40px 0', textAlign: 'center' }}>
          <div className="skeleton" style={{ height: '180px', borderRadius: '16px', marginBottom: '20px' }} />
          <div className="skeleton" style={{ height: '240px', borderRadius: '16px' }} />
        </div>
      )}

      {/* 4. Current Weather & Key Agronomic Metrics Card */}
      {weatherData && (
        <>
          <div
            className="weather-hero-card"
            style={{
              background: 'linear-gradient(135deg, #0d3823 0%, #155e38 100%)',
              color: '#ffffff',
              borderRadius: '20px',
              padding: '24px 28px',
              marginBottom: '24px',
              boxShadow: '0 12px 32px -8px rgba(13, 56, 35, 0.35)',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            {/* Background Ambient Leaf Glow */}
            <div
              style={{
                position: 'absolute',
                top: '-40px',
                right: '-40px',
                width: '180px',
                height: '180px',
                background: 'radial-gradient(circle, rgba(134, 239, 172, 0.2) 0%, transparent 70%)',
                borderRadius: '50%',
                pointerEvents: 'none',
              }}
            />

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '16px' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
                  <span
                    style={{
                      background: weatherData.is_live ? 'rgba(34, 197, 94, 0.25)' : 'rgba(234, 179, 8, 0.25)',
                      color: weatherData.is_live ? '#86efac' : '#fde047',
                      border: `1px solid ${weatherData.is_live ? '#4ade80' : '#facc15'}`,
                      borderRadius: '999px',
                      padding: '3px 10px',
                      fontSize: '0.74rem',
                      fontWeight: 700,
                      textTransform: 'uppercase',
                      letterSpacing: '0.04em',
                    }}
                  >
                    {weatherData.is_live ? t.liveBadge : t.offlineBadge}
                  </span>
                  <span style={{ fontSize: '0.8rem', color: '#cbd5e1' }}>
                    Updated {lastUpdated} • {weatherData.source}
                  </span>
                </div>

                <h2 style={{ fontSize: '2.1rem', fontWeight: 900, margin: '4px 0', letterSpacing: '-0.02em' }}>
                  {weatherData.district}
                </h2>
                <div style={{ fontSize: '0.92rem', color: '#a7f3d0', fontWeight: 600 }}>
                  Crop Target: {selectedCrop} ({selectedStage})
                </div>
              </div>

              {/* Animated Temperature & Weather Icon */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: '2.8rem', fontWeight: 900, lineHeight: 1 }}>
                    {current.temp_c}°C
                  </div>
                  <div style={{ fontSize: '0.82rem', color: '#cbd5e1', marginTop: '4px' }}>
                    {t.maxTemp} {daily[0]?.temp_max_c || current.temp_c}°C • {t.minTemp} {daily[0]?.temp_min_c || current.temp_c - 6}°C
                  </div>
                </div>

                {/* Animated SVG Weather Icon */}
                <div
                  style={{
                    width: '68px',
                    height: '68px',
                    borderRadius: '50%',
                    background: 'rgba(255, 255, 255, 0.12)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    backdropFilter: 'blur(8px)',
                  }}
                >
                  {current.rain_probability_pct >= 40 ? (
                    <CloudRain size={36} color="#93c5fd" />
                  ) : current.temp_c >= 32 ? (
                    <Sun size={36} color="#fde047" style={{ animation: 'spin 20s linear infinite' }} />
                  ) : (
                    <CloudSun size={36} color="#86efac" />
                  )}
                </div>
              </div>
            </div>

            {/* Microclimate Factors Grid (Humidity, Wind, Rain, ET0 & Delta-T) */}
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
                gap: '12px',
                marginTop: '22px',
                paddingTop: '18px',
                borderTop: '1px solid rgba(255, 255, 255, 0.15)',
              }}
            >
              <div style={{ background: 'rgba(255, 255, 255, 0.08)', padding: '10px 14px', borderRadius: '12px' }}>
                <div style={{ fontSize: '0.74rem', color: '#cbd5e1', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Droplets size={13} color="#93c5fd" />
                  <span>{t.humidity}</span>
                </div>
                <div style={{ fontSize: '1.18rem', fontWeight: 800, marginTop: '2px' }}>
                  {current.humidity_pct}%
                </div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.08)', padding: '10px 14px', borderRadius: '12px' }}>
                <div style={{ fontSize: '0.74rem', color: '#cbd5e1', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Wind size={13} color="#a7f3d0" />
                  <span>{t.windSpeed}</span>
                </div>
                <div style={{ fontSize: '1.18rem', fontWeight: 800, marginTop: '2px' }}>
                  {current.wind_speed_kmh} <span style={{ fontSize: '0.75rem', fontWeight: 600 }}>km/h</span>
                </div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.08)', padding: '10px 14px', borderRadius: '12px' }}>
                <div style={{ fontSize: '0.74rem', color: '#cbd5e1', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <CloudRain size={13} color="#60a5fa" />
                  <span>{t.rainRisk}</span>
                </div>
                <div style={{ fontSize: '1.18rem', fontWeight: 800, marginTop: '2px' }}>
                  {current.rain_probability_pct}%
                </div>
              </div>

              <div style={{ background: 'rgba(255, 255, 255, 0.08)', padding: '10px 14px', borderRadius: '12px' }}>
                <div style={{ fontSize: '0.74rem', color: '#cbd5e1', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Thermometer size={13} color="#fca5a5" />
                  <span>{t.evapoTrans}</span>
                </div>
                <div style={{ fontSize: '1.18rem', fontWeight: 800, marginTop: '2px' }}>
                  {current.et0_mm} <span style={{ fontSize: '0.75rem', fontWeight: 600 }}>mm/day</span>
                </div>
              </div>

              {/* Delta-T Highlight Badge */}
              <div
                style={{
                  background: 'rgba(255, 255, 255, 0.16)',
                  padding: '10px 14px',
                  borderRadius: '12px',
                  border: '1.5px solid rgba(134, 239, 172, 0.4)',
                }}
              >
                <div style={{ fontSize: '0.74rem', color: '#86efac', display: 'flex', alignItems: 'center', gap: '5px', fontWeight: 700 }}>
                  <Sparkles size={13} color="#86efac" />
                  <span>Delta-T (Depression)</span>
                </div>
                <div style={{ fontSize: '1.2rem', fontWeight: 900, marginTop: '2px', color: '#ffffff' }}>
                  {current.delta_t_c}°C
                </div>
                <div style={{ fontSize: '0.72rem', color: '#86efac', fontWeight: 600 }}>
                  {current.delta_t_status}
                </div>
              </div>
            </div>
          </div>

          {/* 5. Precision Foliar Spraying Window Suite */}
          <div
            className="spray-window-card card"
            style={{
              background: '#ffffff',
              borderRadius: '20px',
              padding: '24px 28px',
              border: `1.5px solid ${getStatusColor(spray.status).border}`,
              boxShadow: '0 8px 24px rgba(13, 56, 35, 0.06)',
              marginBottom: '24px',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '12px', marginBottom: '14px' }}>
              <div>
                <span
                  style={{
                    background: getStatusColor(spray.status).bg,
                    color: getStatusColor(spray.status).text,
                    border: `1.5px solid ${getStatusColor(spray.status).border}`,
                    borderRadius: '999px',
                    padding: '4px 14px',
                    fontSize: '0.85rem',
                    fontWeight: 800,
                    textTransform: 'uppercase',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                  }}
                >
                  {spray.status === 'green' ? <CheckCircle2 size={16} /> : <AlertTriangle size={16} />}
                  {spray.badge}
                </span>

                <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)', margin: '10px 0 4px' }}>
                  {t.sprayWindowTitle}
                </h3>
              </div>

              {/* Share button */}
              <button
                type="button"
                onClick={handleShareWhatsapp}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '8px 14px',
                  borderRadius: '10px',
                  background: '#25D366',
                  color: '#ffffff',
                  border: 'none',
                  fontSize: '0.82rem',
                  fontWeight: 700,
                  cursor: 'pointer',
                  boxShadow: '0 4px 12px rgba(37, 211, 102, 0.25)',
                }}
              >
                <Share2 size={14} />
                <span>{t.shareWhatsapp}</span>
              </button>
            </div>

            {/* Plain-Language Explanation */}
            <div
              style={{
                background: '#f8fafc',
                borderLeft: `4px solid ${getStatusColor(spray.status).border}`,
                padding: '12px 16px',
                borderRadius: '0 10px 10px 0',
                marginBottom: '16px',
              }}
            >
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.03em' }}>
                {t.whyThisAdvice}
              </div>
              <p style={{ margin: '4px 0 0', color: '#1e293b', fontSize: '0.95rem', fontWeight: 500, lineHeight: 1.5 }}>
                {spray.plain_reason}
              </p>
            </div>

            {/* Best Window Highlight */}
            <div
              style={{
                background: '#f0fdf4',
                border: '1.5px solid #bbf7d0',
                borderRadius: '12px',
                padding: '12px 18px',
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
              }}
            >
              <Clock size={20} color="#16a34a" style={{ flexShrink: 0 }} />
              <div>
                <strong style={{ color: '#166534', fontSize: '0.86rem' }}>{t.bestWindow}:</strong>
                <div style={{ color: '#15803d', fontSize: '0.92rem', fontWeight: 600 }}>
                  {spray.best_window}
                </div>
              </div>
            </div>

            {/* Delta-T Physics Explainer Pill */}
            <div style={{ marginTop: '14px', fontSize: '0.78rem', color: '#64748b', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Info size={14} color="#0284c7" />
              <span>{t.deltaTTooltip}</span>
            </div>
          </div>

          {/* 6. 48-Hour Hourly Spray Suitability Timeline */}
          <div
            className="hourly-timeline-section card"
            style={{
              background: '#ffffff',
              borderRadius: '20px',
              padding: '22px 26px',
              border: '1px solid var(--color-card-border)',
              boxShadow: '0 4px 18px rgba(13, 56, 35, 0.05)',
              marginBottom: '24px',
            }}
          >
            <div style={{ marginBottom: '14px' }}>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                {t.hourlyTimelineTitle}
              </h3>
              <p style={{ color: '#6b7280', fontSize: '0.84rem', margin: '3px 0 0' }}>
                {t.hourlyTimelineSub}
              </p>
            </div>

            {/* Horizontal Scrollable Hourly Strips */}
            <div
              style={{
                display: 'flex',
                gap: '10px',
                overflowX: 'auto',
                paddingBottom: '12px',
                WebkitOverflowScrolling: 'touch',
              }}
            >
              {hourly.slice(0, 36).map((h, idx) => {
                const isSelected = selectedHourIndex === idx;
                const suitColors = getStatusColor(h.spray_suitability);
                const timeStr = h.time ? h.time.split(' ')[1] || h.time : `${idx}:00`;

                return (
                  <div
                    key={h.time || idx}
                    onClick={() => setSelectedHourIndex(idx)}
                    style={{
                      minWidth: '92px',
                      padding: '12px 8px',
                      borderRadius: '14px',
                      background: isSelected ? '#f0fdf4' : '#ffffff',
                      border: isSelected ? '2px solid #16a34a' : '1px solid #e5e7eb',
                      textAlign: 'center',
                      cursor: 'pointer',
                      transition: 'all 0.15s ease',
                      flexShrink: 0,
                    }}
                  >
                    <div style={{ fontSize: '0.76rem', fontWeight: 700, color: '#4b5563', marginBottom: '4px' }}>
                      {timeStr}
                    </div>

                    <div style={{ fontSize: '1.05rem', fontWeight: 900, color: 'var(--color-forest)' }}>
                      {h.temp_c}°C
                    </div>

                    <div style={{ fontSize: '0.72rem', color: '#6b7280', marginTop: '2px' }}>
                      RH {h.humidity_pct}%
                    </div>

                    <div style={{ fontSize: '0.72rem', color: '#6b7280' }}>
                      {h.wind_speed_kmh} km/h
                    </div>

                    {/* Color-coded Suitability Bar */}
                    <div
                      style={{
                        marginTop: '8px',
                        padding: '3px 4px',
                        borderRadius: '6px',
                        background: suitColors.bg,
                        color: suitColors.text,
                        fontSize: '0.68rem',
                        fontWeight: 800,
                        textTransform: 'uppercase',
                        letterSpacing: '0.02em',
                      }}
                    >
                      {h.spray_suitability === 'green' ? 'OK' : h.spray_suitability === 'amber' ? 'CAUTION' : 'UNSAFE'}
                    </div>

                    <div style={{ fontSize: '0.65rem', color: '#9ca3af', marginTop: '3px' }}>
                      ΔT: {h.delta_t_c}°C
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Detail View of Currently Selected Hour */}
            {selectedHour && selectedHour.time && (
              <div
                style={{
                  marginTop: '16px',
                  background: '#f8fafc',
                  border: '1.5px solid #e2e8f0',
                  borderRadius: '12px',
                  padding: '12px 18px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '14px',
                  flexWrap: 'wrap',
                }}
              >
                <div style={{ minWidth: '130px' }}>
                  <div style={{ fontSize: '0.76rem', color: '#64748b', fontWeight: 700 }}>
                    Selected Time:
                  </div>
                  <div style={{ fontSize: '0.98rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {selectedHour.time}
                  </div>
                </div>

                <div style={{ flex: 1, minWidth: '220px' }}>
                  <span
                    style={{
                      background: getStatusColor(selectedHour.spray_suitability).bg,
                      color: getStatusColor(selectedHour.spray_suitability).text,
                      padding: '2px 8px',
                      borderRadius: '6px',
                      fontSize: '0.75rem',
                      fontWeight: 800,
                      marginRight: '8px',
                    }}
                  >
                    {selectedHour.spray_suitability.toUpperCase()}
                  </span>
                  <span style={{ fontSize: '0.88rem', color: '#334155' }}>
                    {selectedHour.spray_reason}
                  </span>
                </div>
              </div>
            )}
          </div>

          {/* 7. 7-Day Agronomic Forecast Strip */}
          <div
            className="seven-day-forecast card"
            style={{
              background: '#ffffff',
              borderRadius: '20px',
              padding: '22px 26px',
              border: '1px solid var(--color-card-border)',
              boxShadow: '0 4px 18px rgba(13, 56, 35, 0.05)',
              marginBottom: '24px',
            }}
          >
            <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', margin: '0 0 16px' }}>
              {t.sevenDayTitle}
            </h3>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))',
                gap: '12px',
              }}
            >
              {daily.map((day) => {
                const dayDate = new Date(day.date);
                const dayName = isNaN(dayDate.getTime())
                  ? day.date
                  : dayDate.toLocaleDateString(language === 'Marathi' ? 'mr-IN' : language === 'Hindi' ? 'hi-IN' : 'en-US', {
                      weekday: 'short',
                      month: 'short',
                      day: 'numeric',
                    });

                return (
                  <div
                    key={day.date}
                    style={{
                      background: '#f9fafb',
                      borderRadius: '14px',
                      padding: '14px 10px',
                      textAlign: 'center',
                      border: '1px solid #f3f4f6',
                    }}
                  >
                    <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#374151', marginBottom: '6px' }}>
                      {dayName}
                    </div>

                    <div style={{ margin: '8px 0' }}>
                      {day.precipitation_mm > 2 ? (
                        <CloudRain size={26} color="#3b82f6" style={{ margin: '0 auto' }} />
                      ) : day.temp_max_c > 32 ? (
                        <Sun size={26} color="#eab308" style={{ margin: '0 auto' }} />
                      ) : (
                        <CloudSun size={26} color="#16a34a" style={{ margin: '0 auto' }} />
                      )}
                    </div>

                    <div style={{ fontSize: '0.98rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                      {day.temp_max_c}° / <span style={{ color: '#6b7280', fontSize: '0.82rem' }}>{day.temp_min_c}°</span>
                    </div>

                    <div style={{ fontSize: '0.74rem', color: '#2563eb', fontWeight: 600, marginTop: '4px' }}>
                      Rain: {day.rain_probability_pct}%
                    </div>

                    {day.precipitation_mm > 0 && (
                      <div style={{ fontSize: '0.7rem', color: '#1d4ed8', fontWeight: 700 }}>
                        {day.precipitation_mm} mm
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* 8. Pathogen Multiplication Risk Gauge */}
          <div
            className="disease-gauge-card card"
            style={{
              background: '#ffffff',
              borderRadius: '20px',
              padding: '24px 28px',
              border: `1.5px solid ${getStatusColor(diseaseRisk.risk_level).border}`,
              boxShadow: '0 8px 24px rgba(13, 56, 35, 0.06)',
              marginBottom: '24px',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '14px' }}>
              <div>
                <span
                  style={{
                    background: getStatusColor(diseaseRisk.risk_level).bg,
                    color: getStatusColor(diseaseRisk.risk_level).text,
                    border: `1.5px solid ${getStatusColor(diseaseRisk.risk_level).border}`,
                    borderRadius: '999px',
                    padding: '3px 12px',
                    fontSize: '0.8rem',
                    fontWeight: 800,
                    textTransform: 'uppercase',
                  }}
                >
                  {diseaseRisk.risk_level} Risk
                </span>
                <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)', margin: '8px 0 4px' }}>
                  {diseaseRisk.title}
                </h3>
                <p style={{ color: '#4b5563', fontSize: '0.92rem', margin: 0 }}>
                  Target Crop: <strong>{selectedCrop}</strong> • Primary Pathogen: <strong>{diseaseRisk.pathogen}</strong>
                </p>
              </div>

              {/* Numerical Risk Score Dial */}
              <div
                style={{
                  minWidth: '100px',
                  textAlign: 'center',
                  background: getStatusColor(diseaseRisk.risk_level).bg,
                  padding: '12px 18px',
                  borderRadius: '16px',
                  border: `2px solid ${getStatusColor(diseaseRisk.risk_level).border}`,
                }}
              >
                <div style={{ fontSize: '1.75rem', fontWeight: 900, color: getStatusColor(diseaseRisk.risk_level).text, lineHeight: 1 }}>
                  {Math.round((diseaseRisk.disease_score || 0.4) * 100)}%
                </div>
                <div style={{ fontSize: '0.72rem', fontWeight: 700, color: getStatusColor(diseaseRisk.risk_level).text, marginTop: '3px' }}>
                  Microclimate Fit
                </div>
              </div>
            </div>

            {/* Scientific Explanation */}
            <div
              style={{
                marginTop: '14px',
                background: '#f8fafc',
                padding: '12px 16px',
                borderRadius: '10px',
                color: '#334155',
                fontSize: '0.92rem',
                lineHeight: 1.5,
              }}
            >
              {diseaseRisk.plain_reason}
            </div>

            {/* Actionable Preventative IPM Steps */}
            {diseaseRisk.action_steps && diseaseRisk.action_steps.length > 0 && (
              <div style={{ marginTop: '16px' }}>
                <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#374151', textTransform: 'uppercase', marginBottom: '8px' }}>
                  {t.actionSteps}
                </div>
                <div style={{ display: 'grid', gap: '8px' }}>
                  {diseaseRisk.action_steps.map((step, idx) => (
                    <div
                      key={idx}
                      style={{
                        display: 'flex',
                        alignItems: 'flex-start',
                        gap: '8px',
                        fontSize: '0.9rem',
                        color: '#1f2937',
                      }}
                    >
                      <ChevronRight size={16} color="var(--color-accent-green)" style={{ flexShrink: 0, marginTop: '2px' }} />
                      <span>{step}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* 9. Agrometeorological Operations Advisory Cards (2x2 Grid) */}
          <div style={{ marginBottom: '24px' }}>
            <h3 style={{ fontSize: '1.3rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '16px' }}>
              {t.adviceCardsTitle}
            </h3>

            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                gap: '16px',
              }}
            >
              {/* Card 1: Irrigation & Water Management */}
              <div
                className="advice-card card"
                style={{
                  background: '#ffffff',
                  borderRadius: '16px',
                  padding: '20px',
                  border: '1px solid var(--color-card-border)',
                  boxShadow: '0 4px 16px rgba(13, 56, 35, 0.05)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#0284c7', marginBottom: '8px' }}>
                  <Droplets size={20} />
                  <h4 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                    {t.irrigationCard}
                  </h4>
                </div>
                <div style={{ fontWeight: 700, fontSize: '0.94rem', color: '#0369a1', marginBottom: '6px' }}>
                  {irrig.title}
                </div>
                <p style={{ margin: 0, fontSize: '0.88rem', color: '#475569', lineHeight: 1.5 }}>
                  {irrig.plain_reason}
                </p>
                <div style={{ marginTop: '12px', fontSize: '0.78rem', color: '#64748b', fontWeight: 600 }}>
                  ET0 Rate: {irrig.et0_mm} mm/day • Rain Next 48h: {irrig.upcoming_rain_mm} mm
                </div>
              </div>

              {/* Card 2: Fieldwork & Soil Trafficability */}
              <div
                className="advice-card card"
                style={{
                  background: '#ffffff',
                  borderRadius: '16px',
                  padding: '20px',
                  border: '1px solid var(--color-card-border)',
                  boxShadow: '0 4px 16px rgba(13, 56, 35, 0.05)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#d97706', marginBottom: '8px' }}>
                  <Activity size={20} />
                  <h4 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                    {t.fieldworkCard}
                  </h4>
                </div>
                <div style={{ fontWeight: 700, fontSize: '0.94rem', color: '#b45309', marginBottom: '6px' }}>
                  {field.title}
                </div>
                <p style={{ margin: 0, fontSize: '0.88rem', color: '#475569', lineHeight: 1.5 }}>
                  {field.plain_reason}
                </p>
                <div style={{ marginTop: '12px', fontSize: '0.78rem', color: '#64748b', fontWeight: 600 }}>
                  Soil Mud: {field.mud_risk} • Worker Heat: {field.heat_risk}
                </div>
              </div>

              {/* Card 3: Foliar Spray Summary */}
              <div
                className="advice-card card"
                style={{
                  background: '#ffffff',
                  borderRadius: '16px',
                  padding: '20px',
                  border: '1px solid var(--color-card-border)',
                  boxShadow: '0 4px 16px rgba(13, 56, 35, 0.05)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#16a34a', marginBottom: '8px' }}>
                  <ShieldCheck size={20} />
                  <h4 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                    {t.sprayCard}
                  </h4>
                </div>
                <div style={{ fontWeight: 700, fontSize: '0.94rem', color: getStatusColor(spray.status).text, marginBottom: '6px' }}>
                  {spray.badge} ({current.delta_t_c}°C Delta-T)
                </div>
                <p style={{ margin: 0, fontSize: '0.88rem', color: '#475569', lineHeight: 1.5 }}>
                  {spray.plain_reason}
                </p>
                <div style={{ marginTop: '12px', fontSize: '0.78rem', color: '#64748b', fontWeight: 600 }}>
                  Safe Wind Limit: 3–15 km/h • Max Rain Cutoff: 40%
                </div>
              </div>

              {/* Card 4: Harvesting & Drying */}
              <div
                className="advice-card card"
                style={{
                  background: '#ffffff',
                  borderRadius: '16px',
                  padding: '20px',
                  border: '1px solid var(--color-card-border)',
                  boxShadow: '0 4px 16px rgba(13, 56, 35, 0.05)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#7c3aed', marginBottom: '8px' }}>
                  <Calendar size={20} />
                  <h4 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                    {t.harvestCard}
                  </h4>
                </div>
                <div style={{ fontWeight: 700, fontSize: '0.94rem', color: '#6d28d9', marginBottom: '6px' }}>
                  Produce Quality & Storage
                </div>
                <p style={{ margin: 0, fontSize: '0.88rem', color: '#475569', lineHeight: 1.5 }}>
                  {selectedStage.includes('Maturity') || selectedStage.includes('Harvest')
                    ? field.plain_reason
                    : `Currently in ${selectedStage} stage. Optimal harvesting conditions require relative humidity < 60% and zero rain for 48h.`}
                </p>
                <div style={{ marginTop: '12px', fontSize: '0.78rem', color: '#64748b', fontWeight: 600 }}>
                  Target Moisture: Dry Grain 10–12% • Pods intact
                </div>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
