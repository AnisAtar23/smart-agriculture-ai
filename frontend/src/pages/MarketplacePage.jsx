import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  Search,
  ShoppingBag,
  Star,
  Heart,
  ChevronLeft,
  Minus,
  Plus,
  CheckCircle2,
  ShieldCheck,
  Tag,
  ArrowRight,
  FlaskConical,
  Leaf,
  Sprout
} from 'lucide-react';

/**
 * Safe Product Image Component
 * Renders high-res photograph if valid, or a rich botanical gradient card on error.
 * Guaranteed to NEVER show broken image icons!
 */
const SafeProductImage = ({ src, alt, category, title, style, opacity = 1 }) => {
  const [error, setError] = useState(false);

  if (error || !src) {
    const isChem = category?.toLowerCase().includes('pesticide') || title?.toLowerCase().includes('copper');
    const isBio = category?.toLowerCase().includes('organic') || title?.toLowerCase().includes('tricho') || title?.toLowerCase().includes('neem');
    const isFert = category?.toLowerCase().includes('fertilizer');
    const isSeed = category?.toLowerCase().includes('seed');

    const bg = isChem ? '#e0f2fe' : isBio ? '#dcfce7' : isFert ? '#fef3c7' : isSeed ? '#fce7f3' : '#f1f5f9';
    const color = isChem ? '#0369a1' : isBio ? '#15803d' : isFert ? '#b45309' : isSeed ? '#be185d' : '#475569';
    const Icon = isChem ? FlaskConical : isBio ? Leaf : isFert ? Sprout : isSeed ? Sprout : ShoppingBag;

    return (
      <div
        style={{
          width: '100%',
          height: '100%',
          backgroundColor: bg,
          color: color,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '0.4rem',
          padding: '0.75rem',
          textAlign: 'center',
          borderRadius: 'inherit',
          ...style,
        }}
      >
        <Icon size={32} />
        <span style={{ fontSize: '0.75rem', fontWeight: 800, lineHeight: 1.2 }}>{title}</span>
        <span style={{ fontSize: '0.65rem', opacity: 0.85 }}>{category}</span>
      </div>
    );
  }

  return (
    <img
      src={src}
      alt={alt}
      onError={() => setError(true)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        opacity,
        ...style,
      }}
    />
  );
};

/**
 * Screen 6: Marketplace Page (/marketplace)
 * Screen 7: Product Detail Page (/product/:id)
 * Matches reference mockup:
 * - Title: Agricultural Products
 * - Subtitle: Find the best products for healthy and high-yield crops.
 * - Search bar + Cart (2) button
 * - Filter pills: All, Fertilizers, Pesticides, Seeds, Organic, Plant Care, Tools
 * - 4-column product grid with heart icon, category, title, price, star rating, ADD TO CART button
 * - Product detail view (Screen 7): Back button, left photo + 4-thumbnail gallery,
 *   right title, rating, price, description, tags, quantity selector, ADD TO CART, bottom tabs.
 */
