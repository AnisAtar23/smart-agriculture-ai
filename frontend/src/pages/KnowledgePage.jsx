import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  Search,
  BookOpen,
  ChevronLeft,
  Calendar,
  Clock,
  ArrowRight,
  Leaf,
  CheckCircle2,
  Sparkles
} from 'lucide-react';

/**
 * Screen 8: Knowledge Hub Page (/knowledge)
 * Screen 9: Knowledge Detail Page (/knowledge/:id)
 * Matches reference mockup:
 * - Title: Agricultural Knowledge Hub
 * - Subtitle: Learn from expert articles, guides and latest research.
 * - Search bar + Category pills: All, Crop Diseases, Farming Tips, Organic Farming, Market Trends
 * - 4-card grid (2x2) with photo, crop pill, title, date & read time
 * - Detail View (Screen 9): Back button, large title & hero photo, 3-column layout
 *   (Table of Contents on left, clinical article in middle, Related Articles on right).
 */
export const KnowledgePage = () => {
  const { setActiveTab } = useApp();

  const [activeCategory, setActiveCategory] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedArticle, setSelectedArticle] = useState(null);

  const categories = ['All', 'Crop Diseases', 'Farming Tips', 'Organic Farming', 'Market Trends'];

  const articles = [
    {
      id: 1,
      title: 'Common Tomato Diseases and Their Solutions',
      crop: 'Tomato',
      category: 'Crop Diseases',
      date: 'Oct 12, 2026',
      readTime: '5 min read',
      image: 'https://images.unsplash.com/photo-1592841200221-a6898f307baa?auto=format&fit=crop&w=600&q=80',
      intro: 'Early blight is one of the most common fungal diseases in tomato crops. It is caused by Alternaria solani and can significantly reduce yield if not managed properly.',
      symptoms: [
        'Earliest symptoms appear as small, brownish-black flecks on lowest senescing leaves.',
        'Spots enlarge up to 15mm with characteristic concentric rings creating a "target-board" bullseye pattern.',
        'Tissue surrounding lesions turns chlorotic yellow, leading to premature leaf drop and sunscald of exposed fruit.',
      ],
      causes: 'Alternaria solani thrives under warm temperatures (24°C–29°C) combined with high relative humidity (>85% RH) and persistent continuous leaf wetness from rain or heavy dew.',
      management: 'Integrated disease management combines field hygiene, canopy aeration, biological seed treatment, and timely preventative sprays.',
    },
    {
      id: 2,
      title: 'Early Blight in Potato: Identification and Control',
      crop: 'Potato',
      category: 'Crop Diseases',
      date: 'Oct 10, 2026',
      readTime: '7 min read',
      image: 'https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=600&q=80',
      intro: 'Potato Early Blight targets tuber yield by destroying photosynthetic leaf area. Timely identification of dark necrotic concentric rings prevents foliar desiccation.',
      symptoms: [
        'Circular to angular dark brown necrotic lesions on mature foliage.',
        'Lesions coalesce causing severe blight of foliage and premature vine death.',
        'Infected potato tubers show dark, sunken, irregular circular lesions with dry rot below.',
      ],
      causes: 'Favored by alternating dry and moist weather conditions when vines are stressed by heavy tuber bulking.',
      management: 'Apply certified disease-free seed tubers, practice 3-year crop rotation, and spray bio-fungicide formulations.',
    },
    {
      id: 3,
      title: 'Rice Cultivation Best Practices',
      crop: 'Rice',
      category: 'Farming Tips',
      date: 'Oct 08, 2026',
      readTime: '5 min read',
      image: 'https://images.unsplash.com/photo-1536657464919-892534f60d6e?auto=format&fit=crop&w=600&q=80',
      intro: 'Optimizing nursery management, laser land leveling, and System of Rice Intensification (SRI) to maximize paddy tiller formation while cutting water consumption by 30%.',
      symptoms: [
        'Uneven seedling emergence due to improper puddling.',
        'Iron and zinc micronutrient deficiencies in calcareous soils.',
        'Bacterial leaf streak incidence during humid monsoon conditions.',
      ],
      causes: 'Excessive continuous flooding promotes anaerobic root rot; proper intermittent wetting and drying prevents root suffocation.',
      management: 'Adopt alternate wetting and drying (AWD) irrigation and incorporate organic compost before transplanting.',
    },
    {
      id: 4,
      title: 'Organic Farming Guide for Beginners',
      crop: 'Farming Tips',
      category: 'Organic Farming',
      date: 'Sep 28, 2026',
      readTime: '8 min read',
      image: 'https://images.unsplash.com/photo-1622383563227-04401ab4e5ea?auto=format&fit=crop&w=600&q=80',
      intro: 'A step-by-step handbook on transitioning conventional agricultural acreage into certified regenerative organic farms using Jeevamrutha, bio-antagonists, and green manuring.',
      symptoms: [
        'Initial nutrient transition slump during the first 12 months.',
        'Surge in weed pressure without synthetic herbicides.',
        'Need for beneficial predator insect habitats.',
      ],
      causes: 'Soil microbiome depletion caused by decades of synthetic fertilizers; rebuilding humus requires 2 to 3 cropping cycles.',
      management: 'Plant leguminous cover crops (sunn hemp, dhaincha) and inoculate soil with Trichoderma and Rhizobium bio-cultures.',
    },
    {
      id: 5,
      title: 'ICAR Package of Practices: Organic Bio-Formulations',
      crop: 'Organic Care',
      category: 'Organic Farming',
      date: 'Oct 15, 2026',
      readTime: '6 min read',
      image: 'https://images.unsplash.com/photo-1574943320219-553eb213f72d?auto=format&fit=crop&w=600&q=80',
      intro: 'Official ICAR Package of Practices (PoP) for organic vegetable production. Learn precise preparations for Jeevamrut (200 L/acre), Neem Seed Kernel Extract (NSKE 5%), Trichoderma viride, and Panchagavya.',
      symptoms: [
        'Soil biological exhaustion and lack of active humus micro-flora.',
        'Early sucking pest outbreaks (thrips, aphids, whiteflies) on tender foliage.',
        'Damping-off and Fusarium seedling collar rot in nurseries.',
      ],
      causes: 'Lack of beneficial mycorrhizae and predator insects. Excessive nitrogenous fertilizer makes tender foliage succulent and attractive to sucking pests.',
      management: 'Apply 200 L/acre fermented Jeevamrut with drip irrigation every 15 days. Spray NSKE 5% at dusk for sucking pests, and apply Trichoderma viride (1% WP @ 5g/L) for fungal control.',
    },
    {
      id: 6,
      title: 'Bharat GAP Standards: Export Quality & Residue Safety',
      crop: 'GAP Standards',
      category: 'Farming Tips',
      date: 'Oct 18, 2026',
      readTime: '9 min read',
      image: 'https://images.unsplash.com/photo-1500937386664-56d1dfef3854?auto=format&fit=crop&w=600&q=80',
      intro: 'National Horticulture Board (NHB) Good Agricultural Practices guidelines. Master Pre-Harvest Intervals (PHI), water heavy-metal testing, and certified digital spray logs to access export market premiums.',
      symptoms: [
        'Consignment rejections at APMC export terminals due to MRL (Maximum Residue Limit) violations.',
        'Groundwater contamination with heavy metals and coliforms.',
        'Post-harvest fruit fungal rotting in cold storage transit.',
      ],
      causes: 'Spraying synthetic systemic fungicides too close to harvest date and using untested open drain water for crop irrigation.',
      management: 'Strictly follow 7 to 14-day Pre-Harvest Intervals (PHI) before picking. Maintain certified pesticide purchase and spray logs. Switch to closed drip systems for vegetable clusters.',
    },
  ];

  const filteredArticles = articles.filter((a) => {
    const matchesCategory =
      activeCategory === 'All' ||
      a.category.toLowerCase() === activeCategory.toLowerCase();
    const matchesSearch =
      a.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      a.crop.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  return (
    <div className="page-container" style={{ maxWidth: '1240px' }}>
      {/* =========================================================================
          SCREEN 9: KNOWLEDGE DETAIL PAGE (When an article is selected)
         ========================================================================= */}
      {selectedArticle ? (
        <div>
          {/* Back button */}
          <button
            type="button"
            onClick={() => setSelectedArticle(null)}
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
            <span>Back to Knowledge</span>
          </button>

          {/* Article Header & Hero Visual matching Screen 9 */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'minmax(320px, 1.8fr) minmax(260px, 1fr)',
              gap: '2.5rem',
              alignItems: 'center',
              marginBottom: '3rem',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.85rem' }}>
                <span
                  style={{
                    backgroundColor: '#e8f5e9',
                    color: 'var(--color-forest)',
                    fontSize: '0.75rem',
                    fontWeight: 800,
                    padding: '0.25rem 0.75rem',
                    borderRadius: 'var(--radius-pill)',
                  }}
                >
                  {selectedArticle.crop}
                </span>
                <span style={{ fontSize: '0.825rem', color: 'var(--text-muted)' }}>
                  {selectedArticle.date} · {selectedArticle.readTime}
                </span>
              </div>

              <h1
                style={{
                  fontSize: 'clamp(1.85rem, 4vw, 2.75rem)',
                  fontWeight: 900,
                  color: 'var(--color-forest)',
                  lineHeight: 1.2,
                }}
              >
                {selectedArticle.title}
              </h1>
            </div>

            <div
              style={{
                width: '100%',
                aspectRatio: '16 / 10',
                borderRadius: '20px',
                overflow: 'hidden',
                boxShadow: 'var(--shadow-card)',
                border: '1px solid var(--color-card-border)',
              }}
            >
              <img
                src={selectedArticle.image}
                alt={selectedArticle.title}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              />
            </div>
          </div>

          {/* 3-Column Content Layout matching Screen 9 */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '220px minmax(340px, 1fr) 260px',
              gap: '2.5rem',
              alignItems: 'start',
            }}
          >
            {/* Column 1: Table of Contents */}
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '16px',
                border: '1px solid var(--color-card-border)',
                padding: '1.25rem',
                position: 'sticky',
                top: '5.5rem',
              }}
            >
              <div style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1rem', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                Table of Contents
              </div>
              <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.65rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                {['1. Introduction', '2. Symptoms', '3. Causes', '4. Management', '5. Organic Solutions', '6. Chemical Solutions', '7. Prevention', '8. References'].map((item, i) => (
                  <li
                    key={i}
                    style={{
                      cursor: 'pointer',
                      fontWeight: i === 0 ? 800 : 500,
                      color: i === 0 ? 'var(--color-forest)' : 'var(--text-secondary)',
                    }}
                  >
                    {item}
                  </li>
                ))}
              </ul>
            </div>

            {/* Column 2: Main Article Body */}
            <div
              style={{
                backgroundColor: '#ffffff',
                borderRadius: '20px',
                border: '1px solid var(--color-card-border)',
                padding: '2.25rem',
                boxShadow: 'var(--shadow-card)',
              }}
            >
              {/* Introduction */}
              <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.75rem' }}>
                1. Introduction
              </h3>
              <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', lineHeight: 1.7, marginBottom: '2rem' }}>
                {selectedArticle.intro}
              </p>

              {/* Symptoms */}
              <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.75rem' }}>
                2. Clinical Symptoms
              </h3>
              <ul style={{ listStyle: 'disc', paddingLeft: '1.25rem', color: 'var(--text-secondary)', lineHeight: 1.8, marginBottom: '2rem' }}>
                {selectedArticle.symptoms.map((s, idx) => (
                  <li key={idx} style={{ marginBottom: '0.5rem' }}>
                    {s}
                  </li>
                ))}
              </ul>

              {/* Causes */}
              <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.75rem' }}>
                3. Microclimatic Triggers & Causes
              </h3>
              <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', lineHeight: 1.7, marginBottom: '2rem' }}>
                {selectedArticle.causes}
              </p>

              {/* Management */}
              <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.75rem' }}>
                4. Integrated Crop Management
              </h3>
              <p style={{ fontSize: '0.95rem', color: 'var(--text-secondary)', lineHeight: 1.7 }}>
                {selectedArticle.management}
              </p>
            </div>

            {/* Column 3: Related Articles */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div style={{ fontSize: '0.9rem', fontWeight: 800, color: 'var(--color-forest)', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                Related Articles
              </div>

              {articles.filter((a) => a.id !== selectedArticle.id).slice(0, 3).map((ra) => (
                <div
                  key={ra.id}
                  onClick={() => {
                    setSelectedArticle(ra);
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                  }}
                  style={{
                    backgroundColor: '#ffffff',
                    borderRadius: '14px',
                    border: '1px solid var(--color-card-border)',
                    padding: '0.85rem',
                    display: 'flex',
                    gap: '0.75rem',
                    cursor: 'pointer',
                    transition: 'all 0.2s',
                  }}
                  onMouseEnter={(e) => (e.currentTarget.style.borderColor = 'var(--color-forest)')}
                  onMouseLeave={(e) => (e.currentTarget.style.borderColor = 'var(--color-card-border)')}
                >
                  <div style={{ width: '60px', height: '60px', borderRadius: '10px', overflow: 'hidden', flexShrink: 0 }}>
                    <img src={ra.image} alt={ra.title} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  </div>
                  <div>
                    <h5 style={{ fontSize: '0.8rem', fontWeight: 800, color: 'var(--color-forest)', lineHeight: 1.3, marginBottom: '0.2rem' }}>
                      {ra.title}
                    </h5>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                      {ra.readTime}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : (
        /* =========================================================================
            SCREEN 8: KNOWLEDGE HUB (4-Card 2x2 Grid with Filter Pills)
           ========================================================================= */
        <div>
          {/* Header */}
          <div style={{ marginBottom: '2rem' }}>
            <h1 className="text-page-title" style={{ marginBottom: '0.35rem' }}>
              Agricultural Knowledge Hub
            </h1>
            <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)' }}>
              Learn from expert articles, guides and latest research.
            </p>
          </div>

          {/* Search Bar matching Screen 8 */}
          <div style={{ position: 'relative', maxWidth: '440px', marginBottom: '1.75rem' }}>
            <Search
              size={18}
              color="var(--text-muted)"
              style={{ position: 'absolute', top: '50%', left: '16px', transform: 'translateY(-50%)' }}
            />
            <input
              type="text"
              placeholder="Search articles..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="agri-input"
              style={{ paddingLeft: '2.75rem', borderRadius: 'var(--radius-pill)' }}
            />
          </div>

          {/* Filter Pills matching Screen 8 */}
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

          {/* 4-Card 2x2 Article Grid matching Screen 8 */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
              gap: '2rem',
            }}
          >
            {filteredArticles.map((art) => (
              <div
                key={art.id}
                onClick={() => {
                  setSelectedArticle(art);
                  window.scrollTo({ top: 0, behavior: 'smooth' });
                }}
                className="agri-card"
                style={{
                  padding: 0,
                  cursor: 'pointer',
                  display: 'flex',
                  flexDirection: 'column',
                }}
              >
                {/* Image on top */}
                <div
                  style={{
                    width: '100%',
                    aspectRatio: '16 / 9',
                    overflow: 'hidden',
                    position: 'relative',
                  }}
                >
                  <img
                    src={art.image}
                    alt={art.title}
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                  />
                  {/* Crop Tag Pill */}
                  <div
                    style={{
                      position: 'absolute',
                      top: '12px',
                      left: '12px',
                      backgroundColor: 'rgba(255, 255, 255, 0.92)',
                      color: 'var(--color-forest)',
                      fontSize: '0.72rem',
                      fontWeight: 800,
                      padding: '0.25rem 0.75rem',
                      borderRadius: 'var(--radius-pill)',
                    }}
                  >
                    {art.crop}
                  </div>
                </div>

                {/* Article Info */}
                <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', flex: 1 }}>
                  <h3
                    style={{
                      fontSize: '1.15rem',
                      fontWeight: 800,
                      color: 'var(--color-forest)',
                      lineHeight: 1.35,
                      marginBottom: '1rem',
                    }}
                  >
                    {art.title}
                  </h3>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                    <span>{art.date}</span>
                    <span>·</span>
                    <span>{art.readTime}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
