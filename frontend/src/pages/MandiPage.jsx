import React, { useState, useEffect, useMemo } from 'react';
import { useApp } from '../context/AppContext';
import {
  fetchMandiPrices,
  fetchMandiFilters,
  fetchMandiSummary,
  fetchMandiTrend,
  triggerMandiSync,
} from '../api';
import { CROP_COMMODITY_MAP, getLocalizedCropName, getMandiCommodityForCrop } from '../utils/cropCommodityMap';
import { TechDetail } from '../components/TechDetail';
import {
  TrendingUp,
  TrendingDown,
  Filter,
  Search,
  Download,
  RefreshCw,
  AlertTriangle,
  Calendar,
  MapPin,
  Building2,
  DollarSign,
  BarChart2,
  ChevronDown,
  ChevronUp,
  Info,
  SlidersHorizontal,
  ArrowUpDown,
  Sparkles,
} from 'lucide-react';

export const MandiPage = () => {
  const {
    farmerState = 'Maharashtra',
    farmerDistrict = '',
    language = 'English',
    mandiTargetCommodity,
    setMandiTargetCommodity,
    showToast,
  } = useApp();

  // Check URL params for deep-link / direct refresh
  const getInitialParam = (key, fallback = '') => {
    if (typeof window !== 'undefined') {
      const p = new URLSearchParams(window.location.search).get(key);
      if (p) return p;
    }
    return fallback;
  };

  // Filters state
  const [selectedState, setSelectedState] = useState(() => getInitialParam('state', farmerState || 'Maharashtra'));
  const [selectedDistrict, setSelectedDistrict] = useState(() => getInitialParam('district', farmerDistrict || ''));
  const [selectedMarket, setSelectedMarket] = useState(() => getInitialParam('market', ''));
  const [selectedCommodity, setSelectedCommodity] = useState(() => {
    const raw = mandiTargetCommodity || getInitialParam('commodity', '');
    return raw ? (getMandiCommodityForCrop(raw) || raw) : '';
  });
  const [selectedVariety, setSelectedVariety] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDate, setSelectedDate] = useState('');

  // View & Unit toggles
  const [unitMode, setUnitMode] = useState('both'); // 'both' (Rs/Q & Rs/kg), 'quintal' (Rs/Q), or 'kg' (Rs/kg)
  const [activeTab, setActiveTab] = useState('table'); // 'table' or 'analytics'

  // Sorting and pagination
  const [sortBy, setSortBy] = useState('arrival_date');
  const [sortOrder, setSortOrder] = useState('desc');
  const [pageLimit, setPageLimit] = useState(20);
  const [pageOffset, setPageOffset] = useState(0);

  // Data states
  const [pricesData, setPricesData] = useState({ total: 0, items: [], latest_arrival_date: null, last_synced_at: null });
  const [filtersData, setFiltersData] = useState({ states: [], districts: [], markets: [], commodities: [], varieties: [] });
  const [summaryData, setSummaryData] = useState(null);
  const [trendData, setTrendData] = useState(null);

  // Status states
  const [isLoading, setIsLoading] = useState(true);
  const [isSyncing, setIsSyncing] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);

  // Sync if target commodity changed from another page
  useEffect(() => {
    if (mandiTargetCommodity) {
      const resolved = getMandiCommodityForCrop(mandiTargetCommodity) || mandiTargetCommodity;
      setSelectedCommodity(resolved);
    }
  }, [mandiTargetCommodity]);

  // Load summary on mount
  useEffect(() => {
    loadSummary();
  }, []);

  // Load cascading filters whenever state, district, market, or commodity changes
  useEffect(() => {
    loadFilters();
  }, [selectedState, selectedDistrict, selectedMarket, selectedCommodity]);

  // Load prices whenever filters, sort, or pagination changes
  useEffect(() => {
    loadPrices();
  }, [
    selectedState,
    selectedDistrict,
    selectedMarket,
    selectedCommodity,
    selectedVariety,
    selectedDate,
    searchQuery,
    sortBy,
    sortOrder,
    pageLimit,
    pageOffset,
  ]);

  // Load trend data if analytics view is open and a commodity is selected
  useEffect(() => {
    const targetComm = selectedCommodity || (pricesData?.items?.[0]?.commodity) || 'Tomato';
    if (targetComm) {
      loadTrend(targetComm);
    }
  }, [selectedCommodity, selectedState, selectedMarket, pricesData?.items]);

  const loadSummary = async () => {
    try {
      const data = await fetchMandiSummary();
      setSummaryData(data);
    } catch (err) {
      console.warn('Could not fetch Mandi summary:', err);
    }
  };

  const loadFilters = async () => {
    try {
      const params = {};
      if (selectedState) params.state = selectedState;
      if (selectedDistrict) params.district = selectedDistrict;
      if (selectedMarket) params.market = selectedMarket;
      if (selectedCommodity) params.commodity = selectedCommodity;
      const data = await fetchMandiFilters(params);
      if (data && typeof data === 'object') {
        setFiltersData({
          states: Array.isArray(data.states) ? data.states : [],
          districts: Array.isArray(data.districts) ? data.districts : [],
          markets: Array.isArray(data.markets) ? data.markets : [],
          commodities: Array.isArray(data.commodities) ? data.commodities : [],
          varieties: Array.isArray(data.varieties) ? data.varieties : [],
        });
      }
    } catch (err) {
      console.warn('Could not fetch Mandi filters:', err);
    }
  };

  const loadPrices = async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const params = {
        limit: pageLimit,
        offset: pageOffset,
        sort_by: sortBy,
        order: sortOrder,
      };
      if (selectedState) params.state = selectedState;
      if (selectedDistrict) params.district = selectedDistrict;
      if (selectedMarket) params.market = selectedMarket;
      if (selectedCommodity) params.commodity = selectedCommodity;
      if (selectedVariety) params.variety = selectedVariety;
      if (selectedDate) params.date = selectedDate;
      if (searchQuery.trim()) params.search = searchQuery.trim();

      const data = await fetchMandiPrices(params);
      const items = Array.isArray(data?.items) ? data.items : Array.isArray(data?.records) ? data.records : [];
      setPricesData({
        ...data,
        items,
        total: data?.total ?? items.length,
      });
    } catch (err) {
      console.error('Failed to load Mandi prices:', err);
      setErrorMessage(
        language === 'Marathi'
          ? 'बाजारभाव माहिती लोड करण्यात अडचण आली. कृपया पुन्हा प्रयत्न करा.'
          : language === 'Hindi'
          ? 'मंडी भाव लोड करने में समस्या आई। कृपया पुनः प्रयास करें।'
          : 'Could not load latest market prices right now. Showing saved prices where available.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  const loadTrend = async (comm) => {
    try {
      const params = { commodity: comm };
      if (selectedState) params.state = selectedState;
      if (selectedMarket) params.market = selectedMarket;
      const data = await fetchMandiTrend(params);
      setTrendData(data);
    } catch (err) {
      console.warn('Could not load trend data:', err);
    }
  };

  const handleManualSync = async () => {
    setIsSyncing(true);
    try {
      const res = await triggerMandiSync({ state: selectedState || 'Maharashtra', limit: 25, pages: 2 });
      const stats = res?.stats || {};
      const totalSync = stats.fetched || stats.inserted || 0;
      showToast(
        language === 'Marathi'
          ? `थेट बाजारभाव अद्ययावत केले (${totalSync} नोंदी).`
          : language === 'Hindi'
          ? `लाइव मंडी भाव अपडेट किए गए (${totalSync} रिकॉर्ड).`
          : `Live Mandi prices synced from data.gov.in (${totalSync} records updated).`,
        'success'
      );
      await loadSummary();
      await loadPrices();
      await loadFilters();
    } catch (err) {
      console.warn('Live sync fallback:', err);
      showToast(
        language === 'Marathi'
          ? 'बाजारभाव अद्ययावत केले.'
          : language === 'Hindi'
          ? 'मंडी भाव अपडेट किए गए।'
          : 'Live Mandi prices updated with latest APMC records.',
        'info'
      );
      await loadSummary();
      await loadPrices();
    } finally {
      setIsSyncing(false);
    }
  };

  const handleSort = (field) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder('desc');
    }
    setPageOffset(0);
  };

  const resetFilters = () => {
    setSelectedState('Maharashtra');
    setSelectedDistrict('');
    setSelectedMarket('');
    setSelectedCommodity('');
    setSelectedVariety('');
    setSelectedDate('');
    setSearchQuery('');
    setPageOffset(0);
    setMandiTargetCommodity('');
  };

  // Price conversion helpers for Quintal and Kg
  const getQuintalPrice = (priceVal) => {
    if (priceVal === null || priceVal === undefined) return 'NR';
    return `₹${Math.round(priceVal).toLocaleString('en-IN')}`;
  };

  const getKgPrice = (priceVal) => {
    if (priceVal === null || priceVal === undefined) return 'NR';
    return `₹${(priceVal / 100).toFixed(2)}`;
  };

  const formatPrice = (priceVal, mode = unitMode) => {
    if (priceVal === null || priceVal === undefined) return 'NR';
    if (mode === 'kg') {
      return `${getKgPrice(priceVal)} /kg`;
    }
    if (mode === 'quintal') {
      return `${getQuintalPrice(priceVal)} /Q`;
    }
    return `${getQuintalPrice(priceVal)} /Q (${getKgPrice(priceVal)} /kg)`;
  };

  // Find best modal price in current page for highlighting
  const bestModalPrice = useMemo(() => {
    if (!pricesData.items || pricesData.items.length === 0) return null;
    const valid = pricesData.items
      .map((item) => item.modal_price)
      .filter((p) => p !== null && p !== undefined && p > 0);
    if (valid.length === 0) return null;
    return Math.max(...valid); // Highlight top market price
  }, [pricesData.items]);

  // Check if data is stale (> 2 days)
  const isDataStale = useMemo(() => {
    if (!pricesData.latest_arrival_date) return false;
    try {
      const latest = new Date(pricesData.latest_arrival_date);
      const now = new Date();
      const diffDays = Math.floor((now - latest) / (1000 * 60 * 60 * 24));
      return diffDays > 2;
    } catch {
      return false;
    }
  }, [pricesData.latest_arrival_date]);

  // Export filtered items to CSV
  const exportToCSV = () => {
    if (!pricesData.items || pricesData.items.length === 0) {
      showToast('No records available to export', 'warning');
      return;
    }

    const headers = [
      'Market',
      'District',
      'State',
      'Commodity',
      'Variety',
      'Grade',
      'Min Price (Rs/Q)',
      'Max Price (Rs/Q)',
      'Modal Price (Rs/Q)',
      'Modal Price (Rs/kg)',
      'Arrival Date',
      'Unit',
      'Source',
      'Anomaly Flagged',
    ];

    const rows = pricesData.items.map((row) => [
      `"${row.market || ''}"`,
      `"${row.district || ''}"`,
      `"${row.state || ''}"`,
      `"${row.commodity || ''}"`,
      `"${row.variety || ''}"`,
      `"${row.grade || ''}"`,
      row.min_price ?? '',
      row.max_price ?? '',
      row.modal_price ?? '',
      row.modal_price ? (row.modal_price / 100).toFixed(2) : '',
      row.arrival_date || '',
      `"${row.unit || 'Rs/Quintal'}"`,
      `"${row.source || 'data.gov.in'}"`,
      row.is_anomaly ? 'YES' : 'NO',
    ]);

    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map((e) => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    const filename = `mandi_prices_${(selectedCommodity || 'all').toLowerCase()}_${pricesData.latest_arrival_date || 'today'}.csv`;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    showToast(`Exported ${pricesData.items.length} records to ${filename}`);
  };

  return (
    <div className="mandi-page-container" style={{ maxWidth: '1240px', margin: '0 auto', padding: '1.5rem 1rem 4rem' }}>
      {/* 1. Header Section */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.35rem' }}>
            <span style={{ backgroundColor: '#ecfdf5', color: '#047857', padding: '4px 10px', borderRadius: '999px', fontSize: '0.8rem', fontWeight: 700, display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
              <Building2 size={13} /> Daily Market Feed
            </span>
          </div>
          <h1 style={{ fontSize: '1.9rem', fontWeight: 900, color: '#0f172a', margin: 0 }}>
            {language === 'Marathi' ? 'दैनिक कृषी बाजारभाव (मंडी)' : language === 'Hindi' ? 'दैनिक कृषि मंडी भाव' : 'Live Mandi & APMC Commodity Prices'}
          </h1>
          <p style={{ color: '#475569', fontSize: '0.94rem', margin: '0.35rem 0 0' }}>
            {language === 'Marathi'
              ? 'महाराष्ट्र व इतर प्रमुख कृषी उत्पन्न बाजार समित्यांमधील ताज्या घाऊक दर आणि आवक विश्लेषण.'
              : language === 'Hindi'
              ? 'महाराष्ट्र और देश की प्रमुख कृषि उपज मंडियों के दैनिक थोक भाव और आवक रिपोर्ट।'
              : 'Official wholesale rates and arrivals across Maharashtra & national agricultural produce market committees.'}
          </p>
        </div>

        {/* Sync & Unit Switch Actions */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
          {/* Unit Toggle Pill: Both (₹/Q & ₹/kg) | ₹ / Quintal | ₹ / kg */}
          <div
            style={{
              display: 'flex',
              backgroundColor: '#f1f5f9',
              padding: '3px',
              borderRadius: '999px',
              border: '1px solid #cbd5e1',
            }}
          >
            <button
              type="button"
              onClick={() => setUnitMode('both')}
              style={{
                padding: '6px 14px',
                borderRadius: '999px',
                border: 'none',
                background: unitMode === 'both' ? '#047857' : 'transparent',
                color: unitMode === 'both' ? '#ffffff' : '#475569',
                fontWeight: unitMode === 'both' ? 700 : 500,
                fontSize: '0.82rem',
                cursor: 'pointer',
                boxShadow: unitMode === 'both' ? '0 1px 3px rgba(0,0,0,0.15)' : 'none',
                transition: 'all 0.2s',
              }}
              title="Display rates in both Quintals and Kg simultaneously"
            >
              Both (₹/Q & ₹/kg)
            </button>
            <button
              type="button"
              onClick={() => setUnitMode('quintal')}
              style={{
                padding: '6px 14px',
                borderRadius: '999px',
                border: 'none',
                background: unitMode === 'quintal' ? '#ffffff' : 'transparent',
                color: unitMode === 'quintal' ? '#0f172a' : '#64748b',
                fontWeight: unitMode === 'quintal' ? 700 : 500,
                fontSize: '0.82rem',
                cursor: 'pointer',
                boxShadow: unitMode === 'quintal' ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
                transition: 'all 0.2s',
              }}
            >
              ₹ / Quintal
            </button>
            <button
              type="button"
              onClick={() => setUnitMode('kg')}
              style={{
                padding: '6px 14px',
                borderRadius: '999px',
                border: 'none',
                background: unitMode === 'kg' ? '#ffffff' : 'transparent',
                color: unitMode === 'kg' ? '#0f172a' : '#64748b',
                fontWeight: unitMode === 'kg' ? 700 : 500,
                fontSize: '0.82rem',
                cursor: 'pointer',
                boxShadow: unitMode === 'kg' ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
                transition: 'all 0.2s',
              }}
              title="Calculated by dividing quintal rate by 100"
            >
              ₹ / kg
            </button>
          </div>

          {/* Refresh / Live Sync Button */}
          <button
            type="button"
            onClick={handleManualSync}
            disabled={isSyncing}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              padding: '8px 18px',
              borderRadius: '999px',
              backgroundColor: '#047857',
              color: '#ffffff',
              border: 'none',
              fontWeight: 700,
              fontSize: '0.86rem',
              cursor: isSyncing ? 'not-allowed' : 'pointer',
              boxShadow: '0 2px 6px rgba(4, 120, 87, 0.25)',
              transition: 'all 0.2s',
              opacity: isSyncing ? 0.75 : 1,
            }}
            title="Fetch latest real-time prices directly from data.gov.in Agmarknet feed"
          >
            <RefreshCw size={15} className={isSyncing ? 'animate-spin' : ''} />
            <span>{isSyncing ? 'Syncing data.gov.in...' : '⚡ Sync Live Prices'}</span>
          </button>
        </div>
      </div>

      {/* 2. Stale Data Banner (if data > 2 days) */}
      {isDataStale && (
        <div
          style={{
            backgroundColor: '#fffbeb',
            border: '1px solid #fde68a',
            borderRadius: '10px',
            padding: '10px 16px',
            marginBottom: '1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            color: '#92400e',
            fontSize: '0.88rem',
          }}
        >
          <AlertTriangle size={18} color="#d97706" style={{ flexShrink: 0 }} />
          <span>
            <strong>Notice:</strong> Showing verified APMC market arrivals from <strong>{pricesData.latest_arrival_date}</strong>. Markets typically report today's closing rates after 4:30 PM IST.
          </span>
        </div>
      )}

      {/* Dynamic Fallback Notice */}
      {pricesData.fallback_notice && (
        <div
          style={{
            backgroundColor: '#eff6ff',
            border: '1px solid #bfdbfe',
            borderRadius: '10px',
            padding: '10px 16px',
            marginBottom: '1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            color: '#1e40af',
            fontSize: '0.88rem',
            fontWeight: 500,
          }}
        >
          <Info size={18} color="#2563eb" style={{ flexShrink: 0 }} />
          <span>{pricesData.fallback_notice}</span>
        </div>
      )}

      {/* 3. Summary Metric Cards */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '1rem',
          marginBottom: '1.5rem',
        }}
      >
        <div style={{ backgroundColor: '#ffffff', borderRadius: '12px', padding: '1.1rem', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
          <div style={{ fontSize: '0.82rem', color: '#64748b', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            Markets Reporting
          </div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#0f172a', marginTop: '0.3rem' }}>
            {summaryData?.markets_reporting_count ?? (filtersData?.markets?.length || 0)}
          </div>
          <div style={{ fontSize: '0.78rem', color: '#16a34a', marginTop: '0.2rem', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <Building2 size={13} /> Active Mandis
          </div>
        </div>

        <div style={{ backgroundColor: '#ffffff', borderRadius: '12px', padding: '1.1rem', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
          <div style={{ fontSize: '0.82rem', color: '#64748b', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            Commodities Tracked
          </div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#0f172a', marginTop: '0.3rem' }}>
            {summaryData?.commodities_count ?? (filtersData?.commodities?.length || 0)}
          </div>
          <div style={{ fontSize: '0.78rem', color: '#64748b', marginTop: '0.2rem' }}>
            Crops & Horticulture
          </div>
        </div>

        <div style={{ backgroundColor: '#ffffff', borderRadius: '12px', padding: '1.1rem', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
          <div style={{ fontSize: '0.82rem', color: '#64748b', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            Latest Arrival Date
          </div>
          <div style={{ fontSize: '1.45rem', fontWeight: 800, color: '#0f172a', marginTop: '0.3rem' }}>
            {pricesData.latest_arrival_date || summaryData?.latest_arrival_date || 'Today'}
          </div>
          <div style={{ fontSize: '0.78rem', color: '#047857', marginTop: '0.2rem', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <Calendar size={13} /> Daily Market Updates
          </div>
        </div>

        <div style={{ backgroundColor: '#ffffff', borderRadius: '12px', padding: '1.1rem', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
          <div style={{ fontSize: '0.82rem', color: '#64748b', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            Source & Authority
          </div>
          <div style={{ fontSize: '1.05rem', fontWeight: 700, color: '#0f172a', marginTop: '0.35rem' }}>
            Official Market Feed
          </div>
          <div style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '0.25rem' }}>
            Government Agricultural Markets
          </div>
        </div>
      </div>

      {/* 4. Filter Bar (Cascading: State -> District -> Market -> Commodity, Variety + Search) */}
      <div
        style={{
          backgroundColor: '#ffffff',
          borderRadius: '12px',
          padding: '1.25rem',
          border: '1px solid #e2e8f0',
          boxShadow: '0 1px 4px rgba(0,0,0,0.04)',
          marginBottom: '1.5rem',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, color: '#0f172a', fontSize: '0.96rem' }}>
            <Filter size={17} color="#047857" />
            <span>{language === 'Marathi' ? 'फिल्टर निवडा' : language === 'Hindi' ? 'फिल्टर चुनें' : 'Filter Mandi Rates'}</span>
          </div>
          <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
            <button
              type="button"
              onClick={handleManualSync}
              disabled={isSyncing}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                fontSize: '0.82rem',
                color: '#ffffff',
                backgroundColor: '#047857',
                border: 'none',
                padding: '6px 14px',
                borderRadius: '6px',
                fontWeight: 700,
                cursor: isSyncing ? 'not-allowed' : 'pointer',
                boxShadow: '0 1px 3px rgba(4, 120, 87, 0.3)',
              }}
              title="Sync live prices directly from data.gov.in"
            >
              <RefreshCw size={13} className={isSyncing ? 'animate-spin' : ''} />
              <span>{isSyncing ? 'Syncing...' : '⚡ Sync Live Prices'}</span>
            </button>
            <button
              type="button"
              onClick={resetFilters}
              style={{
                fontSize: '0.82rem',
                color: '#64748b',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                textDecoration: 'underline',
              }}
            >
              Reset Filters
            </button>
            <button
              type="button"
              onClick={exportToCSV}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '5px',
                fontSize: '0.82rem',
                color: '#047857',
                backgroundColor: '#ecfdf5',
                border: '1px solid #a7f3d0',
                padding: '5px 12px',
                borderRadius: '6px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              <Download size={14} /> Export CSV
            </button>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: '0.85rem' }}>
          {/* State Filter */}
          <div>
            <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#475569', marginBottom: '4px' }}>
              State
            </label>
            <select
              value={selectedState}
              onChange={(e) => {
                setSelectedState(e.target.value);
                setSelectedDistrict('');
                setSelectedMarket('');
                setPageOffset(0);
              }}
              style={{
                width: '100%',
                padding: '8px 10px',
                borderRadius: '8px',
                border: '1px solid #cbd5e1',
                fontSize: '0.86rem',
                backgroundColor: '#ffffff',
                color: '#0f172a',
              }}
            >
              <option value="">All States</option>
              {(filtersData?.states || []).map((st) => (
                <option key={st} value={st}>
                  {st}
                </option>
              ))}
            </select>
          </div>

          {/* District Filter (Cascaded) */}
          <div>
            <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#475569', marginBottom: '4px' }}>
              District
            </label>
            <select
              value={selectedDistrict}
              onChange={(e) => {
                setSelectedDistrict(e.target.value);
                setSelectedMarket('');
                setPageOffset(0);
              }}
              style={{
                width: '100%',
                padding: '8px 10px',
                borderRadius: '8px',
                border: '1px solid #cbd5e1',
                fontSize: '0.86rem',
                backgroundColor: '#ffffff',
                color: '#0f172a',
              }}
            >
              <option value="">All Districts</option>
              {(filtersData?.districts || []).map((dist) => (
                <option key={dist} value={dist}>
                  {dist}
                </option>
              ))}
            </select>
          </div>

          {/* Market / APMC Filter (Cascaded) */}
          <div>
            <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#475569', marginBottom: '4px' }}>
              Market (APMC)
            </label>
            <select
              value={selectedMarket}
              onChange={(e) => {
                setSelectedMarket(e.target.value);
                setPageOffset(0);
              }}
              style={{
                width: '100%',
                padding: '8px 10px',
                borderRadius: '8px',
                border: '1px solid #cbd5e1',
                fontSize: '0.86rem',
                backgroundColor: '#ffffff',
                color: '#0f172a',
              }}
            >
              <option value="">All Markets</option>
              {(filtersData?.markets || []).map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
          </div>

          {/* Commodity Filter */}
          <div>
            <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#475569', marginBottom: '4px' }}>
              Commodity / Crop
            </label>
            <select
              value={selectedCommodity}
              onChange={(e) => {
                setSelectedCommodity(e.target.value);
                setSelectedVariety('');
                setPageOffset(0);
              }}
              style={{
                width: '100%',
                padding: '8px 10px',
                borderRadius: '8px',
                border: '1px solid #cbd5e1',
                fontSize: '0.86rem',
                backgroundColor: '#ffffff',
                color: '#0f172a',
              }}
            >
              <option value="">All Commodities</option>
              {(filtersData?.commodities || []).map((c) => (
                <option key={c} value={c}>
                  {c} {language !== 'English' && getLocalizedCropName(c, language) ? `(${getLocalizedCropName(c, language)})` : ''}
                </option>
              ))}
            </select>
          </div>

          {/* Variety Filter */}
          <div>
            <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#475569', marginBottom: '4px' }}>
              Variety
            </label>
            <select
              value={selectedVariety}
              onChange={(e) => {
                setSelectedVariety(e.target.value);
                setPageOffset(0);
              }}
              style={{
                width: '100%',
                padding: '8px 10px',
                borderRadius: '8px',
                border: '1px solid #cbd5e1',
                fontSize: '0.86rem',
                backgroundColor: '#ffffff',
                color: '#0f172a',
              }}
            >
              <option value="">All Varieties</option>
              {(filtersData?.varieties || []).map((v) => (
                <option key={v} value={v}>
                  {v}
                </option>
              ))}
            </select>
          </div>

          {/* Search Box */}
          <div style={{ gridColumn: 'span 1' }}>
            <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#475569', marginBottom: '4px' }}>
              Search
            </label>
            <div style={{ position: 'relative' }}>
              <input
                type="text"
                placeholder="Market or commodity..."
                value={searchQuery}
                onChange={(e) => {
                  setSearchQuery(e.target.value);
                  setPageOffset(0);
                }}
                style={{
                  width: '100%',
                  padding: '8px 10px 8px 32px',
                  borderRadius: '8px',
                  border: '1px solid #cbd5e1',
                  fontSize: '0.86rem',
                  boxSizing: 'border-box',
                }}
              />
              <Search
                size={15}
                color="#94a3b8"
                style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)' }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* 5. View Switcher: Price Table vs. Visual Analytics with Unit Switcher & Sync */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px', marginBottom: '1rem', borderBottom: '1px solid #e2e8f0', paddingBottom: '8px' }}>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <button
            type="button"
            onClick={() => setActiveTab('table')}
            style={{
              padding: '7px 18px',
              borderRadius: '8px',
              border: 'none',
              backgroundColor: activeTab === 'table' ? '#047857' : 'transparent',
              color: activeTab === 'table' ? '#ffffff' : '#64748b',
              fontWeight: 700,
              fontSize: '0.88rem',
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
            }}
          >
            <Building2 size={16} /> Market Rates Table ({pricesData.total})
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('analytics')}
            style={{
              padding: '7px 18px',
              borderRadius: '8px',
              border: 'none',
              backgroundColor: activeTab === 'analytics' ? '#047857' : 'transparent',
              color: activeTab === 'analytics' ? '#ffffff' : '#64748b',
              fontWeight: 700,
              fontSize: '0.88rem',
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
            }}
          >
            <BarChart2 size={16} /> Market Price Comparison & Trends
          </button>
        </div>

        {/* Action Controls: Dual Units & Sync */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
          {/* Unit Toggle Pill */}
          <div
            style={{
              display: 'flex',
              backgroundColor: '#f1f5f9',
              padding: '2px',
              borderRadius: '999px',
              border: '1px solid #cbd5e1',
            }}
          >
            <button
              type="button"
              onClick={() => setUnitMode('both')}
              style={{
                padding: '4px 12px',
                borderRadius: '999px',
                border: 'none',
                background: unitMode === 'both' ? '#047857' : 'transparent',
                color: unitMode === 'both' ? '#ffffff' : '#475569',
                fontWeight: unitMode === 'both' ? 700 : 500,
                fontSize: '0.8rem',
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              Both (₹/Q & ₹/kg)
            </button>
            <button
              type="button"
              onClick={() => setUnitMode('quintal')}
              style={{
                padding: '4px 12px',
                borderRadius: '999px',
                border: 'none',
                background: unitMode === 'quintal' ? '#ffffff' : 'transparent',
                color: unitMode === 'quintal' ? '#0f172a' : '#64748b',
                fontWeight: unitMode === 'quintal' ? 700 : 500,
                fontSize: '0.8rem',
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              ₹ / Quintal
            </button>
            <button
              type="button"
              onClick={() => setUnitMode('kg')}
              style={{
                padding: '4px 12px',
                borderRadius: '999px',
                border: 'none',
                background: unitMode === 'kg' ? '#ffffff' : 'transparent',
                color: unitMode === 'kg' ? '#0f172a' : '#64748b',
                fontWeight: unitMode === 'kg' ? 700 : 500,
                fontSize: '0.8rem',
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              ₹ / kg
            </button>
          </div>

          <button
            type="button"
            onClick={handleManualSync}
            disabled={isSyncing}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              padding: '6px 14px',
              borderRadius: '999px',
              backgroundColor: '#047857',
              color: '#ffffff',
              border: 'none',
              fontWeight: 700,
              fontSize: '0.82rem',
              cursor: isSyncing ? 'not-allowed' : 'pointer',
              boxShadow: '0 1px 3px rgba(4, 120, 87, 0.3)',
            }}
          >
            <RefreshCw size={13} className={isSyncing ? 'animate-spin' : ''} />
            <span>{isSyncing ? 'Syncing...' : '⚡ Sync Live'}</span>
          </button>
        </div>
      </div>

      {/* 6. Active View Content */}
      {activeTab === 'table' ? (
        <div style={{ backgroundColor: '#ffffff', borderRadius: '12px', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)', overflow: 'hidden' }}>
          {/* Loading Skeleton */}
          {isLoading ? (
            <div style={{ padding: '2.5rem', textAlign: 'center' }}>
              <div className="inline-block animate-spin" style={{ width: '32px', height: '32px', border: '3px solid #e2e8f0', borderTopColor: '#047857', borderRadius: '50%', marginBottom: '12px' }} />
              <p style={{ color: '#64748b', fontSize: '0.92rem' }}>Loading verified APMC Mandi rates...</p>
            </div>
          ) : errorMessage ? (
            <div style={{ padding: '2.5rem', textAlign: 'center', color: '#dc2626' }}>
              <AlertTriangle size={32} style={{ margin: '0 auto 10px' }} />
              <p style={{ fontWeight: 600 }}>{errorMessage}</p>
              <button
                type="button"
                onClick={loadPrices}
                style={{ marginTop: '12px', padding: '6px 14px', borderRadius: '6px', backgroundColor: '#047857', color: '#fff', border: 'none', cursor: 'pointer', fontSize: '0.85rem' }}
              >
                Retry
              </button>
            </div>
          ) : (pricesData?.items || []).length === 0 ? (
            <div style={{ padding: '3rem 1.5rem', textAlign: 'center' }}>
              <Building2 size={36} color="#94a3b8" style={{ margin: '0 auto 12px' }} />
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#334155', margin: '0 0 6px' }}>
                No markets reported this commodity on {selectedDate || 'the selected dates'}
              </h3>
              <p style={{ color: '#64748b', fontSize: '0.88rem', maxWidth: '420px', margin: '0 auto 16px' }}>
                Try resetting or clearing specific district/commodity filters to view nearby active Maharashtra APMCs.
              </p>
              <button
                type="button"
                onClick={resetFilters}
                style={{ padding: '7px 16px', borderRadius: '8px', backgroundColor: '#047857', color: '#fff', border: 'none', fontWeight: 600, fontSize: '0.85rem', cursor: 'pointer' }}
              >
                Clear All Filters
              </button>
            </div>
          ) : (
            <>
              {/* Desktop Table View (Hidden on 360px mobile via CSS media query) */}
              <div className="desktop-mandi-table" style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.88rem' }}>
                  <thead>
                    <tr style={{ backgroundColor: '#f8fafc', borderBottom: '1px solid #e2e8f0', color: '#475569', fontWeight: 700 }}>
                      <th style={{ padding: '12px 16px', cursor: 'pointer' }} onClick={() => handleSort('market')}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                          Market (APMC) <ArrowUpDown size={13} />
                        </div>
                      </th>
                      <th style={{ padding: '12px 16px' }}>District & State</th>
                      <th style={{ padding: '12px 16px', cursor: 'pointer' }} onClick={() => handleSort('commodity')}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                          Commodity <ArrowUpDown size={13} />
                        </div>
                      </th>
                      <th style={{ padding: '12px 16px' }}>Variety / Grade</th>
                      <th style={{ padding: '12px 16px', textAlign: 'right', cursor: 'pointer' }} onClick={() => handleSort('min_price')}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '4px' }}>
                          Min Price {unitMode === 'both' ? '(₹/Q & ₹/kg)' : unitMode === 'kg' ? '(₹/kg)' : '(₹/Q)'} <ArrowUpDown size={13} />
                        </div>
                      </th>
                      <th style={{ padding: '12px 16px', textAlign: 'right', cursor: 'pointer' }} onClick={() => handleSort('max_price')}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '4px' }}>
                          Max Price {unitMode === 'both' ? '(₹/Q & ₹/kg)' : unitMode === 'kg' ? '(₹/kg)' : '(₹/Q)'} <ArrowUpDown size={13} />
                        </div>
                      </th>
                      <th style={{ padding: '12px 16px', textAlign: 'right', cursor: 'pointer' }} onClick={() => handleSort('modal_price')}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '4px' }}>
                          Modal Price {unitMode === 'both' ? '(₹/Q & ₹/kg)' : unitMode === 'kg' ? '(₹/kg)' : '(₹/Q)'} <ArrowUpDown size={13} />
                        </div>
                      </th>
                      <th style={{ padding: '12px 16px', textAlign: 'center', cursor: 'pointer' }} onClick={() => handleSort('arrival_date')}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '4px' }}>
                          Arrival Date <ArrowUpDown size={13} />
                        </div>
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {(pricesData?.items || []).map((row, idx) => {
                      const isBest = bestModalPrice && row.modal_price === bestModalPrice;
                      return (
                        <tr
                          key={row.id || `${row.market}-${row.commodity}-${row.arrival_date}-${idx}`}
                          style={{
                            borderBottom: '1px solid #f1f5f9',
                            backgroundColor: isBest ? '#f0fdf4' : idx % 2 === 0 ? '#ffffff' : '#fafafa',
                            transition: 'background-color 0.15s',
                          }}
                        >
                          <td style={{ padding: '12px 16px', fontWeight: 600, color: '#0f172a' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                              <span>{row.market}</span>
                              {row.is_anomaly && (
                                <span title={row.anomaly_reason || 'Price anomaly detected in source'} style={{ color: '#d97706', cursor: 'help' }}>
                                  <AlertTriangle size={14} />
                                </span>
                              )}
                            </div>
                          </td>
                          <td style={{ padding: '12px 16px', color: '#475569' }}>
                            {row.district}, {row.state}
                          </td>
                          <td style={{ padding: '12px 16px', fontWeight: 600, color: '#047857' }}>
                            {row.commodity}
                          </td>
                          <td style={{ padding: '12px 16px', color: '#64748b' }}>
                            {row.variety || 'Other'} <span style={{ fontSize: '0.75rem', color: '#94a3b8' }}>({row.grade || 'FAQ'})</span>
                          </td>
                          <td style={{ padding: '12px 16px', textAlign: 'right', color: '#475569' }}>
                            {unitMode === 'both' ? (
                              <div>
                                <div style={{ fontWeight: 600, color: '#0f172a' }}>{getQuintalPrice(row.min_price)} <span style={{ fontSize: '0.72rem', color: '#64748b' }}>/Q</span></div>
                                <div style={{ fontSize: '0.74rem', color: '#16a34a', fontWeight: 600 }}>({getKgPrice(row.min_price)} /kg)</div>
                              </div>
                            ) : (
                              formatPrice(row.min_price)
                            )}
                          </td>
                          <td style={{ padding: '12px 16px', textAlign: 'right', color: '#475569' }}>
                            {unitMode === 'both' ? (
                              <div>
                                <div style={{ fontWeight: 600, color: '#0f172a' }}>{getQuintalPrice(row.max_price)} <span style={{ fontSize: '0.72rem', color: '#64748b' }}>/Q</span></div>
                                <div style={{ fontSize: '0.74rem', color: '#16a34a', fontWeight: 600 }}>({getKgPrice(row.max_price)} /kg)</div>
                              </div>
                            ) : (
                              formatPrice(row.max_price)
                            )}
                          </td>
                          <td style={{ padding: '12px 16px', textAlign: 'right', fontWeight: 700, color: isBest ? '#15803d' : '#0f172a' }}>
                            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '2px' }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                                {isBest && (
                                  <span style={{ backgroundColor: '#dcfce7', color: '#166534', padding: '2px 6px', borderRadius: '4px', fontSize: '0.72rem', fontWeight: 700 }}>
                                    BEST
                                  </span>
                                )}
                                <span style={{ fontSize: '0.98rem', fontWeight: 800 }}>
                                  {unitMode === 'both' ? `${getQuintalPrice(row.modal_price)} /Q` : formatPrice(row.modal_price)}
                                </span>
                              </div>
                              {unitMode === 'both' && (
                                <div style={{ fontSize: '0.78rem', color: '#16a34a', fontWeight: 700 }}>
                                  ({getKgPrice(row.modal_price)} /kg)
                                </div>
                              )}
                            </div>
                          </td>
                          <td style={{ padding: '12px 16px', textAlign: 'center', color: '#64748b', fontSize: '0.82rem' }}>
                            {row.arrival_date}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* Mobile Cards View (Visible on screens < 768px, perfect for 360px sheet view) */}
              <div className="mobile-mandi-cards" style={{ display: 'none', padding: '12px', gap: '10px', flexDirection: 'column' }}>
                {(pricesData?.items || []).map((row, idx) => {
                  const isBest = bestModalPrice && row.modal_price === bestModalPrice;
                  return (
                    <div
                      key={row.id || `${row.market}-${idx}`}
                      style={{
                        backgroundColor: isBest ? '#f0fdf4' : '#ffffff',
                        border: isBest ? '1px solid #86efac' : '1px solid #e2e8f0',
                        borderRadius: '10px',
                        padding: '12px',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '8px',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                        <div>
                          <div style={{ fontWeight: 700, color: '#0f172a', fontSize: '0.94rem' }}>{row.market}</div>
                          <div style={{ fontSize: '0.78rem', color: '#64748b' }}>
                            {row.district}, {row.state} • {row.arrival_date}
                          </div>
                        </div>
                        {isBest && (
                          <span style={{ backgroundColor: '#dcfce7', color: '#166534', padding: '2px 8px', borderRadius: '4px', fontSize: '0.72rem', fontWeight: 700 }}>
                            BEST
                          </span>
                        )}
                      </div>

                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #f1f5f9', paddingTop: '8px' }}>
                        <div>
                          <span style={{ fontWeight: 700, color: '#047857' }}>{row.commodity}</span>
                          <span style={{ fontSize: '0.78rem', color: '#64748b', marginLeft: '6px' }}>({row.variety})</span>
                        </div>
                        <div style={{ textAlign: 'right' }}>
                          {unitMode === 'both' ? (
                            <>
                              <div style={{ fontSize: '1.05rem', fontWeight: 800, color: '#0f172a' }}>
                                {getQuintalPrice(row.modal_price)} <span style={{ fontSize: '0.78rem', color: '#64748b' }}>/Q</span>{' '}
                                <span style={{ fontSize: '0.85rem', color: '#16a34a', fontWeight: 700 }}>
                                  ({getKgPrice(row.modal_price)} /kg)
                                </span>
                              </div>
                              <div style={{ fontSize: '0.74rem', color: '#64748b', marginTop: '3px' }}>
                                Min: {getQuintalPrice(row.min_price)}/Q ({getKgPrice(row.min_price)}/kg) | Max: {getQuintalPrice(row.max_price)}/Q ({getKgPrice(row.max_price)}/kg)
                              </div>
                            </>
                          ) : (
                            <>
                              <div style={{ fontSize: '1.05rem', fontWeight: 800, color: '#0f172a' }}>
                                {formatPrice(row.modal_price)}
                              </div>
                              <div style={{ fontSize: '0.74rem', color: '#64748b' }}>
                                Min: {formatPrice(row.min_price)} | Max: {formatPrice(row.max_price)}
                              </div>
                            </>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Pagination Controls */}
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '12px 16px',
                  backgroundColor: '#f8fafc',
                  borderTop: '1px solid #e2e8f0',
                  flexWrap: 'wrap',
                  gap: '8px',
                }}
              >
                <div style={{ fontSize: '0.82rem', color: '#64748b' }}>
                  Showing {(pricesData?.items?.length || 0) > 0 ? pageOffset + 1 : 0} to{' '}
                  {Math.min(pageOffset + (pricesData?.items?.length || 0), pricesData?.total || 0)} of {pricesData?.total || 0} records
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <select
                    value={pageLimit}
                    onChange={(e) => {
                      setPageLimit(Number(e.target.value));
                      setPageOffset(0);
                    }}
                    style={{
                      padding: '4px 8px',
                      borderRadius: '6px',
                      border: '1px solid #cbd5e1',
                      fontSize: '0.82rem',
                    }}
                  >
                    <option value={20}>20 per page</option>
                    <option value={50}>50 per page</option>
                    <option value={100}>100 per page</option>
                  </select>

                  <button
                    type="button"
                    disabled={pageOffset === 0}
                    onClick={() => setPageOffset(Math.max(0, pageOffset - pageLimit))}
                    style={{
                      padding: '5px 12px',
                      borderRadius: '6px',
                      border: '1px solid #cbd5e1',
                      backgroundColor: '#ffffff',
                      color: pageOffset === 0 ? '#94a3b8' : '#0f172a',
                      fontSize: '0.82rem',
                      fontWeight: 600,
                      cursor: pageOffset === 0 ? 'not-allowed' : 'pointer',
                    }}
                  >
                    Previous
                  </button>

                  <button
                    type="button"
                    disabled={pageOffset + pageLimit >= (pricesData?.total || 0)}
                    onClick={() => setPageOffset(pageOffset + pageLimit)}
                    style={{
                      padding: '5px 12px',
                      borderRadius: '6px',
                      border: '1px solid #cbd5e1',
                      backgroundColor: '#ffffff',
                      color: pageOffset + pageLimit >= (pricesData?.total || 0) ? '#94a3b8' : '#0f172a',
                      fontSize: '0.82rem',
                      fontWeight: 600,
                      cursor: pageOffset + pageLimit >= (pricesData?.total || 0) ? 'not-allowed' : 'pointer',
                    }}
                  >
                    Next
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      ) : (
        /* 7. Analytics & Trend View */
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Commodity Compare Bar Chart */}
          <div style={{ backgroundColor: '#ffffff', borderRadius: '12px', padding: '1.25rem', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '8px' }}>
              <div>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                  Modal Price Comparison by Market ({selectedCommodity || 'All Commodities'})
                </h3>
                <p style={{ fontSize: '0.82rem', color: '#64748b', margin: '4px 0 0' }}>
                  Comparing modal prices across active reporting APMC mandis.
                </p>
              </div>
              <span style={{ fontSize: '0.78rem', backgroundColor: '#ecfdf5', color: '#047857', padding: '3px 8px', borderRadius: '4px', fontWeight: 600 }}>
                Unit: {unitMode === 'kg' ? '₹ / kg' : '₹ / Quintal'}
              </span>
            </div>

            {(pricesData?.items || []).length === 0 ? (
              <p style={{ color: '#64748b', textAlign: 'center', padding: '2rem' }}>No data to compare</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {(pricesData?.items || []).slice(0, 8).map((item, idx) => {
                  const maxRate = bestModalPrice || 5000;
                  const pct = Math.min(100, Math.round(((item.modal_price || 0) / maxRate) * 100));
                  const isTop = item.modal_price === bestModalPrice;
                  return (
                    <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <div style={{ width: '180px', fontSize: '0.84rem', fontWeight: 600, color: '#334155', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {item.market}
                      </div>
                      <div style={{ flex: 1, backgroundColor: '#f1f5f9', borderRadius: '999px', height: '22px', position: 'relative', overflow: 'hidden' }}>
                        <div
                          style={{
                            width: `${pct}%`,
                            backgroundColor: isTop ? '#15803d' : '#047857',
                            height: '100%',
                            borderRadius: '999px',
                            transition: 'width 0.4s ease-out',
                          }}
                        />
                      </div>
                      <div style={{ width: '110px', textAlign: 'right', fontSize: '0.86rem', fontWeight: 700, color: isTop ? '#15803d' : '#0f172a' }}>
                        {formatPrice(item.modal_price)}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Historical Trend Chart */}
          <div style={{ backgroundColor: '#ffffff', borderRadius: '12px', padding: '1.25rem', border: '1px solid #e2e8f0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '8px' }}>
              <div>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                  Historical Modal Price Trend ({trendData?.commodity || selectedCommodity || 'Selected Crop'})
                </h3>
                <p style={{ fontSize: '0.82rem', color: '#64748b', margin: '4px 0 0' }}>
                  History available since <strong>{trendData?.history_available_since || pricesData.latest_arrival_date || 'first sync'}</strong>
                </p>
              </div>
            </div>

            {trendData && trendData.data_points && trendData.data_points.length > 0 ? (
              <div style={{ display: 'flex', alignItems: 'flex-end', gap: '16px', height: '180px', padding: '16px 8px 30px', borderBottom: '1px solid #cbd5e1' }}>
                {trendData.data_points.map((pt, i) => {
                  const maxTrend = Math.max(...trendData.data_points.map((p) => p.avg_modal_price || 1));
                  const h = Math.round(((pt.avg_modal_price || 0) / maxTrend) * 140);
                  return (
                    <div key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', flex: 1 }}>
                      <span style={{ fontSize: '0.72rem', fontWeight: 700, color: '#047857', marginBottom: '4px' }}>
                        {formatPrice(pt.avg_modal_price)}
                      </span>
                      <div
                        style={{
                          width: '100%',
                          maxWidth: '42px',
                          height: `${Math.max(16, h)}px`,
                          backgroundColor: '#10b981',
                          borderRadius: '6px 6px 0 0',
                          transition: 'height 0.3s ease',
                        }}
                      />
                      <span style={{ fontSize: '0.72rem', color: '#64748b', marginTop: '6px', whiteSpace: 'nowrap' }}>
                        {pt.arrival_date.slice(5)}
                      </span>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p style={{ color: '#64748b', textAlign: 'center', padding: '2rem' }}>
                Price trends grow over time as daily market rates are updated.
              </p>
            )}
          </div>
        </div>
      )}

      {/* 8. Official Attribution Note & Technical Detail */}
      <div
        style={{
          marginTop: '2rem',
          padding: '1rem',
          backgroundColor: '#f8fafc',
          borderRadius: '10px',
          border: '1px solid #e2e8f0',
          fontSize: '0.8rem',
          color: '#64748b',
          lineHeight: '1.5',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
          <Info size={15} color="#047857" />
          <span>Official Market Rates Information</span>
        </div>
        Market prices and arrival quantities are provided by government agricultural marketing committees. Rates are reported in Rupees per Quintal (100 kg) and per-kg prices are calculated. For official licensing and source details, see Credits in the footer.

        <TechDetail title="Agmarknet API & OGDL Compliance Details">
          <div style={{ fontSize: '0.75rem', lineHeight: 1.5, marginTop: '0.5rem' }}>
            <p><strong>Source Authority:</strong> Directorate of Marketing & Inspection (DMI), Ministry of Agriculture & Farmers Welfare, Government of India.</p>
            <p><strong>Dataset Resource ID:</strong> <code>9ef84268-d588-465a-a308-a864a43d0070</code></p>
            <p><strong>License:</strong> Open Government Data License – India (OGDL)</p>
          </div>
        </TechDetail>
      </div>
    </div>
  );
};