export const MarketplacePage = () => {
  const { cart, setCart, setIsCartOpen, showToast } = useApp();

  const [activeCategory, setActiveCategory] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [activeDetailTab, setActiveDetailTab] = useState('Description');
  const [detailQuantity, setDetailQuantity] = useState(1);
  const [favorites, setFavorites] = useState({});

  const categories = ['All', 'Fertilizers', 'Pesticides', 'Seeds', 'Organic', 'Plant Care', 'Tools'];

  const products = [
    {
      id: 1,
      title: 'Neem Oil (Organic)',
      category: 'Plant Care',
      price: 299,
      rating: 4.8,
      reviews: 120,
      image: 'https://images.unsplash.com/photo-1608571423902-eed4a5ad8108?auto=format&fit=crop&w=400&q=80',
      description: 'Cold-pressed 100% pure organic neem oil concentrate with high azadirachtin content. Provides powerful natural protection against sucking pests, mites, and foliar fungal spores.',
      tags: ['Organic', 'Eco-friendly'],
      suitable: 'Suitable for all vegetables & fruit crops',
      benefits: ['Repels over 200 species of insect pests', '100% non-toxic to pollinators when applied at dusk', 'Leaves zero chemical residue on harvested produce'],
      howToUse: 'Mix 5ml Neem Oil + 1ml liquid soap per 1 liter water. Spray thoroughly on upper and lower foliar surfaces.',
    },
    {
      id: 2,
      title: 'Organic Fertilizer for Plants',
      category: 'Fertilizers',
      subCategory: 'Soil Nutrition',
      price: 450,
      rating: 4.6,
      reviews: 96,
      image: 'https://images.unsplash.com/photo-1622383563227-04401ab4e5ea?auto=format&fit=crop&w=400&q=80',
      description: 'Organic fertilizer enriched with essential macro and micro nutrients for healthy plant growth. Formulated with humic acid and mycorrhizal fungi for vibrant root expansion.',
      tags: ['Organic', 'Eco-friendly'],
      suitable: 'Suitable for vegetables, fruits and all crops',
      benefits: ['Enhances soil microbial diversity', 'Improves moisture retention by up to 25%', 'Boosts flowering and fruit set naturally'],
      howToUse: 'Apply 50g–100g per plant near the root drip zone. Water immediately after soil incorporation.',
    },
    {
      id: 3,
      title: 'Trichoderma Bio Fungicide',
      category: 'Organic',
      subCategory: 'Disease Control',
      price: 320,
      rating: 4.7,
      reviews: 75,
      image: 'https://images.unsplash.com/photo-1574943320219-553eb213f72d?auto=format&fit=crop&w=400&q=80',
      description: 'Antagonistic fungal bio-control formulation (Trichoderma harzianum 2x10^9 CFU/g). Shields root zones and foliar tissue from Rhizoctonia, Fusarium, and Alternaria.',
      tags: ['Biological', 'ICAR Certified'],
      suitable: 'Tomato, Potato, Chilli, and Pulses',
      benefits: ['Suppresses soil-borne wilt and root rots', 'Stimulates systemic plant defense resistance', 'Zero Pre-Harvest Interval (PHI 0 days)'],
      howToUse: 'Dissolve 5g per liter water for foliar spray, or 1kg per 100kg farmyard manure for soil application.',
    },
    {
      id: 4,
      title: 'NPK Water Soluble Fertilizer',
      category: 'Fertilizers',
      subCategory: 'Plant Growth',
      price: 650,
      rating: 4.5,
      reviews: 60,
      image: 'https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?auto=format&fit=crop&w=400&q=80',
      description: 'Balanced 19:19:19 100% water-soluble nutrient complex. Provides rapid vegetative surge, lush green foliar expansion, and balanced chlorophyll development.',
      tags: ['High Yield', 'Fast Acting'],
      suitable: 'All horticultural and cereal crops',
      benefits: ['Immediate foliar absorption within 4 hours', 'Prevents early-season nutrient deficiencies', 'Compatible with drip fertigation systems'],
      howToUse: 'Dissolve 5g per liter water. Apply every 15 days during active vegetative growth phase.',
    },
    {
      id: 5,
      title: 'Copper Oxychloride 50% WP',
      category: 'Pesticides',
      subCategory: 'Fungicides',
      price: 380,
      rating: 4.7,
      reviews: 88,
      image: 'https://images.unsplash.com/photo-1563514227147-6d2ff665a6a0?auto=format&fit=crop&w=400&q=80',
      description: 'Broad-spectrum protective copper fungicide and bactericide. Prevents Early Blight, Late Blight, and Bacterial Leaf Spot across solanaceous fields.',
      tags: ['Preventative', 'CIBRC Approved'],
      suitable: 'Tomato, Potato, Grapes, and Vegetables',
      benefits: ['Forms a resilient protective copper barrier', 'Low risk of pathogen resistance build-up', 'Controls bacterial blight complex'],
      howToUse: 'Mix 2.5g to 3g per liter water. Spray thoroughly before continuous rain spells.',
    },
    {
      id: 6,
      title: 'Hybrid F1 Tomato Seeds',
      category: 'Seeds',
      subCategory: 'High Yield',
      price: 490,
      rating: 4.9,
      reviews: 140,
      image: 'https://images.unsplash.com/photo-1592841200221-a6898f307baa?auto=format&fit=crop&w=400&q=80',
      description: 'Premium determinate hybrid tomato seeds with dual resistance to Tomato Leaf Curl Virus (ToLCV) and Bacterial Wilt. Produces firm, glossy red fruit.',
      tags: ['Certified F1', 'Disease Resistant'],
      suitable: 'Kharif and Rabi cropping seasons',
      benefits: ['High yield potential up to 35 tons/acre', 'Uniform firm fruits with excellent shelf life', 'High tolerance to heat stress'],
      howToUse: 'Sow in nursery pro-trays with coco peat. Transplant sturdy 25-day-old seedlings into field.',
    },
    {
      id: 7,
      title: 'Agricultural Battery Sprayer (16L)',
      category: 'Tools',
      subCategory: 'Equipment',
      price: 2450,
      rating: 4.8,
      reviews: 110,
      image: 'https://images.unsplash.com/photo-1589923188900-85dae523342b?auto=format&fit=crop&w=400&q=80',
      description: '16-liter heavy duty knapsack battery sprayer with 12V 12Ah lithium rechargeable battery. Provides continuous high-pressure fine droplet misting for 6 hours.',
      tags: ['Heavy Duty', 'Rechargeable'],
      suitable: 'Field spraying, orchard misting',
      benefits: ['Saves manual pumping labor', 'Uniform droplet spray reduces chemical wastage', 'Telescopic stainless steel lance included'],
      howToUse: 'Charge battery fully before field use. Rinse tank thoroughly with clean water after each chemical spray.',
    },
    {
      id: 8,
      title: 'Sticky Insect Trap Cards (Pack of 20)',
      category: 'Plant Care',
      subCategory: 'Vector Management',
      price: 280,
      rating: 4.6,
      reviews: 55,
      image: 'https://images.unsplash.com/photo-1530836369250-ef72a3f5cda8?auto=format&fit=crop&w=400&q=80',
      description: 'Weatherproof double-sided yellow and blue sticky traps. Non-toxic monitoring and mass trapping of whiteflies, aphids, thrips, and leaf miners.',
      tags: ['Chemical Free', 'IPM Approved'],
      suitable: 'Open field & protected polyhouses',
      benefits: ['Suppresses vector insects transmitting leaf curl viruses', 'UV-resistant glue remains sticky in rain and sun', '100% pesticide-free'],
      howToUse: 'Hang 10 to 12 traps per acre just above the crop canopy height using wooden stakes.',
    },
  ];

  const cartItemCount = cart?.items?.reduce((sum, item) => sum + (item.quantity || 1), 0) || 0;

  const toggleFavorite = (productId, e) => {
    e.stopPropagation();
    setFavorites((prev) => ({ ...prev, [productId]: !prev[productId] }));
  };

  const handleAddToCart = (product, qty = 1) => {
    setCart((prev) => {
      const existing = prev.items.find((item) => item.product_id === product.id);
      let updatedItems;
      if (existing) {
        updatedItems = prev.items.map((item) =>
          item.product_id === product.id ? { ...item, quantity: item.quantity + qty } : item
        );
      } else {
        updatedItems = [
          ...prev.items,
          {
            product_id: product.id,
            name: product.title,
            price: product.price,
            quantity: qty,
            image: product.image,
          },
        ];
      }
      return {
        ...prev,
        items: updatedItems,
        item_count: updatedItems.reduce((acc, curr) => acc + curr.quantity, 0),
        total_amount: updatedItems.reduce((acc, curr) => acc + curr.price * curr.quantity, 0),
      };
    });
    showToast(`Added ${qty}x ${product.title} to Cart`);
  };

  const filteredProducts = products.filter((p) => {
    const matchesCategory =
      activeCategory === 'All' ||
      p.category.toLowerCase() === activeCategory.toLowerCase() ||
      p.subCategory?.toLowerCase() === activeCategory.toLowerCase();
    const matchesSearch =
      p.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      p.category.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  return (
    <div className="page-container" style={{ maxWidth: '1240px' }}>
      {/* =========================================================================
          SCREEN 7: PRODUCT DETAIL PAGE (When a product is selected)
         ========================================================================= */}
      {selectedProduct ? (
        <div>
          {/* Back button */}
          <button
            type="button"
            onClick={() => setSelectedProduct(null)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.45rem',
              background: 'none',
              border: 'none',
              color: 'var(--color-forest)',
              fontSize: '0.9rem',
              fontWeight: 700,
              cursor: 'pointer',
              marginBottom: '1.75rem',
              padding: 0,
            }}
          >
            <ChevronLeft size={18} />
            <span>Back to Marketplace</span>
          </button>

          {/* Split Detail Layout matching Screen 7 */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
              gap: '3rem',
              marginBottom: '3rem',
            }}
          >
            {/* Left Column: Big Image + 4-Thumbnail Gallery */}
            <div>
              <div
                style={{
                  width: '100%',
                  aspectRatio: '1 / 1',
                  borderRadius: '20px',
                  overflow: 'hidden',
                  backgroundColor: '#ffffff',
                  border: '1px solid var(--color-card-border)',
                  boxShadow: 'var(--shadow-card)',
                  marginBottom: '1rem',
                }}
              >
                <SafeProductImage
                  src={selectedProduct.image}
                  alt={selectedProduct.title}
                  category={selectedProduct.category}
                  title={selectedProduct.title}
                />
              </div>

              {/* 4-Thumbnail strip */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.75rem' }}>
                {[1, 2, 3, 4].map((idx) => (
                  <div
                    key={idx}
                    style={{
                      aspectRatio: '1/1',
                      borderRadius: '12px',
                      overflow: 'hidden',
                      border: idx === 1 ? '2px solid var(--color-forest)' : '1px solid var(--color-card-border)',
                      backgroundColor: '#ffffff',
                      cursor: 'pointer',
                    }}
                  >
                    <SafeProductImage
                      src={selectedProduct.image}
                      alt="Thumbnail angle"
                      category={selectedProduct.category}
                      title={selectedProduct.title}
                      opacity={idx === 1 ? 1 : 0.6}
                    />
                  </div>
                ))}
              </div>
            </div>

            {/* Right Column: Title, Rating, Price, Description, Tags, Stepper, ADD TO CART */}
            <div>
              <h1
                style={{
                  fontSize: 'clamp(1.75rem, 3.5vw, 2.35rem)',
                  fontWeight: 900,
                  color: 'var(--color-forest)',
                  marginBottom: '0.5rem',
                  lineHeight: 1.2,
                }}
              >
                {selectedProduct.title}
              </h1>

              {/* Star Rating & Reviews */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '1.25rem' }}>
                <div style={{ display: 'flex', color: '#f59e0b' }}>
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} size={16} fill="#f59e0b" color="#f59e0b" />
                  ))}
                </div>
                <span style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                  {selectedProduct.rating}
                </span>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  ({selectedProduct.reviews} reviews)
                </span>
              </div>

              {/* Price */}
              <div style={{ fontSize: '2.25rem', fontWeight: 900, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
                ₹{selectedProduct.price}
              </div>

              {/* Description */}
              <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '1.5rem' }}>
                {selectedProduct.description}
              </p>

              {/* Tags */}
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '1.25rem' }}>
                {selectedProduct.tags.map((t) => (
                  <span
                    key={t}
                    style={{
                      backgroundColor: '#e8f5e9',
                      color: 'var(--color-forest)',
                      fontSize: '0.75rem',
                      fontWeight: 700,
                      padding: '0.35rem 0.85rem',
                      borderRadius: 'var(--radius-pill)',
                    }}
                  >
                    {t}
                  </span>
                ))}
              </div>

              {/* Suitability */}
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1.75rem', fontWeight: 600 }}>
                {selectedProduct.suitable}
              </div>

              {/* Quantity Selector & ADD TO CART (Screen 7) */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    border: '1px solid var(--color-card-border)',
                    borderRadius: 'var(--radius-pill)',
                    backgroundColor: '#ffffff',
                    padding: '0.25rem 0.5rem',
                  }}
                >
                  <button
                    type="button"
                    onClick={() => setDetailQuantity(Math.max(1, detailQuantity - 1))}
                    style={{ width: '32px', height: '32px', border: 'none', background: 'transparent', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-forest)' }}
                  >
                    <Minus size={14} />
                  </button>
                  <span style={{ minWidth: '32px', textAlign: 'center', fontWeight: 800, color: 'var(--color-forest)' }}>
                    {detailQuantity}
                  </span>
                  <button
                    type="button"
                    onClick={() => setDetailQuantity(detailQuantity + 1)}
                    style={{ width: '32px', height: '32px', border: 'none', background: 'transparent', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-forest)' }}
                  >
                    <Plus size={14} />
                  </button>
                </div>

                <button
                  type="button"
                  className="btn-agri-primary"
                  onClick={() => handleAddToCart(selectedProduct, detailQuantity)}
                  style={{ padding: '0.85rem 2.25rem' }}
                >
                  ADD TO CART
                </button>
              </div>
            </div>
          </div>

          {/* Bottom Tabs matching Screen 7 (Description, Benefits, How to Use, Reviews) */}
          <div
            className="agri-card"
            style={{ padding: '2rem' }}
          >
            <div style={{ display: 'flex', gap: '1rem', borderBottom: '1px solid var(--color-card-border)', paddingBottom: '0.85rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
              {['Description', 'Benefits', 'How to Use', 'Reviews'].map((tab) => (
                <button
                  key={tab}
                  type="button"
                  onClick={() => setActiveDetailTab(tab)}
                  style={{
                    background: 'transparent',
                    border: 'none',
                    fontSize: '0.95rem',
                    fontWeight: activeDetailTab === tab ? 800 : 600,
                    color: activeDetailTab === tab ? 'var(--color-forest)' : 'var(--text-muted)',
                    cursor: 'pointer',
                    padding: '0.35rem 0.75rem',
                    borderRadius: 'var(--radius-pill)',
                    backgroundColor: activeDetailTab === tab ? '#e8f5e9' : 'transparent',
                  }}
                >
                  {tab}
                </button>
              ))}
            </div>

            {/* Tab content */}
            {activeDetailTab === 'Description' && (
              <p style={{ fontSize: '0.925rem', color: 'var(--text-secondary)', lineHeight: 1.7 }}>
                {selectedProduct.description} This formulation is specifically tested under Indian agro-climatic conditions and complies with Central Insecticide Board & Registration Committee (CIBRC) standards.
              </p>
            )}

            {activeDetailTab === 'Benefits' && (
              <ul style={{ listStyle: 'disc', paddingLeft: '1.5rem', color: 'var(--text-secondary)', lineHeight: 1.8 }}>
                {selectedProduct.benefits?.map((b, i) => (
                  <li key={i}>{b}</li>
                ))}
              </ul>
            )}

            {activeDetailTab === 'How to Use' && (
              <p style={{ fontSize: '0.925rem', color: 'var(--text-secondary)', lineHeight: 1.7 }}>
                {selectedProduct.howToUse}
              </p>
            )}

            {activeDetailTab === 'Reviews' && (
              <div style={{ fontSize: '0.925rem', color: 'var(--text-secondary)' }}>
                ⭐ <strong>{selectedProduct.rating} / 5.0</strong> based on {selectedProduct.reviews} verified farmer reviews across Maharashtra.
              </div>
            )}
          </div>
        </div>
      ) : (
        /* =========================================================================
            SCREEN 6: AGRICULTURAL PRODUCTS CATALOG (Marketplace Grid)
           ========================================================================= */
        <div>
          {/* Header */}
          <div style={{ marginBottom: '2rem' }}>
            <h1 className="text-page-title" style={{ marginBottom: '0.35rem' }}>
              Agricultural Products
            </h1>
            <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)' }}>
              Find the best products for healthy and high-yield crops.
            </p>
          </div>

          {/* Search Bar + Cart Pill (Screen 6) */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: '1rem',
              marginBottom: '1.75rem',
              flexWrap: 'wrap',
            }}
          >
            {/* Search Input with Magnifier */}
            <div style={{ position: 'relative', flex: 1, maxWidth: '480px' }}>
              <Search
                size={18}
                color="var(--text-muted)"
                style={{ position: 'absolute', top: '50%', left: '16px', transform: 'translateY(-50%)' }}
              />
              <input
                type="text"
                placeholder="Search for products..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="agri-input"
                style={{ paddingLeft: '2.75rem', borderRadius: 'var(--radius-pill)' }}
              />
            </div>

            {/* Cart Pill with count (Screen 6) */}
            <button
              type="button"
              className="nav-cart-btn"
              onClick={() => setIsCartOpen(true)}
              style={{ backgroundColor: 'var(--color-forest)', color: '#ffffff', border: 'none' }}
            >
              <ShoppingBag size={16} />
              <span>Cart ({cartItemCount})</span>
            </button>
          </div>

          {/* Category Filter Pills (Screen 6) */}
          <div className="agri-tabs-row" style={{ marginBottom: '2.5rem' }}>
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                className={`agri-tab-pill ${activeCategory === cat ? 'active' : ''}`}
                onClick={() => setActiveCategory(cat)}
              >
                {cat}
              </button>
            ))}
          </div>

          {/* 4-Column Product Grid (Screen 6) */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
              gap: '1.75rem',
            }}
          >
            {filteredProducts.map((p) => {
              const isFav = favorites[p.id];
              return (
                <div
                  key={p.id}
                  onClick={() => {
                    setSelectedProduct(p);
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                  }}
                  className="agri-card"
                  style={{
                    padding: '1rem',
                    cursor: 'pointer',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                  }}
                >
                  {/* Image container with favorite heart */}
                  <div
                    style={{
                      position: 'relative',
                      width: '100%',
                      aspectRatio: '1 / 1',
                      borderRadius: '14px',
                      overflow: 'hidden',
                      backgroundColor: '#f8f9f3',
                      marginBottom: '1rem',
                    }}
                  >
                    <SafeProductImage
                      src={p.image}
                      alt={p.title}
                      category={p.category}
                      title={p.title}
                    />
                    <button
                      type="button"
                      onClick={(e) => toggleFavorite(p.id, e)}
                      style={{
                        position: 'absolute',
                        top: '8px',
                        right: '8px',
                        width: '32px',
                        height: '32px',
                        borderRadius: '50%',
                        backgroundColor: 'rgba(255, 255, 255, 0.9)',
                        border: 'none',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        cursor: 'pointer',
                        boxShadow: 'var(--shadow-sm)',
                      }}
                    >
                      <Heart
                        size={16}
                        fill={isFav ? '#ef4444' : 'none'}
                        color={isFav ? '#ef4444' : 'var(--color-forest)'}
                      />
                    </button>
                  </div>

                  {/* Product Metadata */}
                  <div>
                    <h3
                      style={{
                        fontSize: '0.95rem',
                        fontWeight: 800,
                        color: 'var(--color-forest)',
                        marginBottom: '0.25rem',
                        lineHeight: 1.3,
                        whiteSpace: 'nowrap',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                      }}
                    >
                      {p.title}
                    </h3>

                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                      {p.subCategory || p.category}
                    </div>

                    <div style={{ fontSize: '1.2rem', fontWeight: 900, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                      ₹{p.price}
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.78rem', color: '#92400e', marginBottom: '1rem' }}>
                      <Star size={13} fill="#92400e" color="#92400e" />
                      <span style={{ fontWeight: 700 }}>{p.rating}</span>
                      <span style={{ color: 'var(--text-muted)' }}>({p.reviews})</span>
                    </div>
                  </div>

                  {/* ADD TO CART Button */}
                  <button
                    type="button"
                    className="btn-agri-primary"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleAddToCart(p);
                    }}
                    style={{ width: '100%', padding: '0.65rem 1rem', fontSize: '0.78rem' }}
                  >
                    ADD TO CART
                  </button>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
