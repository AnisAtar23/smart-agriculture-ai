import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { Card } from '../components/Card';
import { Button } from '../components/Button';
import { Badge } from '../components/Badge';
import { Input } from '../components/Input';
import { Reveal } from '../components/Reveal';
import { fetchOrderByNumber } from '../api';
import {
  FileCheck,
  Search,
  CheckCircle2,
  Clock,
  Truck,
  Store,
  Phone,
  MapPin,
  ArrowRight,
  RefreshCw,
  PackageCheck,
  ShoppingBag,
  ExternalLink
} from 'lucide-react';

/**
 * OrdersPage (/orders)
 * Request for Quote (RFQ) tracking timeline:
 * - Order reference number lookup
 * - Multi-stage status progression stepper: Pending -> Confirmed -> Dispatched -> Fulfilled
 * - Supplier dealer contacts for offline phone coordination
 * - Product formulation breakdown and total estimate
 */
export const OrdersPage = () => {
  const { setActiveTab, showToast } = useApp();
  const [searchOrderNumber, setSearchOrderNumber] = useState('');
  const [searchedOrder, setSearchedOrder] = useState(null);
  const [searching, setSearching] = useState(false);

  // Demo active and past RFQs
  const [orders, setOrders] = useState([
    {
      order_number: 'RFQ-2026-9814',
      created_at: 'Today, 10:45 AM',
      status: 'Confirmed by Dealer',
      step: 2,
      total_amount: 1450,
      seller: {
        name: 'Kisan Agro Kendra',
        city: 'Haveli, Pune District',
        phone: '+91 94220 54321',
        license: 'AGRI-MH-PUN-40912',
      },
      items: [
        {
          name: 'Trichoderma harzianum Formulation (Bio-fungicide)',
          active: 'Th-2 Strain (1% W.P.)',
          quantity: 4,
          unit_price: 180,
          unit: '1 kg pack',
        },
        {
          name: 'Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)',
          active: 'Azadirachtin (10,000 ppm)',
          quantity: 2,
          unit_price: 365,
          unit: '1 Liter bottle',
        },
      ],
      delivery_address: 'Plot 42, Green Valley Farm, Post Haveli, Pune District',
      notes: 'Morning batch requested before pesticide spray window.',
    },
    {
      order_number: 'RFQ-2026-9752',
      created_at: 'Yesterday, 04:15 PM',
      status: 'Fulfilled & Picked Up',
      step: 4,
      total_amount: 880,
      seller: {
        name: 'Sahyadri Krishi Seva',
        city: 'Baramati Agro Belt',
        phone: '+91 98221 87654',
        license: 'AGRI-MH-BAR-11823',
      },
      items: [
        {
          name: 'Copper Oxychloride 50% WP (Fixed Copper)',
          active: 'Metallic Copper (50%)',
          quantity: 2,
          unit_price: 440,
          unit: '500g box',
        },
      ],
      delivery_address: 'Baramati Green Cluster Plot 18',
      notes: 'Immediate application for Late Blight suppression.',
    },
  ]);

  const steps = [
    { num: 1, label: 'RFQ Submitted', desc: 'Dispatched to dealer' },
    { num: 2, label: 'Confirmed by Dealer', desc: 'Batch reserved in store' },
    { num: 3, label: 'Out for Dispatch', desc: 'Transit or ready for pickup' },
    { num: 4, label: 'Fulfilled & Applied', desc: 'Completed on farm' },
  ];

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchOrderNumber.trim()) return;

    setSearching(true);
    try {
      const data = await fetchOrderByNumber(searchOrderNumber.trim());
      setSearchedOrder(data);
      showToast(`Found record for ${searchOrderNumber}`);
    } catch (err) {
      showToast('Order not found on server. Showing local demo records.', 'warning');
    } finally {
      setSearching(false);
    }
  };

  return (
    <div className="page-container">
      {/* 1. Header Banner */}
      <Reveal>
        <div style={{ marginBottom: '3rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
            <span className="badge-fs badge-forest">Order Management</span>
            <span className="label-tracked">DEALER DISPATCH TRACKING</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1.5rem' }}>
            <div>
              <h1 className="text-page-title" style={{ marginBottom: '0.75rem' }}>
                RFQ Order Tracker
              </h1>
              <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: '820px', lineHeight: 1.6 }}>
                Track the reservation, packaging, and fulfillment status of your Request for Quote (RFQ) batches across verified local agricultural dealers.
              </p>
            </div>

            <Button variant="secondary" size="md" onClick={() => setActiveTab('marketplace')}>
              <ShoppingBag size={16} />
              <span>Catalog & New Quote</span>
            </Button>
          </div>
        </div>
      </Reveal>

      {/* 2. Order Lookup Bar */}
      <Reveal delay={0.05}>
        <Card
          surface="white"
          style={{
            padding: '1.5rem 2rem',
            marginBottom: '3rem',
            border: '1px solid rgba(163, 177, 138, 0.3)',
          }}
        >
          <form onSubmit={handleSearch} style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
            <div style={{ flex: 1, minWidth: '280px', position: 'relative' }}>
              <Input
                type="text"
                placeholder="Lookup Order Reference (e.g. RFQ-2026-9814)..."
                value={searchOrderNumber}
                onChange={(e) => setSearchOrderNumber(e.target.value)}
                style={{ paddingLeft: '2.5rem' }}
              />
              <Search
                size={18}
                color="var(--color-moss)"
                style={{
                  position: 'absolute',
                  left: '1rem',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  pointerEvents: 'none',
                }}
              />
            </div>
            <Button variant="primary" size="md" type="submit" disabled={searching}>
              {searching ? 'Looking up...' : 'Track RFQ Voucher'}
            </Button>
          </form>
        </Card>
      </Reveal>

      {/* 3. Orders List with Status Steppers */}
      <section style={{ marginBottom: '5rem' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2.5rem' }}>
          {orders.map((order) => (
            <Card
              key={order.order_number}
              surface="white"
              style={{
                padding: 'clamp(1.75rem, 4vw, 2.75rem)',
                border: '1px solid rgba(163, 177, 138, 0.3)',
              }}
            >
              {/* Card Header */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '1rem',
                  borderBottom: '1px solid rgba(163, 177, 138, 0.25)',
                  paddingBottom: '1.25rem',
                  marginBottom: '1.75rem',
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.25rem' }}>
                    <span className="badge-fs badge-forest">{order.order_number}</span>
                    <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>{order.created_at}</span>
                  </div>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                    Fulfillment with {order.seller.name}
                  </h3>
                </div>

                <div style={{ textAlign: 'right' }}>
                  <span className="label-tracked" style={{ fontSize: '0.68rem', display: 'block', marginBottom: '0.2rem' }}>
                    ESTIMATED QUOTE
                  </span>
                  <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--color-forest)', lineHeight: 1 }}>
                    ₹{order.total_amount}
                  </div>
                </div>
              </div>

              {/* Status Progression Stepper */}
              <div style={{ marginBottom: '2.25rem' }}>
                <div
                  style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
                    gap: '1rem',
                  }}
                >
                  {steps.map((s) => {
                    const isCompleted = order.step >= s.num;
                    const isCurrent = order.step === s.num;

                    return (
                      <div
                        key={s.num}
                        style={{
                          backgroundColor: isCurrent
                            ? 'var(--color-forest)'
                            : isCompleted
                            ? 'rgba(233, 237, 201, 0.5)'
                            : 'rgba(0, 0, 0, 0.03)',
                          color: isCurrent ? 'var(--color-cream)' : 'var(--color-forest)',
                          borderRadius: '1.25rem',
                          padding: '1rem',
                          border: isCurrent
                            ? '1px solid var(--color-forest)'
                            : '1px solid rgba(163, 177, 138, 0.25)',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.35rem' }}>
                          {isCompleted ? (
                            <CheckCircle2 size={16} color={isCurrent ? 'var(--color-sage)' : 'var(--color-forest)'} />
                          ) : (
                            <Clock size={16} color="var(--text-muted)" />
                          )}
                          <span style={{ fontSize: '0.75rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.08em' }}>
                            Step 0{s.num}
                          </span>
                        </div>
                        <div style={{ fontSize: '0.9rem', fontWeight: 700, lineHeight: 1.25, marginBottom: '0.2rem' }}>
                          {s.label}
                        </div>
                        <div style={{ fontSize: '0.72rem', opacity: isCurrent ? 0.85 : 0.7 }}>
                          {s.desc}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Items & Supplier Contact Details Grid */}
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                  gap: '1.5rem',
                  backgroundColor: 'rgba(254, 250, 224, 0.45)',
                  padding: '1.5rem',
                  borderRadius: '1.5rem',
                  border: '1px solid rgba(204, 213, 174, 0.5)',
                }}
              >
                {/* Items List */}
                <div>
                  <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.75rem', color: 'var(--color-forest)' }}>
                    RESERVED AGRI FORMULATIONS
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                    {order.items.map((item, idx) => (
                      <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem' }}>
                        <div>
                          <strong style={{ color: 'var(--color-forest)' }}>{item.name}</strong>
                          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{item.quantity}x @ ₹{item.unit_price} / {item.unit}</div>
                        </div>
                        <strong style={{ color: 'var(--color-forest)' }}>₹{item.quantity * item.unit_price}</strong>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Dealer Dispatch Details */}
                <div>
                  <div className="label-tracked" style={{ fontSize: '0.68rem', marginBottom: '0.75rem', color: 'var(--color-forest)' }}>
                    FULFILLING DEALER CONTACT
                  </div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--color-forest)', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                    <div style={{ fontWeight: 700 }}>{order.seller.name}</div>
                    <div style={{ color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                      <MapPin size={14} />
                      <span>{order.seller.city}</span>
                    </div>
                    <div style={{ color: 'var(--color-forest)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                      <Phone size={14} />
                      <span>Direct: {order.seller.phone}</span>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
};
