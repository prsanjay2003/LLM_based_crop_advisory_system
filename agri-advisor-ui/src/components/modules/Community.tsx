"use client";

import { Users, Filter, ThumbsUp, MessageCircle, Share2, Sparkles } from "lucide-react";
import styles from "@/app/page.module.css";
import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";

export default function Community() {
  const [posts, setPosts] = useState([
    {
      id: 1,
      author: "Ramesh Farmer",
      avatar: "R",
      crop: "Paddy",
      region: "Mandya",
      content: "Noticing strange circular yellow patches in my southern plot. Anyone else seeing this after the recent rains?",
      summary: "Potential early signs of Nitrogen deficiency or fungal outbreak linked to excessive soil moisture post-rainfall.",
      likes: 24,
      comments: 5
    },
    {
      id: 2,
      author: "Priya Singh",
      avatar: "P",
      crop: "Tomato",
      region: "Mysore",
      content: "Used the organic neem spray recommended by the AI last week. The aphid count is down by 80%!",
      summary: "Successful treatment of aphids using organic neem oil spray. Confirmed efficacy in current regional climate.",
      likes: 56,
      comments: 12
    }
  ]);

  // Real-time updates simulation: A new post arrives after 5 seconds
  useEffect(() => {
    const timer = setTimeout(() => {
      setPosts(prev => [{
        id: Date.now(),
        author: "Santosh M.",
        avatar: "S",
        crop: "Sugarcane",
        region: "Belagavi",
        content: "Just deployed the new smart irrigation valve. Water usage is down by 15% today alone. Highly recommend!",
        summary: "Hardware integration update: Smart valve adoption resulting in verified 15% daily water savings.",
        likes: 0,
        comments: 0
      }, ...prev]);
    }, 8000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <section id="community">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <div>
          <motion.h2 initial={{ opacity: 0 }} whileInView={{ opacity: 1 }} className={styles.sectionTitle}>
            <Users size={28} style={{ color: 'var(--primary)' }} />
            Community Intelligence
          </motion.h2>
          <p className={styles.sectionSubtitle} style={{ marginBottom: 0 }}>Knowledge aggregated from local farmers & verified by AI.</p>
        </div>
        <motion.button whileHover={{ scale: 1.05 }} className={styles.btnSecondary} style={{ color: 'var(--text-dark)', borderColor: 'var(--border)' }}>
          <Filter size={18} style={{ marginRight: 8, display: 'inline' }} /> Filter
        </motion.button>
      </div>

      <div className={styles.cardsGrid}>
        <AnimatePresence>
          {posts.map((post, idx) => (
            <motion.div 
              key={post.id} 
              layout
              initial={{ opacity: 0, y: 30, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.5, delay: idx * 0.1 }}
              className={styles.glassCard} 
              style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}
              whileHover={{ y: -5, boxShadow: 'var(--shadow-lg)' }}
            >
              <div className={styles.profileMeta}>
                <div className={styles.avatar}>{post.avatar}</div>
                <div style={{ lineHeight: 1.2 }}>
                  <div style={{ fontWeight: 700, fontSize: '1rem' }}>{post.author}</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-light)' }}>{post.region} • {post.crop}</div>
                </div>
                {post.likes === 0 && (
                   <span style={{ marginLeft: 'auto', fontSize: '0.7rem', color: 'var(--primary)', background: 'var(--secondary)', padding: '2px 8px', borderRadius: 99, fontWeight: 800 }}>Just Now</span>
                )}
              </div>

              <p className={styles.postContent}>"{post.content}"</p>

              <div className={styles.aiSummaryBox}>
                <div style={{ marginTop: '0.5rem' }}>{post.summary}</div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 'auto', paddingTop: '1rem', borderTop: '1px solid var(--border)', color: 'var(--text-light)' }}>
                <motion.button whileHover={{ scale: 1.1, color: "var(--primary)" }} style={{ display: 'flex', alignItems: 'center', gap: 4, background: 'none', border: 'none', cursor: 'pointer', transition: 'color 0.2s' }}>
                  <ThumbsUp size={16} /> <span style={{ fontSize: '0.8rem' }}>{post.likes}</span>
                </motion.button>
                <motion.button whileHover={{ scale: 1.1, color: "var(--primary)" }} style={{ display: 'flex', alignItems: 'center', gap: 4, background: 'none', border: 'none', cursor: 'pointer', transition: 'color 0.2s' }}>
                  <MessageCircle size={16} /> <span style={{ fontSize: '0.8rem' }}>{post.comments}</span>
                </motion.button>
                <motion.button whileHover={{ scale: 1.1, color: "var(--primary)" }} style={{ display: 'flex', alignItems: 'center', gap: 4, background: 'none', border: 'none', cursor: 'pointer', transition: 'color 0.2s' }}>
                  <Share2 size={16} />
                </motion.button>
              </div>
              
              {/* AI Action Button inside post */}
              <motion.button 
                 whileHover={{ scale: 1.02 }} 
                 whileTap={{ scale: 0.98 }}
                 className={styles.btnPrimary} 
                 style={{ width: '100%', justifyContent: 'center', padding: '0.5rem', marginTop: '0.5rem', fontSize: '0.9rem' }}
              >
                 <Sparkles size={14} /> Get AI Insight
              </motion.button>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </section>
  );
}
