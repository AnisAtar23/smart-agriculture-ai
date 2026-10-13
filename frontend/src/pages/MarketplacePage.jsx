import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchNearbySellers, fetchProducts, addToCart } from '../api';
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
} from 'lucide-react';

export const MarketplacePage = () => {
  const { showToast, refreshCart, setIsCartOpen } = useApp();
  const [sellers, setSellers] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [radiusKm, setRadiusKm] = useState(50);
  const [expandedProduct, setExpandedProduct] = useState(null);
  const [selectedQuantities, setSelectedQuantities] = useState({});

  const userLat = 18.5204; // Pune demo coordinates
  const userLon = 73.8567;

  const loadData = async () => {
    setLoading(true);
    try {
      const [sellersData, productsData] = await Promise.all([
        fetchNearbySellers(userLat, userLon, radiusKm),
        fetchProducts(),
      ]);
      setSellers(sellersData);
      setProducts(productsData);
    } catch (err) {
      showToast('Could not load marketplace catalog.', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [radiusKm]);

  const handleQuantityChange = (listingId, delta) => {
    const current = selectedQuantities[listingId] || 1;
    const nextVal = Math.max(1, current + delta);
    setSelectedQuantities({ ...selectedQuantities, [listingId]: nextVal });
  };

  const handleAddToCart = async (listingId) => {
    const qty = selectedQuantities[listingId] || 1;
    try {
      await addToCart(listingId, qty);
      await refreshCart();
      showToast('Item added to cart.');
    } catch (err) {
      showToast(err.response?.data?.detail || 'Could not add to cart.', 'error');
    }
  };

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '1.85rem', marginBottom: '0.35rem' }}>Localized Agri Marketplace</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
            Direct catalog strictly linked to verified scientific recommendations. Compare multi-seller prices, delivery speeds, and stock availability.
          </p>
        </div>

        <button className="btn btn-primary" onClick={() => setIsCartOpen(true)}>
          <ShoppingBag size={16} />
          <span>View Cart & Checkout</span>
        </button>
      </div>

      {/* Verified Sellers Geolocation Ribbon */}
      <div className="glass-card" style={{ padding: '1.5rem', marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Store size={22} color="var(--primary-600)" />
            <h3 style={{ fontSize: '1.15rem' }}>Verified Agri-Input Dealers Nearby</h3>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
            <span style={{ color: 'var(--text-muted)' }}>Proximity Radius:</span>
            <select
              className="form-select"
              value={radiusKm}
              onChange={(e) => setRadiusKm(Number(e.target.value))}
              style={{ padding: '0.3rem 0.6rem', fontSize: '0.85rem' }}
            >
              <option value="25">Within 25 km</option>
              <option value="50">Within 50 km</option>
              <option value="100">Within 100 km</option>
            </select>
          </div>
        </div>

        <div className="grid-3">
          {sellers.map((seller) => (
            <div
              key={seller.id}
              style={{
                border: '1px solid var(--surface-border)',
                borderRadius: '0.75rem',
                padding: '1rem',
                background: 'var(--surface-subtle)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '0.35rem' }}>
                <strong style={{ fontSize: '0.95rem', color: 'var(--text-main)' }}>{seller.name}</strong>
                <span className="badge badge-grade-a" style={{ fontSize: '0.65rem' }}>
                  ★ {seller.rating || '4.8'}
                </span>
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                License: {seller.business_license}
              </div>
              <div style={{ fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.4rem', color: 'var(--text-main)' }}>
                <MapPin size={14} color="var(--primary-600)" />
                <span>
                  {seller.city}, {seller.state} • <strong>{seller.distance_km} km away</strong>
                </span>
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--primary-700)', marginTop: '0.35rem', fontWeight: 600 }}>
                📞 {seller.contact_phone}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Product Catalog Linked to Management Options */}
      <div>
        <h3 style={{ fontSize: '1.35rem', marginBottom: '1rem' }}>Prescribed Commercial Formulations</h3>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          {products.map((product) => {
            const isExpanded = expandedProduct === product.id;
            return (
              <div key={product.id} className="glass-card" style={{ padding: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
                  <div style={{ display: 'flex', gap: '1.25rem', alignItems: 'flex-start' }}>
                    {product.image_url && (
                      <img
                        src={product.image_url}
                        alt={product.name}
                        style={{
                          width: '90px',
                          height: '90px',
                          borderRadius: '0.75rem',
                          objectFit: 'cover',
                          border: '1px solid var(--surface-border)',
                        }}
                      />
                    )}
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
                        <span className="badge badge-grade-a">{product.category}</span>
                        <span style={{ fontSize: '0.75rem', color: 'var(--primary-800)', fontWeight: 600 }}>
                          Prescribed for Recommendation Option #{product.management_option_id}
                        </span>
                      </div>
                      <h4 style={{ fontSize: '1.2rem', color: 'var(--text-main)' }}>{product.name}</h4>
                      <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                        Brand: <strong>{product.brand}</strong> • Active: <strong>{product.active_ingredient}</strong>
                      </div>
                    </div>
                  </div>

                  {/* Price Banner */}
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 700 }}>STARTING FROM</div>
                    <div style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--primary-800)' }}>
                      ₹{product.min_price?.toFixed(0)}
                    </div>
                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={() => setExpandedProduct(isExpanded ? null : product.id)}
                      style={{ marginTop: '0.5rem' }}
                    >
                      <span>Compare {product.listings.length} Sellers</span>
                      {isExpanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                    </button>
                  </div>
                </div>

                {/* Multi-Seller Price Comparison Accordion */}
                {isExpanded && (
                  <div
                    style={{
                      marginTop: '1.25rem',
                      paddingTop: '1.25rem',
                      borderTop: '1px solid var(--surface-border)',
                    }}
                  >
                    <div style={{ fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.75rem', color: 'var(--text-main)' }}>
                      COMPETITIVE SELLER QUOTES & INVENTORY:
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                      {product.listings.map((listing, lIdx) => {
                        const isBestPrice = lIdx === 0;
                        const qty = selectedQuantities[listing.id] || 1;

                        return (
                          <div
                            key={listing.id}
                            style={{
                              border: `1px solid ${isBestPrice ? 'var(--primary-500)' : 'var(--surface-border)'}`,
                              background: isBestPrice ? 'var(--primary-50)' : 'white',
                              borderRadius: '0.75rem',
                              padding: '1rem',
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'space-between',
                              flexWrap: 'wrap',
                              gap: '0.75rem',
                            }}
                          >
                            <div>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                <strong style={{ fontSize: '0.95rem' }}>{listing.seller.name}</strong>
                                {isBestPrice && <span className="badge badge-grade-a">Lowest Price</span>}
                              </div>
                              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                                {listing.seller.city}, {listing.seller.state} • Stock: {listing.stock_quantity} units
                              </div>
                            </div>

                            <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                              <div style={{ textAlign: 'right' }}>
                                <div style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-main)' }}>
                                  ₹{listing.price}
                                </div>
                                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>per {listing.unit}</div>
                              </div>

                              {/* Quantity Selector */}
                              <div style={{ display: 'flex', alignItems: 'center', border: '1px solid var(--surface-border)', borderRadius: '0.5rem', background: 'white' }}>
                                <button
                                  type="button"
                                  onClick={() => handleQuantityChange(listing.id, -1)}
                                  style={{ padding: '0.35rem 0.5rem', border: 'none', background: 'transparent', cursor: 'pointer' }}
                                >
                                  <Minus size={14} />
                                </button>
                                <span style={{ padding: '0.2rem 0.6rem', fontSize: '0.85rem', fontWeight: 700 }}>
                                  {qty}
                                </span>
                                <button
                                  type="button"
                                  onClick={() => handleQuantityChange(listing.id, 1)}
                                  style={{ padding: '0.35rem 0.5rem', border: 'none', background: 'transparent', cursor: 'pointer' }}
                                >
                                  <Plus size={14} />
                                </button>
                              </div>

                              <button
                                className="btn btn-primary btn-sm"
                                onClick={() => handleAddToCart(listing.id)}
                              >
                                <ShoppingBag size={14} />
                                <span>Add to Cart</span>
                              </button>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
