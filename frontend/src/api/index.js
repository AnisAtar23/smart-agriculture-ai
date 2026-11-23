import apiClient from './client';

// 1. AI Crop Diagnosis (Legacy Synchronous)
export const diagnoseCropImage = async (imageFile, mockScenario = null, cropName = null) => {
  const formData = new FormData();
  formData.append('file', imageFile);
  if (cropName) {
    formData.append('crop_name', cropName);
  }

  const params = {};
  if (mockScenario) {
    params.mock_scenario = mockScenario;
  }
  if (cropName) {
    params.crop_name = cropName;
  }

  const response = await apiClient.post('/diagnosis', formData, {
    params,
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// 1.1 Asynchronous Background Diagnosis Jobs (Phase 1 Thinking Flow)
export const createDiagnosisJob = async (imageFile, cropName = null, mockScenario = null, signal = null) => {
  const formData = new FormData();
  formData.append('file', imageFile);
  if (cropName) {
    formData.append('crop_name', cropName);
  }

  const params = {};
  if (mockScenario) {
    params.mock_scenario = mockScenario;
  }
  if (cropName) {
    params.crop_name = cropName;
  }

  const response = await apiClient.post('/diagnosis/jobs', formData, {
    params,
    signal,
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const getDiagnosisJob = async (jobId, signal = null) => {
  const response = await apiClient.get(`/diagnosis/jobs/${jobId}`, { signal });
  return response.data;
};

export const cancelDiagnosisJob = async (jobId) => {
  try {
    const response = await apiClient.post(`/diagnosis/jobs/${jobId}/cancel`);
    return response.data;
  } catch (err) {
    console.warn(`Could not cancel diagnosis job ${jobId}:`, err);
    return null;
  }
};

// 2. Environmental Outbreak Risk
export const fetchEnvironmentalRisk = async (latitude, longitude, cropName = 'Tomato') => {
  const response = await apiClient.get('/risk', {
    params: {
      latitude,
      longitude,
      crop_name: cropName,
    },
  });
  return response.data;
};

// 3. Smart Recommendations
export const fetchRecommendations = async (cropName = 'Tomato', diseaseName = 'Early Blight', severityLevel = 'Moderate') => {
  const response = await apiClient.get('/recommendations', {
    params: {
      crop_name: cropName,
      disease_name: diseaseName,
      severity_level: severityLevel,
    },
  });
  return response.data;
};

// 4. Agri Marketplace
export const fetchNearbySellers = async (latitude, longitude, radiusKm = 50.0) => {
  const response = await apiClient.get('/marketplace/sellers', {
    params: {
      latitude,
      longitude,
      radius_km: radiusKm,
    },
  });
  return response.data;
};

export const fetchProducts = async (params = {}) => {
  const response = await apiClient.get('/marketplace/products', { params });
  return response.data;
};

export const fetchProductPriceComparison = async (productId) => {
  const response = await apiClient.get(`/marketplace/products/${productId}/prices`);
  return response.data;
};

export const fetchCart = async () => {
  const response = await apiClient.get('/marketplace/cart');
  return response.data;
};

export const addToCart = async (listingId, quantity = 1) => {
  const response = await apiClient.post('/marketplace/cart/items', {
    listing_id: listingId,
    quantity,
  });
  return response.data;
};

export const removeFromCart = async (listingId) => {
  const response = await apiClient.delete(`/marketplace/cart/items/${listingId}`);
  return response.data;
};

export const clearCart = async () => {
  const response = await apiClient.delete('/marketplace/cart');
  return response.data;
};

export const submitOrder = async (orderData) => {
  const response = await apiClient.post('/marketplace/orders', orderData);
  return response.data;
};

export const fetchOrderByNumber = async (orderNumber) => {
  const response = await apiClient.get(`/marketplace/orders/${orderNumber}`);
  return response.data;
};

// 5. Expert Consultation
export const fetchConsultations = async () => {
  const response = await apiClient.get('/consultations');
  return response.data;
};

export const fetchConsultationById = async (id) => {
  const response = await apiClient.get(`/consultations/${id}`);
  return response.data;
};

export const createConsultationRequest = async (data) => {
  const response = await apiClient.post('/consultations', data);
  return response.data;
};

export const sendConsultationMessage = async (consultationId, message, senderType = 'farmer') => {
  const response = await apiClient.post(`/consultations/${consultationId}/messages`, {
    consultation_id: consultationId,
    sender_type: senderType,
    message,
  });
  return response.data;
};

// 6. User Authentication
export const loginUser = async (email, password) => {
  const response = await apiClient.post('/auth/login', { email, password });
  return response.data;
};

export const registerUser = async (userData) => {
  const response = await apiClient.post('/auth/register', userData);
  return response.data;
};

export const fetchCurrentUser = async () => {
  const response = await apiClient.get('/auth/me');
  return response.data;
};

// 7. AI Agronomist Voice & Chatbot (Kisan AI)
export const sendFarmerChatMessage = async (chatData) => {
  const response = await apiClient.post('/chatbot/chat', chatData);
  return response.data;
};

export const transcribeAudio = async (formData) => {
  const response = await apiClient.post('/voice/transcribe', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const sendVoiceChat = async (formData) => {
  const response = await apiClient.post('/voice/chat', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const sendFieldInterviewTurn = async (interviewData) => {
  const response = await apiClient.post('/voice/interview', interviewData);
  return response.data;
};

export const fetchVoiceCapabilities = async () => {
  const response = await apiClient.get('/voice/capabilities');
  return response.data;
};

export const deleteFarmerInsight = async (insightId) => {
  const response = await apiClient.delete(`/voice/insights/${insightId}`);
  return response.data;
};

// 8. Regional Agronomy & Coverage Dashboard (Phase 5)
export const fetchDistricts = async () => {
  const response = await apiClient.get('/regions/districts');
  return response.data;
};

export const fetchDistrictDetails = async (districtName) => {
  const response = await apiClient.get(`/regions/districts/${encodeURIComponent(districtName)}`);
  return response.data;
};

export const fetchAgroClimaticZones = async () => {
  const response = await apiClient.get('/regions/zones');
  return response.data;
};

export const fetchCropCalendar = async (params = {}) => {
  const response = await apiClient.get('/regions/calendar', { params });
  return response.data;
};

export const fetchRegionalPriors = async (district, month) => {
  const response = await apiClient.get('/regions/priors', { params: { district, month } });
  return response.data;
};

export const fetchCoverageDashboard = async () => {
  const response = await apiClient.get('/coverage');
  return response.data;
};

export const fetchUnsupportedCropGuidance = async (guidanceData) => {
  const response = await apiClient.post('/coverage/unsupported-guidance', guidanceData);
  return response.data;
};

export const submitLabelCorrection = async (correctionData) => {
  const response = await apiClient.post('/feedback/correction', correctionData);
  return response.data;
};

export const fetchReviewQueue = async (params = {}) => {
  const response = await apiClient.get('/feedback/review-queue', { params });
  return response.data;
};

// 9. Mandi & APMC Commodity Prices (data.gov.in / Agmarknet)
export const fetchMandiPrices = async (params = {}) => {
  const response = await apiClient.get('/mandi/prices', { params });
  return response.data;
};

export const fetchMandiFilters = async (params = {}) => {
  const response = await apiClient.get('/mandi/filters', { params });
  return response.data;
};

export const fetchMandiSummary = async () => {
  const response = await apiClient.get('/mandi/summary');
  return response.data;
};

export const fetchMandiTrend = async (params = {}) => {
  const response = await apiClient.get('/mandi/trend', { params });
  return response.data;
};

export const triggerMandiSync = async (params = {}) => {
  const response = await apiClient.post('/mandi/sync', null, { params });
  return response.data;
};

// 10. Agrometeorological Weather & Advisory (Open-Meteo & NASA POWER)
export const fetchWeatherForecast = async (params = {}) => {
  const response = await apiClient.get('/weather/forecast', { params });
  return response.data;
};

export const fetchWeatherDistricts = async () => {
  const response = await apiClient.get('/weather/districts');
  return response.data;
};





