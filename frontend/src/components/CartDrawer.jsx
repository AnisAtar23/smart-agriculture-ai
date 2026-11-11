import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  X,
  Trash2,
  ShoppingBag,
  Minus,
  Plus,
  CheckCircle2,
  ArrowRight,
  ShieldCheck
} from 'lucide-react';

/**
 * Screen 12: Cart / Checkout Page (/cart)
 * Matches reference mockup:
 * - Title: Your Cart
 * - Item list: Image, Title, Volume, Price, Stepper [- 1 +], Trash remove button
 * - Order Summary card: Subtotal, Shipping (Free), Total, and PROCEED TO CHECKOUT button
 */
export const CartDrawer = () => {
  const { isCartOpen, setIsCartOpen, cart, setCart, showToast, setActiveTab } = useApp();
  const [checkoutDone, setCheckoutDone] = useState(false);

  if (!isCartOpen) return null;

  const items = cart?.items || [];
  const subtotal = items.reduce((sum, item) => sum + (item.price || 0) * (item.quantity || 1), 0);

  const handleUpdateQty = (productId, delta) => {
    setCart((prev) => {
      const updated = prev.items
        .map((item) => {
          if (item.product_id === productId) {
            const nextQty = item.quantity + delta;
            return nextQty > 0 ? { ...item, quantity: nextQty } : null;
          }
          return item;
        })
        .filter(Boolean);

      return {
        ...prev,
        items: updated,
        item_count: updated.reduce((acc, curr) => acc + curr.quantity, 0),
        total_amount: updated.reduce((acc, curr) => acc + curr.price * curr.quantity, 0),
      };
    });
  };

  const handleRemoveItem = (productId) => {
    setCart((prev) => {
      const updated = prev.items.filter((item) => item.product_id !== productId);
      return {
        ...prev,
        items: updated,
        item_count: updated.reduce((acc, curr) => acc + curr.quantity, 0),
        total_amount: updated.reduce((acc, curr) => acc + curr.price * curr.quantity, 0),
      };
    });
    showToast('Item removed from cart.');
  };

  const handleCheckout = () => {
    setCheckoutDone(true);
    setTimeout(() => {
      setCart({ items: [], total_amount: 0, item_count: 0 });
      showToast('Your order request is saved. A local shop will contact you soon.');
    }, 1200);
  };

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(13, 56, 35, 0.45)',
        backdropFilter: 'blur(8px)',
        zIndex: 1200,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '1.5rem',
      }}
      onClick={() => setIsCartOpen(false)}
    >
      <div
        style={{
          backgroundColor: '#ffffff',
          borderRadius: '24px',
          maxWidth: '580px',
          width: '100%',
          maxHeight: '90vh',
          display: 'flex',
          flexDirection: 'column',
          boxShadow: 'var(--shadow-deep)',
          border: '1px solid var(--color-card-border)',
          overflow: 'hidden',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div
          style={{
            padding: '1.25rem 1.75rem',
            borderBottom: '1px solid var(--color-card-border)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            backgroundColor: '#f8f9f3',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <ShoppingBag size={20} color="var(--color-forest)" />
            <h2 style={{ fontSize: '1.35rem', fontWeight: 900, color: 'var(--color-forest)', margin: 0 }}>
              Your Cart
            </h2>
          </div>

          <button
            type="button"
            onClick={() => setIsCartOpen(false)}
            style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Body matching Screen 12 */}
        <div style={{ padding: '1.75rem', overflowY: 'auto', flex: 1 }}>
          {checkoutDone ? (
            <div style={{ textAlign: 'center', padding: '2rem 1rem' }}>
              <div
                style={{
                  width: '64px',
                  height: '64px',
                  borderRadius: '50%',
                  backgroundColor: '#e8f5e9',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 1.25rem',
                }}
              >
                <CheckCircle2 size={36} color="var(--color-accent-green)" />
              </div>
              <h3 style={{ fontSize: '1.35rem', fontWeight: 900, color: 'var(--color-forest)', marginBottom: '0.45rem' }}>
                Order Placed Successfully!
              </h3>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '1.75rem' }}>
                Your request has been routed to licensed agricultural input dealers in your district.
              </p>
              <button
                type="button"
                className="btn-agri-primary"
                onClick={() => {
                  setCheckoutDone(false);
                  setIsCartOpen(false);
                }}
              >
                CONTINUE FARMING
              </button>
            </div>
          ) : items.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '3rem 1rem' }}>
              <ShoppingBag size={48} color="var(--color-card-border)" style={{ marginBottom: '1rem' }} />
              <h4 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.45rem' }}>
                Your cart is empty
              </h4>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }}>
                Explore authentic organic inputs, bio-fungicides, and tools.
              </p>
              <button
                type="button"
                className="btn-agri-primary btn-agri-sm"
                onClick={() => {
                  setIsCartOpen(false);
                  setActiveTab('marketplace');
                }}
              >
                BROWSE MARKETPLACE
              </button>
            </div>
          ) : (
            <div>
              {/* Cart Items List */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '2rem' }}>
                {items.map((item) => (
                  <div
                    key={item.product_id}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: '1rem',
                      padding: '1rem',
                      borderRadius: '16px',
                      border: '1px solid var(--color-card-border)',
                      backgroundColor: '#ffffff',
                    }}
                  >
                    {/* Thumbnail + Title */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
                      <div
                        style={{
                          width: '54px',
                          height: '54px',
                          borderRadius: '10px',
                          overflow: 'hidden',
                          backgroundColor: '#f8f9f3',
                          flexShrink: 0,
                        }}
                      >
                        <img
                          src={item.image || 'https://images.unsplash.com/photo-1622383563227-04401ab4e5ea?auto=format&fit=crop&w=150&q=80'}
                          alt={item.name}
                          onError={(e) => { e.currentTarget.src = 'https://images.unsplash.com/photo-1622383563227-04401ab4e5ea?auto=format&fit=crop&w=150&q=80'; }}
                          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                        />
                      </div>
                      <div>
                        <div style={{ fontWeight: 800, fontSize: '0.9rem', color: 'var(--color-forest)' }}>
                          {item.name}
                        </div>
                        <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                          {item.unit || '1 kg / unit'}
                        </div>
                        <div style={{ fontWeight: 900, fontSize: '0.95rem', color: 'var(--color-forest)', marginTop: '0.2rem' }}>
                          ₹{item.price}
                        </div>
                      </div>
                    </div>

                    {/* Stepper [- 1 +] and Trash */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                      <div
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          border: '1px solid var(--color-card-border)',
                          borderRadius: 'var(--radius-pill)',
                          padding: '0.15rem 0.35rem',
                          backgroundColor: '#ffffff',
                        }}
                      >
                        <button
                          type="button"
                          onClick={() => handleUpdateQty(item.product_id, -1)}
                          style={{ width: '26px', height: '26px', border: 'none', background: 'transparent', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
                        >
                          <Minus size={12} color="var(--color-forest)" />
                        </button>
                        <span style={{ minWidth: '24px', textAlign: 'center', fontSize: '0.85rem', fontWeight: 800, color: 'var(--color-forest)' }}>
                          {item.quantity}
                        </span>
                        <button
                          type="button"
                          onClick={() => handleUpdateQty(item.product_id, 1)}
                          style={{ width: '26px', height: '26px', border: 'none', background: 'transparent', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
                        >
                          <Plus size={12} color="var(--color-forest)" />
                        </button>
                      </div>

                      <button
                        type="button"
                        onClick={() => handleRemoveItem(item.product_id)}
                        style={{
                          border: 'none',
                          background: 'none',
                          color: '#ef4444',
                          cursor: 'pointer',
                          padding: '0.35rem',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                        }}
                        title="Remove item"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>

              {/* Order Summary (Screen 12) */}
              <div
                style={{
                  backgroundColor: '#f8f9f3',
                  borderRadius: '18px',
                  padding: '1.25rem',
                  border: '1px solid var(--color-card-border)',
                }}
              >
                <div style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '0.85rem' }}>
                  Order Summary
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                  <span>Subtotal</span>
                  <span style={{ fontWeight: 700 }}>₹{subtotal}</span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
                  <span>Shipping</span>
                  <span style={{ fontWeight: 700, color: 'var(--color-accent-green)' }}>Free</span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '1.15rem', fontWeight: 900, color: 'var(--color-forest)', paddingTop: '0.75rem', borderTop: '1px solid var(--color-card-border)', marginBottom: '1.25rem' }}>
                  <span>Total</span>
                  <span>₹{subtotal}</span>
                </div>

                <button
                  type="button"
                  className="btn-agri-primary"
                  onClick={handleCheckout}
                  style={{ width: '100%', padding: '0.9rem', fontSize: '0.9rem' }}
                >
                  PROCEED TO CHECKOUT
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
