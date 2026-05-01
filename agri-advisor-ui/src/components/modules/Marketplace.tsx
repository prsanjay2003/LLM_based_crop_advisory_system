"use client";

import { ShoppingBag, Star, ShieldCheck, Tag } from "lucide-react";
import styles from "@/app/page.module.css";
import React from "react";

export default function Marketplace() {
  const products = [
    {
      id: 1,
      name: "Organic Neem Oil Extract",
      image: "https://images.unsplash.com/photo-1595856417757-3a1b32b904d2?q=80&w=2670&auto=format&fit=crop",
      price: "₹450",
      rating: 4.8,
      category: "Fertilizer",
      recommended: true,
      desc: "Perfect organic remedy for aphids as recommended in your recent advisory."
    },
    {
      id: 2,
      name: "High-Yield Paddy Seeds (IR-64)",
      image: "https://images.unsplash.com/photo-1560493676-04071c5f467b?q=80&w=2574&auto=format&fit=crop",
      price: "₹1,200",
      rating: 4.5,
      category: "Seeds",
      recommended: false,
      desc: "Drought resistant seed variety suitable for Mandya region."
    },
    {
      id: 3,
      name: "Precision Soil Moisture Meter",
      image: "https://images.unsplash.com/photo-1416879598555-5232cddf326b?q=80&w=2722&auto=format&fit=crop",
      price: "₹899",
      rating: 4.9,
      category: "Tools",
      recommended: true,
      desc: "Track soil health to implement AI irrigation suggestions effectively."
    }
  ];

  return (
    <section id="marketplace">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <div>
          <h2 className={styles.sectionTitle}>
            <ShoppingBag size={28} style={{ color: 'var(--primary)' }} />
            Smart Marketplace
          </h2>
          <p className={styles.sectionSubtitle} style={{ marginBottom: 0 }}>Products personalized to your crop health & advisory history.</p>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button className={styles.btnSecondary} style={{ color: 'var(--text-dark)', borderColor: 'var(--border)' }}>Filters</button>
        </div>
      </div>

      <div className={styles.cardsGrid}>
        {products.map(product => (
          <div key={product.id} className={styles.glassCard} style={{ display: 'flex', flexDirection: 'column' }}>
            {product.recommended && (
               <div style={{ display: 'flex', alignItems: 'center', gap: '4px', position: 'absolute', top: '1rem', right: '1rem', background: 'var(--primary)', color: 'white', padding: '0.25rem 0.5rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 800, zIndex: 10 }}>
                 <ShieldCheck size={14} /> AI Recommended
               </div>
            )}
            <img src={product.image} className={styles.productImg} alt={product.name} />
            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-light)', textTransform: 'uppercase', marginBottom: '0.25rem' }}>{product.category}</div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: '0 0 0.5rem 0', color: 'var(--text-dark)' }}>{product.name}</h3>
            
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', color: '#f59e0b', marginBottom: '0.5rem' }}>
               <Star size={16} fill="currentColor" />
               <span style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-dark)' }}>{product.rating}</span>
            </div>

            <p style={{ fontSize: '0.85rem', color: 'var(--text-light)', marginBottom: '1rem', flex: 1 }}>{product.desc}</p>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem' }}>
               <span className={styles.productPrice}>{product.price}</span>
               <div style={{ display: 'flex', gap: '0.5rem' }}>
                 <button className={styles.btnSecondary} style={{ color: 'var(--primary)', borderColor: 'var(--primary)', padding: '0.5rem 1rem' }}>Cart</button>
                 <button className={styles.btnPrimary} style={{ padding: '0.5rem 1rem' }}>Buy Now</button>
               </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
