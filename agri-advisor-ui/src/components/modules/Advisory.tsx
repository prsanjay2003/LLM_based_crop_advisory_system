"use client";

import { Mic, ImagePlus, Sparkles, Send, Loader2 } from "lucide-react";
import styles from "@/app/page.module.css";
import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

export default function Advisory() {
  const [asking, setAsking] = useState(false);
  const [loading, setLoading] = useState(false);
  const [query, setQuery] = useState("");

  const handleAsk = () => {
    if (!query) return;
    setLoading(true);
    setAsking(false);
    setTimeout(() => {
        setLoading(false);
        setAsking(true);
    }, 2000);
  };

  return (
    <section id="advisory">
      <h2 className={styles.sectionTitle}>
        <Sparkles size={28} className="text-agri-green" />
        AI Crop Advisory
      </h2>
      <p className={styles.sectionSubtitle}>Real-time, context-aware agricultural diagnostics.</p>

      <div className={styles.advisoryGrid}>
        {/* Input Side */}
        <motion.div initial={{ x: -20, opacity: 0 }} whileInView={{ x: 0, opacity: 1 }} viewport={{ once: true }} className={styles.glassCard}>
          <div className={styles.advisoryInputArea}>
            <label style={{ fontWeight: 600 }}>Describe your crop issue:</label>
            <div className={styles.aiInputGroup}>
              <input 
                type="text" 
                className={styles.aiInput} 
                placeholder="e.g., My paddy leaves are turning yellow with brown spots..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter') handleAsk(); }}
              />
              <button className={styles.aiSubmitBtn} onClick={handleAsk}>
                {loading ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
              </button>
            </div>
            
            <div className={styles.aiQuickAction}>
              <motion.button whileHover={{ scale: 1.05 }} className={styles.badge}><Mic size={14} style={{ display: 'inline', marginRight: 4 }} /> Voice Input</motion.button>
              <motion.button whileHover={{ scale: 1.05 }} className={styles.badge}><ImagePlus size={14} style={{ display: 'inline', marginRight: 4 }} /> Upload Image</motion.button>
            </div>
          </div>
        </motion.div>

        {/* Output Side */}
        <AnimatePresence>
          {asking && (
            <motion.div 
               initial={{ x: 20, opacity: 0 }} 
               animate={{ x: 0, opacity: 1 }} 
               className={`${styles.glassCard} ${styles.aiOutputCard}`}
            >
              <div className={styles.aiCardHeader}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <div style={{ width: 10, height: 10, borderRadius: '50%', background: 'var(--primary)', animation: 'pulse 2s infinite' }} />
                  <span style={{ fontWeight: 800, color: 'var(--text-dark)' }}>AI Diagnostic Report</span>
                </div>
                <motion.span 
                   initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ delay: 0.5, type: "spring" }}
                   className={styles.riskHigh}
                >
                   High Risk (86% Confidence)
                </motion.span>
              </div>

              <motion.div 
                 initial="hidden" 
                 animate="visible" 
                 variants={{
                    visible: { transition: { staggerChildren: 0.3 } }
                 }}
                 style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}
              >
                <motion.div variants={{ hidden: { opacity: 0, y: 10 }, visible: { opacity: 1, y: 0 } }}>
                  <strong style={{ color: 'var(--primary)', display: 'block', marginBottom: '0.25rem' }}>Problem Identified:</strong>
                  <span style={{ fontSize: '0.9rem', color: 'var(--text-dark)' }}>Brown Spot Disease (Bipolaris oryzae). Common in paddy during high humidity.</span>
                </motion.div>

                <motion.div variants={{ hidden: { opacity: 0, y: 10 }, visible: { opacity: 1, y: 0 } }}>
                  <strong style={{ color: 'var(--primary)', display: 'block', marginBottom: '0.25rem' }}>Solution Steps:</strong>
                  <ul style={{ fontSize: '0.9rem', paddingLeft: '1.2rem', margin: 0 }}>
                    <li>Improve soil drainage immediately.</li>
                    <li>Apply Mancozeb 75% WP at 2g/litre of water.</li>
                  </ul>
                </motion.div>

                <motion.div variants={{ hidden: { opacity: 0, y: 10 }, visible: { opacity: 1, y: 0 } }}>
                  <strong style={{ color: 'var(--primary)', display: 'block', marginBottom: '0.25rem' }}>Recommended Fertilizers:</strong>
                  <span style={{ fontSize: '0.9rem' }}>Increase Potassium (K) & Silicon (Si) application. Avoid excess Nitrogen.</span>
                </motion.div>

                <motion.button 
                   whileHover={{ scale: 1.05 }} 
                   whileTap={{ scale: 0.95 }}
                   variants={{ hidden: { opacity: 0 }, visible: { opacity: 1 } }}
                   className={styles.btnSecondary} 
                   style={{ color: 'var(--primary)', borderColor: 'var(--primary)', background: 'transparent', alignSelf: 'flex-start', marginTop: '1rem' }}
                >
                  Ask Follow-up
                </motion.button>
              </motion.div>
            </motion.div>
          )}

          {loading && !asking && (
             <motion.div 
               initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
               className={styles.glassCard} style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 10 }}
             >
                <Loader2 className="animate-spin text-agri-green" size={32} style={{ color: 'var(--primary)' }} />
                <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--primary)' }}>Synthesizing Agronomic Context...</span>
             </motion.div>
          )}
        </AnimatePresence>
      </div>
    </section>
  );
}
