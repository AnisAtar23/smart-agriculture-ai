import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { removeFromCart, clearCart, submitOrder } from '../api';
import { X, Trash2, ShoppingBag, CheckCircle2, ArrowRight } from 'lucide-react';

export const CartDrawer = () => {
  const { isCartOpen, setIsCartOpen, cart, refreshCart, showToast, user } = useApp();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [completedOrder, setCompletedOrder] = useState(null);

  const [formData, setFormData] = useState({
    farmer_name: user?.full_name || '',
    farmer_phone: user?.phone || '',
    delivery_address: 'Plot 42, Green Valley Farm, Post Haveli',
    notes: 'Please dispatch morning batch before pesticide spraying window.',
  });

  if (!isCartOpen) return null;

  const handleRemove = async (listingId) => {
    try {
      await removeFromCart(listingId);
      await refreshCart();
      showToast('Item removed from cart.');
    } catch (err) {
      showToast('Could not remove item.', 'error');
    }
  };

  const handleClear = async () => {
    try {
      await clearCart();
      await refreshCart();
      showToast('Cart cleared.');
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
      showToast('Order successfully placed with local sellers!');
    } catch (err) {
      showToast(err.response?.data?.detail || 'Failed to submit order.', 'error');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 100,
        display: 'flex',
        justifyContent: 'flex-end',
        background: 'rgba(15, 23, 42, 0.45)',
        backdropFilter: 'blur(4px)',
      }}
    >
      <div
        style={{
          width: '100%',
          maxWidth: '460px',
          background: 'white',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          boxShadow: 'var(--shadow-xl)',
          animation: 'slideInRight 0.25s cubic-bezier(0.16, 1, 0.3, 1)',
        }}
      >
        {/* Drawer Header */}
        <div
          style={{
            padding: '1.25rem 1.5rem',
            borderBottom: '1px solid var(--surface-border)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <ShoppingBag size={20} color="var(--primary-600)" />
            <h3 style={{ fontSize: '1.15rem' }}>Agri Inputs Cart</h3>
            <span className="badge badge-grade-a">{cart.item_count} items</span>
          </div>
          <button
            onClick={() => {
              setIsCartOpen(false);
              setCompletedOrder(null);
            }}
            style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: 'var(--text-muted)' }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Drawer Body */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '1.25rem 1.5rem' }}>
          {completedOrder ? (
            <div style={{ textAlign: 'center', padding: '2rem 1rem' }}>
              <CheckCircle2 size={54} color="var(--primary-500)" style={{ margin: '0 auto 1rem' }} />
              <h4 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>Order Request Dispatched!</h4>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '1.5rem' }}>
                Your order reservation has been sent directly to the verified local suppliers.
              </p>
              <div
                style={{
                  background: 'var(--surface-subtle)',
                  padding: '1rem',
                  borderRadius: '0.75rem',
                  textAlign: 'left',
                  fontSize: '0.85rem',
                  marginBottom: '1.5rem',
                }}
              >
                <div>
                  <strong>Order ID:</strong> {completedOrder.order_number}
                </div>
                <div>
                  <strong>Total:</strong> ₹{completedOrder.total_amount?.toFixed(2)}
                </div>
                <div>
                  <strong>Status:</strong> {completedOrder.status}
                </div>
                <div>
                  <strong>Delivery to:</strong> {completedOrder.farmer_name}, {completedOrder.farmer_phone}
                </div>
              </div>
              <button
                className="btn btn-primary"
                onClick={() => {
                  setCompletedOrder(null);
                  setIsCartOpen(false);
                }}
              >
                Done
              </button>
            </div>
          ) : cart.items.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '3rem 1rem', color: 'var(--text-muted)' }}>
              <ShoppingBag size={48} strokeWidth={1.5} style={{ margin: '0 auto 1rem', opacity: 0.4 }} />
              <p style={{ fontWeight: 600 }}>Your cart is empty.</p>
              <p style={{ fontSize: '0.8rem', marginTop: '0.25rem' }}>
                Diagnose a crop disease or visit the marketplace to select verified inputs.
              </p>
            </div>
          ) : (
            <div>
              {/* Item List */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', marginBottom: '1.5rem' }}>
                {cart.items.map((item) => (
                  <div
                    key={item.listing_id}
                    style={{
                      border: '1px solid var(--surface-border)',
                      borderRadius: '0.75rem',
                      padding: '0.85rem',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'flex-start',
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-main)' }}>
                        {item.product_name}
                      </div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        Sold by: <span style={{ color: 'var(--primary-700)', fontWeight: 600 }}>{item.seller_name}</span>
                      </div>
                      <div style={{ fontSize: '0.8rem', marginTop: '0.25rem', fontWeight: 600 }}>
                        {item.quantity} × ₹{item.unit_price} = ₹{item.subtotal?.toFixed(2)}
                      </div>
                    </div>
                    <button
                      onClick={() => handleRemove(item.listing_id)}
                      style={{
                        background: 'transparent',
                        border: 'none',
                        color: 'var(--danger-500)',
                        cursor: 'pointer',
                        padding: '0.25rem',
                      }}
                      title="Remove Item"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                ))}
              </div>

              {/* Checkout Form */}
              <form onSubmit={handleSubmitOrder} style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <h4 style={{ fontSize: '0.95rem', borderTop: '1px solid var(--surface-border)', paddingTop: '1rem' }}>
                  Delivery & Contact Information
                </h4>
                <div>
                  <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Full Name</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.farmer_name}
                    onChange={(e) => setFormData({ ...formData, farmer_name: e.target.value })}
                    placeholder="e.g. Ramesh Patel"
                    required
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Phone Number</label>
                  <input
                    type="tel"
                    className="form-input"
                    value={formData.farmer_phone}
                    onChange={(e) => setFormData({ ...formData, farmer_phone: e.target.value })}
                    placeholder="+91-9876543210"
                    required
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Delivery Address</label>
                  <textarea
                    rows={2}
                    className="form-textarea"
                    value={formData.delivery_address}
                    onChange={(e) => setFormData({ ...formData, delivery_address: e.target.value })}
                    required
                  />
                </div>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="btn btn-primary"
                  style={{ width: '100%', marginTop: '0.5rem' }}
                >
                  {isSubmitting ? 'Dispatching...' : `Submit Order (₹${cart.total_amount?.toFixed(2)})`}
                  <ArrowRight size={16} />
                </button>
              </form>
            </div>
          )}
        </div>

        {/* Drawer Footer */}
        {cart.items.length > 0 && !completedOrder && (
          <div
            style={{
              padding: '1rem 1.5rem',
              borderTop: '1px solid var(--surface-border)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              background: 'var(--surface-subtle)',
            }}
          >
            <div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Estimated Total</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--primary-800)' }}>
                ₹{cart.total_amount?.toFixed(2)}
              </div>
            </div>
            <button className="btn btn-secondary btn-sm" onClick={handleClear}>
              Clear Cart
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
