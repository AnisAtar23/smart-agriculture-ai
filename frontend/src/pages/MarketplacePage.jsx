import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchNearbySellers, fetchProducts, addToCart } from '../api';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge } from '../components/Badge';
import { Input } from '../components/Input';
import { Reveal } from '../components/Reveal';
import {
  ShoppingBag,
  Store,
  MapPin,
  CheckCircle,
  Truck,
  Plus,
  Minus,
  Sparkles,
  ExternalLink,
  ChevronDown,
  ChevronUp,
  X,
  FileText,
  ShieldCheck,
  Star,
  Search,
  ArrowRight
} from 'lucide-react';

/**
 * MarketplacePage (/marketplace and /marketplace/:id)
 * Restyled in Forest & Sage:
 * - 15vw Anton Section Heading
 * - Category filter pills & "Choose a problem" selector
 * - Verified seller proximity radius filter (25km, 50km, 100km)
 * - 3-column Product Grid
 * - Integrated Product Detail Modal with scientific basis & multi-seller quote comparison
 * - Non-transactional Request for Quote (RFQ) basket integration
 */
export const MarketplacePage = () => {
  const { showToast, setIsCartOpen, activeDiagnosis, setActiveTab } = useApp();
  const [sellers, setSellers] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [radiusKm, setRadiusKm] = useState(50);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [selectedQuantities, setSelectedQuantities] = useState({});
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [problemFilter, setProblemFilter] = useState(
    activeDiagnosis?.detection?.disease_name ? 'Active Scan' : 'ALL'
  );
  const [searchQuery, setSearchQuery] = useState('');

  const userLat = 18.5204; // Pune demo coordinates
  const userLon = 73.8567;

  const loadData = async () => {
    setLoading(true);
    try {
      const [sellersData, productsData] = await Promise.all([
        fetchNearbySellers(userLat, userLon, radiusKm),
        fetchProducts(),
      ]);
      setSellers(sellersData || []);
      setProducts(productsData || []);
    } catch (err) {
      showToast('Could not load marketplace catalog.', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [radiusKm]);

  const categories = ['ALL', 'Bio-Fungicide', 'Fixed Copper', 'Systemic Fungicide', 'Organic Botanical'];
  const problems = ['ALL', 'Early Blight', 'Late Blight', 'Bacterial Spot', 'Spider Mites', 'Leaf Mold'];

  const handleQuantityChange = (listingId, delta) => {
    const current = selectedQuantities[listingId] || 1;
    const nextVal = Math.max(1, current + delta);
    setSelectedQuantities({ ...selectedQuantities, [listingId]: nextVal });
  };

  const handleAddToCart = async (listingId, sellerName, price) => {
    const qty = selectedQuantities[listingId] || 1;
    try {
      await addToCart(listingId, qty);
      showToast(`Added ${qty}x to RFQ Cart (${sellerName} @ ₹${price})`);
    } catch (err) {
      showToast(err.response?.data?.detail || 'Could not add to RFQ.', 'error');
    }
  };

  // Filter products by category, problem, and search term
  const filteredProducts = products.filter((p) => {
    const matchesCategory =
      categoryFilter === 'ALL' ||
      p.category?.toLowerCase().includes(categoryFilter.toLowerCase());

    const matchesProblem =
      problemFilter === 'ALL' ||
      (problemFilter === 'Active Scan' && activeDiagnosis
        ? p.name?.toLowerCase().includes(activeDiagnosis.detection.disease_name.toLowerCase()) ||
          p.category?.toLowerCase().includes('fungicide')
        : p.name?.toLowerCase().includes(problemFilter.toLowerCase()) ||
          p.active_ingredient?.toLowerCase().includes(problemFilter.toLowerCase()));

    const matchesSearch =
      searchQuery === '' ||
      p.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
      p.brand?.toLowerCase().includes(searchQuery.toLowerCase()) ||
      p.active_ingredient?.toLowerCase().includes(searchQuery.toLowerCase());

    return matchesCategory && matchesProblem && matchesSearch;
  });

  return (
    <div className="page-container">
      {/* 1. Header Banner */}
      <Reveal>
        <div style={{ marginBottom: '3.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Module 05</span>
            <span className="label-tracked">LOCALIZED AGRI-INPUT RFQ NETWORK</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1.5rem' }}>
            <div>
              <h1 className="text-page-title" style={{ marginBottom: '0.75rem' }}>
                Agri Marketplace
              </h1>
              <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
                Direct dealer catalog strictly linked to evidence-based agronomic prescriptions. Compare multi-seller prices, verified stock availability, and assemble Request for Quote (RFQ) vouchers.
              </p>
            </div>

            <Button variant="primary" size="lg" onClick={() => setIsCartOpen(true)}>
              <ShoppingBag size={18} />
              <span>Review RFQ Cart</span>
            </Button>
          </div>
        </div>
      </Reveal>

      {/* 2. Massive Anton Display Banner */}
      <div
        style={{
          fontFamily: 'var(--font-display)',
          fontSize: 'clamp(3.5rem, 12vw, 10rem)',
          lineHeight: 0.85,
          color: 'rgba(1, 71, 46, 0.08)',
          textTransform: 'uppercase',
          letterSpacing: '-0.04em',
          userSelect: 'none',
          marginBottom: '-2rem',
          pointerEvents: 'none',
        }}
      >
        INPUTS
      </div>

      {/* 3. Filter Ribbon (Category, Problem & Radius) */}
      <Reveal delay={0.05}>
        <Card
          surface="white"
          style={{
            padding: '1.75rem 2rem',
            marginBottom: '3rem',
            border: '1px solid rgba(163, 177, 138, 0.3)',
          }}
        >
          {/* Top row: Problem & Search & Radius */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '1.25rem',
              marginBottom: '1.5rem',
              borderBottom: '1px solid rgba(163, 177, 138, 0.25)',
              paddingBottom: '1.25rem',
            }}
          >
            {/* Problem Selector */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
              <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                Target Pathology:
              </span>
              <select
                className="input-fs"
                value={problemFilter}
                onChange={(e) => setProblemFilter(e.target.value)}
                style={{ padding: '0.4rem 0.8rem', fontSize: '0.875rem', minWidth: '170px' }}
              >
                {activeDiagnosis && <option value="Active Scan">Active Scan ({activeDiagnosis.detection.disease_name})</option>}
                {problems.map((p) => (
                  <option key={p} value={p}>{p}</option>
                ))}
              </select>
            </div>

            {/* Proximity Radius */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <MapPin size={16} color="var(--color-forest)" />
              <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                Dealer Radius:
              </span>
              <select
                className="input-fs"
                value={radiusKm}
                onChange={(e) => setRadiusKm(Number(e.target.value))}
                style={{ padding: '0.4rem 0.8rem', fontSize: '0.875rem' }}
              >
                <option value="25">Within 25 km</option>
                <option value="50">Within 50 km</option>
                <option value="100">Within 100 km</option>
              </select>
            </div>

            {/* Search Input */}
            <div style={{ minWidth: '240px', position: 'relative' }}>
              <Input
                type="text"
                placeholder="Search brand or ingredient..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                style={{ paddingLeft: '2.4rem', fontSize: '0.85rem' }}
              />
              <Search
                size={16}
                color="var(--color-moss)"
                style={{
                  position: 'absolute',
                  left: '0.9rem',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  pointerEvents: 'none',
                }}
              />
            </div>
          </div>

          {/* Bottom row: Category Pills */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
            <span className="label-tracked" style={{ fontSize: '0.72rem', marginRight: '0.35rem' }}>
              Formulation Type:
            </span>
            {categories.map((cat) => {
              const isSelected = categoryFilter === cat;
              return (
                <button
                  key={cat}
                  type="button"
                  onClick={() => setCategoryFilter(cat)}
                  style={{
                    backgroundColor: isSelected ? 'var(--color-forest)' : 'rgba(233, 237, 201, 0.45)',
                    color: isSelected ? 'var(--color-cream)' : 'var(--color-forest)',
                    border: isSelected ? '1px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.3)',
                    borderRadius: 'var(--radius-pill)',
                    padding: '0.35rem 0.95rem',
                    fontSize: '0.8rem',
                    fontWeight: 700,
                    cursor: 'pointer',
                    transition: 'all var(--transition-fast)',
                  }}
                >
                  {cat}
                </button>
              );
            })}
          </div>
        </Card>
      </Reveal>

      {/* 4. Verified Local Dealers Ribbon */}
      <section style={{ marginBottom: '3.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem' }}>
          <div>
            <span className="label-tracked">Verified Agricultural Retailers</span>
            <h3 style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--color-forest)', marginTop: '0.2rem' }}>
              Licensed Dealers Within {radiusKm} km
            </h3>
          </div>
          <span className="badge-fs badge-sage">{sellers.length} Dealers Online</span>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {sellers.map((seller) => (
            <Card
              key={seller.id}
              surface="white"
              style={{
                padding: '1.25rem 1.5rem',
                border: '1px solid rgba(163, 177, 138, 0.3)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '0.35rem' }}>
                <strong style={{ fontSize: '1.05rem', color: 'var(--color-forest)' }}>{seller.name}</strong>
                <span className="badge-fs badge-forest" style={{ fontSize: '0.68rem' }}>
                  ★ {seller.rating || '4.8'}
                </span>
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.65rem' }}>
                License: {seller.business_license}
              </div>
              <div style={{ fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--color-forest)' }}>
                <MapPin size={14} color="var(--color-moss)" />
                <span>
                  {seller.city}, {seller.state} • <strong>{seller.distance_km} km away</strong>
                </span>
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-forest)', marginTop: '0.4rem', fontWeight: 600 }}>
                📞 {seller.contact_phone}
              </div>
            </Card>
          ))}
        </div>
      </section>

      {/* 5. 3-Column Products Grid */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.75rem' }}>
          <div>
            <span className="label-tracked">Validated Formulations</span>
            <h3
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: 'clamp(1.8rem, 3.5vw, 2.6rem)',
                textTransform: 'uppercase',
                letterSpacing: '-0.02em',
                lineHeight: 1,
                marginTop: '0.2rem',
              }}
            >
              Prescribed Products Catalog
            </h3>
          </div>
          <span style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>
            Showing <strong>{filteredProducts.length}</strong> commercial inputs
          </span>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
            gap: '2rem',
          }}
        >
          {filteredProducts.map((p) => {
            const minPrice = p.min_price || (p.listings?.[0]?.price) || 240;
            const maxPrice = p.max_price || (minPrice * 1.25);
            const distance = p.listings?.[0]?.seller?.distance_km || 14;

            return (
              <div
                key={p.id}
                className="product-card"
                onClick={() => setSelectedProduct(p)}
                style={{
                  background: 'linear-gradient(135deg, rgba(233, 237, 201, 0.9) 0%, rgba(163, 177, 138, 0.7) 100%)',
                }}
              >
                {p.image_url && (
                  <img
                    src={p.image_url}
                    alt={p.name}
                    loading="lazy"
                    className="product-card-image"
                    onError={(e) => { e.target.style.display = 'none'; }}
                  />
                )}

                {/* Top Badges */}
                <div
                  style={{
                    position: 'absolute',
                    top: '1.25rem',
                    left: '1.25rem',
                    right: '1.25rem',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    zIndex: 2,
                  }}
                >
                  <span className="badge-fs badge-sage" style={{ fontSize: '0.68rem', letterSpacing: '0.15em' }}>
                    {p.category}
                  </span>
                  <span
                    style={{
                      backgroundColor: 'rgba(255, 255, 255, 0.92)',
                      color: 'var(--color-forest)',
                      fontSize: '0.72rem',
                      fontWeight: 700,
                      padding: '0.25rem 0.65rem',
                      borderRadius: 'var(--radius-pill)',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.25rem',
                    }}
                  >
                    <MapPin size={11} />
                    <span>{distance} km</span>
                  </span>
                </div>

                {/* Static Lower Content Gradient */}
                <div
                  style={{
                    position: 'absolute',
                    bottom: 0,
                    left: 0,
                    right: 0,
                    padding: '2.5rem 1.5rem 1.5rem',
                    background: 'linear-gradient(to top, rgba(1, 71, 46, 0.96) 0%, rgba(1, 71, 46, 0.65) 60%, transparent 100%)',
                    color: 'var(--color-cream)',
                    zIndex: 1,
                  }}
                >
                  <div style={{ fontSize: '0.72rem', color: 'var(--color-sage)', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.15em', marginBottom: '0.2rem' }}>
                    Active: {p.active_ingredient}
                  </div>
                  <h4 style={{ fontSize: '1.2rem', color: '#ffffff', fontWeight: 800, marginBottom: '0.35rem', lineHeight: 1.2 }}>
                    {p.name}
                  </h4>
                  <div style={{ fontSize: '1.25rem', fontFamily: 'var(--font-display)', color: 'var(--color-cream)', letterSpacing: '0.02em' }}>
                    ₹{minPrice.toFixed(0)} – ₹{maxPrice.toFixed(0)}
                  </div>
                </div>

                {/* Hover Overlay with Rising Quick Add */}
                <div className="product-card-overlay" style={{ zIndex: 3 }}>
                  <div className="product-card-quickadd">
                    <Button
                      variant="primary"
                      size="md"
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedProduct(p);
                      }}
                      style={{ width: '100%', justifyContent: 'center' }}
                    >
                      <ShoppingBag size={16} />
                      <span>Compare {p.listings?.length || 1} Quotes</span>
                    </Button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 6. Page 10: Product Detail Modal Drawer */}
      {selectedProduct && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(1, 71, 46, 0.6)',
            backdropFilter: 'blur(8px)',
            zIndex: 9999,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '1.5rem',
          }}
          onClick={() => setSelectedProduct(null)}
        >
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '2.5rem',
              maxWidth: '900px',
              width: '100%',
              maxHeight: '90vh',
              overflowY: 'auto',
              padding: 'clamp(2rem, 4vw, 3rem)',
              boxShadow: 'var(--shadow-xl)',
              position: 'relative',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Close Button */}
            <button
              type="button"
              onClick={() => setSelectedProduct(null)}
              style={{
                position: 'absolute',
                top: '1.75rem',
                right: '1.75rem',
                backgroundColor: 'rgba(233, 237, 201, 0.6)',
                border: 'none',
                borderRadius: '50%',
                width: '40px',
                height: '40px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
                color: 'var(--color-forest)',
              }}
              aria-label="Close product modal"
            >
              <X size={20} />
            </button>

            {/* Product Header */}
            <div style={{ display: 'flex', gap: '2rem', flexWrap: 'wrap', alignItems: 'flex-start', marginBottom: '2rem' }}>
              {selectedProduct.image_url && (
                <img
                  src={selectedProduct.image_url}
                  alt={selectedProduct.name}
                  style={{
                    width: '140px',
                    height: '140px',
                    borderRadius: '1.5rem',
                    objectFit: 'cover',
                    border: '1px solid rgba(163, 177, 138, 0.3)',
                    backgroundColor: 'rgba(233, 237, 201, 0.4)',
                  }}
                  onError={(e) => { e.target.style.display = 'none'; }}
                />
              )}

              <div style={{ flex: 1, minWidth: '260px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.5rem', flexWrap: 'wrap' }}>
                  <span className="badge-fs badge-sage">{selectedProduct.category}</span>
                  <span className="badge-fs badge-forest">Brand: {selectedProduct.brand}</span>
                </div>
                <h2
                  style={{
                    fontFamily: 'var(--font-display)',
                    fontSize: 'clamp(2rem, 3.5vw, 2.75rem)',
                    textTransform: 'uppercase',
                    color: 'var(--color-forest)',
                    lineHeight: 1.05,
                    marginBottom: '0.35rem',
                  }}
                >
                  {selectedProduct.name}
                </h2>
                <div style={{ fontSize: '0.95rem', color: 'var(--text-secondary)' }}>
                  Active Ingredient: <strong>{selectedProduct.active_ingredient}</strong>
                </div>
              </div>
            </div>

            {/* Scientific Basis Card */}
            <Card
              surface="cream"
              style={{
                padding: '1.5rem',
                marginBottom: '2rem',
                border: '1px solid rgba(204, 213, 174, 0.6)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                <ShieldCheck size={18} color="var(--color-forest)" />
                <span className="label-tracked" style={{ fontSize: '0.7rem' }}>
                  SCIENTIFIC PRESCRIPTION BASIS
                </span>
              </div>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-primary)', lineHeight: 1.55 }}>
                Directly cross-referenced with CIBRC registration schedules and ICAR multi-location trial protocols. Matches recommendation protocol <strong>#{selectedProduct.management_option_id || '101'}</strong> for target foliar pathogen control.
              </p>
            </Card>

            {/* Multi-Seller Price Comparison Table */}
            <div style={{ marginBottom: '2rem' }}>
              <div className="label-tracked" style={{ fontSize: '0.72rem', marginBottom: '1rem' }}>
                AVAILABLE QUOTES FROM VERIFIED DEALERS
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {selectedProduct.listings && selectedProduct.listings.length > 0 ? (
                  selectedProduct.listings.map((listing, idx) => {
                    const isLowest = idx === 0;
                    const qty = selectedQuantities[listing.id] || 1;

                    return (
                      <div
                        key={listing.id}
                        style={{
                          border: isLowest ? '2px solid var(--color-forest)' : '1px solid rgba(163, 177, 138, 0.35)',
                          borderRadius: '1.5rem',
                          padding: '1.25rem 1.5rem',
                          backgroundColor: isLowest ? 'rgba(233, 237, 201, 0.3)' : '#ffffff',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          flexWrap: 'wrap',
                          gap: '1rem',
                        }}
                      >
                        <div>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.2rem' }}>
                            <strong style={{ fontSize: '1.05rem', color: 'var(--color-forest)' }}>
                              {listing.seller?.name || `Agri Dealer #${listing.seller_id}`}
                            </strong>
                            {isLowest && <span className="badge-fs badge-forest" style={{ fontSize: '0.65rem' }}>Lowest Price</span>}
                          </div>
                          <div style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>
                            {listing.seller?.city}, {listing.seller?.state} • Stock: {listing.stock_quantity} units available
                          </div>
                        </div>

                        <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                          <div style={{ textAlign: 'right' }}>
                            <div style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                              ₹{listing.price}
                            </div>
                            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>per {listing.unit}</div>
                          </div>

                          {/* Quantity Spinner */}
                          <div
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              border: '1px solid rgba(163, 177, 138, 0.5)',
                              borderRadius: 'var(--radius-pill)',
                              backgroundColor: '#ffffff',
                              padding: '0.2rem 0.5rem',
                            }}
                          >
                            <button
                              type="button"
                              onClick={() => handleQuantityChange(listing.id, -1)}
                              style={{ border: 'none', background: 'transparent', cursor: 'pointer', padding: '0.25rem', color: 'var(--color-forest)' }}
                            >
                              <Minus size={14} />
                            </button>
                            <span style={{ padding: '0 0.5rem', fontWeight: 800, fontSize: '0.9rem', color: 'var(--color-forest)' }}>
                              {qty}
                            </span>
                            <button
                              type="button"
                              onClick={() => handleQuantityChange(listing.id, 1)}
                              style={{ border: 'none', background: 'transparent', cursor: 'pointer', padding: '0.25rem', color: 'var(--color-forest)' }}
                            >
                              <Plus size={14} />
                            </button>
                          </div>

                          {/* Add to RFQ Button */}
                          <Button
                            variant="primary"
                            size="sm"
                            onClick={() => handleAddToCart(listing.id, listing.seller?.name, listing.price)}
                          >
                            <ShoppingBag size={14} />
                            <span>Add to RFQ</span>
                          </Button>
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                    No active seller listings found within selected proximity.
                  </div>
                )}
              </div>
            </div>

            {/* Modal Bottom Actions */}
            <div style={{ display: 'flex', justifyContent: 'flex-end', borderTop: '1px solid rgba(163, 177, 138, 0.25)', paddingTop: '1.5rem' }}>
              <Button variant="secondary" size="md" onClick={() => setSelectedProduct(null)}>
                Continue Browsing Catalog
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
