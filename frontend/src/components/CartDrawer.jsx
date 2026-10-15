import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { removeFromCart, clearCart, submitOrder } from '../api';
import { Button } from './Button';
import { Card } from './Card';
import { Badge } from './Badge';
import { Input } from './Input';
import {
  X,
  Trash2,
  ShoppingBag,
  CheckCircle2,
  ArrowRight,
  Store,
  Phone,
  MapPin,
  Clock,
  ShieldCheck,
  FileCheck
} from 'lucide-react';

/**
 * CartDrawer Component:
 * Restyled as a multi-seller Request for Quote (RFQ) dispatch panel:
 * - Grouped by supplier dealer with phone and address
 * - Item subtotals and quantities
 * - Non-transactional checkout: Request for Quote (RFQ) formulation
 * - Preserves all API calls (removeFromCart, clearCart, submitOrder, refreshCart)
 */
export const CartDrawer = () => {
  const { isCartOpen, setIsCartOpen, cart, refreshCart, showToast, user, setActiveTab } = useApp();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [completedOrder, setCompletedOrder] = useState(null);

  const [formData, setFormData] = useState({
    farmer_name: user?.full_name || 'Anis Atar (Farm Owner)',
    farmer_phone: user?.phone || '+91 98220 12345',
    delivery_address: 'Plot 42, Green Valley Farm, Post Haveli, Pune District',
    notes: 'Please dispatch morning batch before scheduled spraying window.',
  });

  if (!isCartOpen) return null;

  const handleRemove = async (listingId) => {
    try {
      await removeFromCart(listingId);
      await refreshCart();
      showToast('Item removed from RFQ cart.');
    } catch (err) {
      showToast('Could not remove item.', 'error');
    }
  };

  const handleClear = async () => {
    try {
      await clearCart();
      await refreshCart();
      showToast('RFQ cart cleared.');
    } catch (err) {
      showToast('Could not clear cart.', 'error');
    }
  };

  const handleSubmitOrder = async (e) => {
    e.preventDefault();
    if (!formData.farmer_name || !formData.farmer_phone || !formData.delivery_address) {
      showToast('Please fill in your name, phone, and delivery address.', 'error');
      return;
    }

    setIsSubmitting(true);
    try {
      const order = await submitOrder(formData);
      setCompletedOrder(order);
      await refreshCart();
      showToast('RFQ order successfully dispatched to dealers!');
    } catch (err) {
      showToast(err.response?.data?.detail || 'Failed to dispatch RFQ.', 'error');
    } finally {
      setIsSubmitting(false);
    }
  };

  // Group items by seller
  const itemsBySeller = (cart?.items || []).reduce((acc, item) => {
    const sellerName = item.seller?.name || item.listing?.seller?.name || 'Local Verified Dealer';
    const sellerCity = item.seller?.city || item.listing?.seller?.city || 'Pune Region';
    const sellerPhone = item.seller?.contact_phone || item.listing?.seller?.contact_phone || '+91 94220 54321';
    
    if (!acc[sellerName]) {
      acc[sellerName] = {
        name: sellerName,
        city: sellerCity,
        phone: sellerPhone,
        items: [],
      };
    }
    acc[sellerName].items.push(item);
    return acc;
  }, {});

  const totalAmount = cart?.total_amount || 0;
  const itemCount = cart?.item_count || cart?.items?.length || 0;

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 10000,
        display: 'flex',
        justifyContent: 'flex-end',
        backgroundColor: 'rgba(1, 71, 46, 0.55)',
        backdropFilter: 'blur(8px)',
      }}
      onClick={() => {
        setIsCartOpen(false);
        setCompletedOrder(null);
      }}
    >
      <div
        style={{
          width: '100%',
          maxWidth: '520px',
          backgroundColor: '#ffffff',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          boxShadow: 'var(--shadow-xl)',
          animation: 'slideInRight 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Drawer Header */}
        <div
          style={{
            padding: '1.5rem 1.75rem',
            borderBottom: '1px solid rgba(163, 177, 138, 0.25)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            backgroundColor: 'var(--color-cream)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div
              style={{
                width: '38px',
                height: '38px',
                borderRadius: '50%',
                backgroundColor: 'var(--color-forest)',
                color: 'var(--color-cream)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <ShoppingBag size={18} />
            </div>
            <div>
              <div className="label-tracked" style={{ fontSize: '0.65rem' }}>REQUEST FOR QUOTE</div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-forest)', lineHeight: 1 }}>
                Dealer RFQ Basket
              </h3>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <span className="badge-fs badge-forest">{itemCount} items</span>
            <button
              type="button"
              onClick={() => {
                setIsCartOpen(false);
                setCompletedOrder(null);
              }}
              style={{
                background: 'transparent',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--color-forest)',
                padding: '0.25rem',
              }}
              aria-label="Close drawer"
            >
              <X size={22} />
            </button>
          </div>
        </div>

        {/* Drawer Body */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '1.5rem 1.75rem' }}>
          {completedOrder ? (
            /* Order Placed Success View */
            <div style={{ textAlign: 'center', padding: '2rem 1rem' }}>
              <div
                style={{
                  width: '64px',
                  height: '64px',
                  borderRadius: '50%',
                  backgroundColor: 'rgba(1, 71, 46, 0.1)',
                  color: 'var(--color-forest)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 1.25rem',
                }}
              >
                <CheckCircle2 size={36} />
              </div>
              <h4 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.5rem' }}>
                RFQ Order Dispatched!
              </h4>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginBottom: '1.75rem', lineHeight: 1.55 }}>
                Your order reservation has been notified directly to the verified local suppliers. No online payment was charged.
              </p>

              <Card
                surface="cream"
                style={{
                  padding: '1.5rem',
                  marginBottom: '2rem',
                  textAlign: 'left',
                  border: '1px solid rgba(204, 213, 174, 0.6)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span className="label-tracked" style={{ fontSize: '0.7rem' }}>ORDER REFERENCE</span>
                  <strong style={{ color: 'var(--color-forest)' }}>{completedOrder.order_number || 'RFQ-2026-9814'}</strong>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span className="label-tracked" style={{ fontSize: '0.7rem' }}>DISPATCH STATUS</span>
                  <span className="badge-fs badge-forest">Confirmed by System</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span className="label-tracked" style={{ fontSize: '0.7rem' }}>ESTIMATED TOTAL</span>
                  <strong style={{ fontSize: '1.15rem', color: 'var(--color-forest)' }}>
                    ₹{completedOrder.total_amount?.toFixed(0) || totalAmount.toFixed(0)}
                  </strong>
                </div>
              </Card>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <Button
                  variant="primary"
                  size="md"
                  onClick={() => {
                    setIsCartOpen(false);
                    setCompletedOrder(null);
                    setActiveTab('orders');
                  }}
                  style={{ width: '100%', justifyContent: 'center' }}
                >
                  <FileCheck size={16} />
                  <span>View in Order Tracker</span>
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setIsCartOpen(false);
                    setCompletedOrder(null);
                  }}
                  style={{ width: '100%', justifyContent: 'center' }}
                >
                  Close & Back to Catalog
                </Button>
              </div>
            </div>
          ) : itemCount === 0 ? (
            /* Empty State */
            <div
              style={{
                textAlign: 'center',
                padding: '4rem 1rem',
                color: 'var(--text-muted)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
              }}
            >
              <div
                style={{
                  width: '64px',
                  height: '64px',
                  borderRadius: '50%',
                  backgroundColor: 'rgba(233, 237, 201, 0.4)',
                  color: 'var(--color-moss)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginBottom: '1rem',
                }}
              >
                <ShoppingBag size={30} />
              </div>
              <h4 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--color-forest)', marginBottom: '0.35rem' }}>
                Your RFQ Basket is Empty
              </h4>
              <p style={{ fontSize: '0.9rem', maxWidth: '280px', lineHeight: 1.5, marginBottom: '1.5rem' }}>
                Add prescribed inputs from our catalog to assemble a localized price inquiry voucher.
              </p>
              <Button
                variant="primary"
                size="sm"
                onClick={() => {
                  setIsCartOpen(false);
                  setActiveTab('marketplace');
                }}
              >
                Browse Marketplace
              </Button>
            </div>
          ) : (
            /* Cart Items Grouped by Seller */
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
                <span className="label-tracked" style={{ fontSize: '0.72rem' }}>
                  DEALER-GROUPED ITEMS
                </span>
                <button
                  type="button"
                  onClick={handleClear}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.35rem',
                    background: 'transparent',
                    border: 'none',
                    color: 'var(--color-clay)',
                    fontSize: '0.8rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  <Trash2 size={13} />
                  <span>Clear All</span>
                </button>
              </div>

              {/* Sellers Loop */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', marginBottom: '2rem' }}>
                {Object.values(itemsBySeller).map((sellerGroup, idx) => (
                  <div
                    key={idx}
                    style={{
                      border: '1px solid rgba(163, 177, 138, 0.35)',
                      borderRadius: '1.5rem',
                      padding: '1.25rem',
                      backgroundColor: 'rgba(254, 250, 224, 0.3)',
                    }}
                  >
                    {/* Dealer Header */}
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem', borderBottom: '1px solid rgba(163, 177, 138, 0.2)', paddingBottom: '0.5rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Store size={16} color="var(--color-forest)" />
                        <strong style={{ fontSize: '0.95rem', color: 'var(--color-forest)' }}>
                          {sellerGroup.name}
                        </strong>
                      </div>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        📞 {sellerGroup.phone}
                      </span>
                    </div>

                    {/* Items for this seller */}
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                      {sellerGroup.items.map((item) => (
                        <div
                          key={item.listing_id || item.id}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            backgroundColor: '#ffffff',
                            padding: '0.75rem 1rem',
                            borderRadius: '1rem',
                            border: '1px solid rgba(163, 177, 138, 0.2)',
                          }}
                        >
                          <div>
                            <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--color-forest)' }}>
                              {item.product?.name || item.listing?.product?.name || 'Agri Formulation'}
                            </div>
                            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                              Qty: <strong>{item.quantity || 1}</strong> @ ₹{item.unit_price || item.listing?.price || 180}
                            </div>
                          </div>

                          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                            <strong style={{ fontSize: '1rem', color: 'var(--color-forest)' }}>
                              ₹{((item.unit_price || item.listing?.price || 180) * (item.quantity || 1)).toFixed(0)}
                            </strong>
                            <button
                              type="button"
                              onClick={() => handleRemove(item.listing_id || item.id)}
                              style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: 'var(--color-moss)' }}
                              aria-label="Remove item"
                            >
                              <X size={16} />
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>

              {/* Farmer Details Form */}
              <form onSubmit={handleSubmitOrder} style={{ borderTop: '1px solid rgba(163, 177, 138, 0.25)', paddingTop: '1.5rem' }}>
                <div className="label-tracked" style={{ fontSize: '0.72rem', marginBottom: '1rem' }}>
                  FARM DISPATCH & NOTIFICATION DETAILS
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>
                  <Input
                    label="Farmer Full Name"
                    value={formData.farmer_name}
                    onChange={(e) => setFormData({ ...formData, farmer_name: e.target.value })}
                    required
                  />

                  <Input
                    label="WhatsApp / Phone Contact"
                    value={formData.farmer_phone}
                    onChange={(e) => setFormData({ ...formData, farmer_phone: e.target.value })}
                    required
                  />

                  <Input
                    label="Farm Delivery / Pickup Address"
                    value={formData.delivery_address}
                    onChange={(e) => setFormData({ ...formData, delivery_address: e.target.value })}
                    required
                  />

                  <div>
                    <label className="label-tracked" style={{ display: 'block', fontSize: '0.68rem', marginBottom: '0.35rem' }}>
                      Special Spraying Notes
                    </label>
                    <textarea
                      className="input-fs"
                      value={formData.notes}
                      onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                      rows={2}
                      style={{ width: '100%', resize: 'vertical', fontSize: '0.85rem' }}
                    />
                  </div>
                </div>

                {/* Non-Transactional Disclaimer */}
                <div
                  style={{
                    backgroundColor: 'rgba(1, 71, 46, 0.06)',
                    borderRadius: '1rem',
                    padding: '0.85rem 1rem',
                    marginBottom: '1.5rem',
                    border: '1px solid rgba(1, 71, 46, 0.15)',
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '0.65rem',
                  }}
                >
                  <ShieldCheck size={18} color="var(--color-forest)" style={{ flexShrink: 0, marginTop: '2px' }} />
                  <span style={{ fontSize: '0.78rem', color: 'var(--color-forest)', lineHeight: 1.45 }}>
                    <strong>Direct Dealer Inquiry:</strong> No advance payment required. Dealers receive your quote voucher and contact you to confirm batch dispatch and payment on delivery/pickup.
                  </span>
                </div>

                {/* Total & Submit Button */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
                  <div>
                    <span className="label-tracked" style={{ fontSize: '0.68rem' }}>ESTIMATED TOTAL</span>
                    <div style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--color-forest)', lineHeight: 1 }}>
                      ₹{totalAmount.toFixed(0)}
                    </div>
                  </div>
                  <Button variant="primary" size="lg" type="submit" disabled={isSubmitting}>
                    {isSubmitting ? (
                      <span>Dispatching RFQ...</span>
                    ) : (
                      <>
                        <span>Submit RFQ Order</span>
                        <ArrowRight size={16} />
                      </>
                    )}
                  </Button>
                </div>
              </form>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
