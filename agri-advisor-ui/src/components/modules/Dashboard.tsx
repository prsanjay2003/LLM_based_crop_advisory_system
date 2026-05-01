"use client";

import { BarChart3, TrendingUp, TrendingDown, Clock, CheckCircle, CloudRain } from "lucide-react";
import styles from "@/app/page.module.css";
import React, { useState, useEffect } from "react";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { motion, AnimatePresence } from 'framer-motion';
import FuturisticFarm from "@/components/three/FuturisticFarm";

export default function Dashboard() {
  const initialData = [
    { name: '10:00', ndvi: 0.65 },
    { name: '10:15', ndvi: 0.68 },
    { name: '10:30', ndvi: 0.75 },
    { name: '10:45', ndvi: 0.82 },
    { name: '11:00', ndvi: 0.85 },
  ];

  const [data, setData] = useState(initialData);
  const [currentNdvi, setCurrentNdvi] = useState(0.85);

  // Real-time chart & metrics simulation
  useEffect(() => {
    const interval = setInterval(() => {
      const newNdvi = 0.82 + Math.random() * 0.08; 
      
      setCurrentNdvi(newNdvi);
      setData(prev => {
        const newData = [...prev.slice(1)];
        const lastTime = prev[prev.length - 1].name;
        const baseMin = parseInt(lastTime.split(':')[1]);
        const nextMin = (baseMin + 15) % 60;
        const nextTime = `11:${nextMin.toString().padStart(2, '0')}`;
        
        newData.push({ name: nextTime, ndvi: Number(newNdvi.toFixed(2)) });
        return newData;
      });
    }, 4000);
    
    return () => clearInterval(interval);
  }, []);

  return (
    <section id="dashboard">
      <div style={{ marginBottom: '2rem' }}>
          <h2 className={styles.sectionTitle}>
            <BarChart3 size={28} style={{ color: 'var(--text-dark)' }} />
            Digital Twin & Analytics
          </h2>
          <p className={styles.sectionSubtitle}>Macro-level analytics and real-time remote telemetry.</p>
      </div>

      <div className={styles.advisoryGrid} style={{ gridTemplateColumns: 'minmax(0, 1.5fr) minmax(0, 1fr)' }}>
        
        {/* Left Col: 3D Twin and Charts */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
           
           <FuturisticFarm />

           <div style={{ display: 'flex', gap: '1.5rem' }}>
              <motion.div whileHover={{ y: -4 }} className={styles.glassCard} style={{ flex: 1 }}>
                 <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-light)', textTransform: 'uppercase', marginBottom: '0.5rem' }}>Live NDVI Score</div>
                 <div className={styles.statMetrics}>
                    <AnimatePresence mode="popLayout">
                        <motion.div 
                           key={currentNdvi} 
                           initial={{ opacity: 0, y: -20 }} 
                           animate={{ opacity: 1, y: 0 }} 
                           exit={{ opacity: 0, y: 20 }}
                           className={styles.statValue}
                        >
                            {currentNdvi.toFixed(2)}
                        </motion.div>
                    </AnimatePresence>
                    <div className={styles.statTrendUp}>
                       <TrendingUp size={16} style={{ marginRight: 4 }} /> +{(currentNdvi - 0.70).toFixed(2)}%
                    </div>
                 </div>
              </motion.div>
              
              <motion.div whileHover={{ y: -4 }} className={styles.glassCard} style={{ flex: 1 }}>
                 <div style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-light)', textTransform: 'uppercase', marginBottom: '0.5rem' }}>Yield Projection</div>
                 <div className={styles.statMetrics}>
                    <div className={styles.statValue}>+12%</div>
                    <div className={styles.statTrendUp}>
                       <TrendingUp size={16} style={{ marginRight: 4 }} /> Optimal
                    </div>
                 </div>
              </motion.div>
           </div>

           <motion.div 
              initial={{ opacity: 0, scale: 0.95 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              className={styles.glassCard} 
              style={{ height: 350, padding: '1.5rem' }}
           >
              <h3 style={{ fontSize: '1.1rem', fontWeight: 800, marginBottom: '1rem', color: 'var(--text-dark)' }}>Live Vegetation Index Stream</h3>
              <ResponsiveContainer width="100%" height="85%">
                <AreaChart data={data}>
                  <defs>
                    <linearGradient id="colorNdvi" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--primary)" stopOpacity={0.8}/>
                      <stop offset="95%" stopColor="var(--primary)" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--border)" />
                  <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: 'var(--text-light)' }} />
                  <YAxis axisLine={false} domain={[0.6, 1.0]} tickLine={false} tick={{ fontSize: 12, fill: 'var(--text-light)' }} />
                  <Tooltip contentStyle={{ borderRadius: 8, border: 'none', boxShadow: 'var(--shadow-lg)' }} />
                  <Area type="monotone" dataKey="ndvi" stroke="var(--primary)" strokeWidth={3} fillOpacity={1} fill="url(#colorNdvi)" isAnimationActive={true} animationDuration={500} />
                </AreaChart>
              </ResponsiveContainer>
           </motion.div>
        </div>

        {/* Right Col: Timeline */}
        <motion.div 
           initial={{ opacity: 0, x: 20 }}
           whileInView={{ opacity: 1, x: 0 }}
           viewport={{ once: true }}
           className={styles.glassCard} 
           style={{ display: 'flex', flexDirection: 'column' }}
        >
           <h3 style={{ fontSize: '1.1rem', fontWeight: 800, marginBottom: '1.5rem', color: 'var(--text-dark)' }}>Recent AI Interventions</h3>
           
           <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', flex: 1 }}>
              <motion.div whileHover={{ x: 5 }} style={{ display: 'flex', gap: '1rem', transition: 'transform 0.2s ease' }}>
                 <div style={{ padding: '0.5rem', borderRadius: '50%', background: 'var(--secondary)', color: 'var(--primary)', height: 'fit-content' }}>
                    <CheckCircle size={18} />
                 </div>
                 <div>
                    <div style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-dark)', marginBottom: '0.25rem' }}>Auto-Triggered Irrigation</div>
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-light)', display: 'flex', alignItems: 'center', gap: 4 }}><Clock size={12} /> Just Now</div>
                 </div>
              </motion.div>

              <motion.div whileHover={{ x: 5 }} style={{ display: 'flex', gap: '1rem', transition: 'transform 0.2s ease' }}>
                 <div style={{ padding: '0.5rem', borderRadius: '50%', background: 'var(--background)', color: 'var(--text-light)', border: '1px solid var(--border)', height: 'fit-content' }}>
                    <BarChart3 size={18} />
                 </div>
                 <div>
                    <div style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-dark)', marginBottom: '0.25rem' }}>AI Diagnosis: Nitrogen Deficiency</div>
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-light)', display: 'flex', alignItems: 'center', gap: 4 }}><Clock size={12} /> Yesterday, 14:15 PM</div>
                 </div>
              </motion.div>

              <motion.div whileHover={{ x: 5 }} style={{ display: 'flex', gap: '1rem', transition: 'transform 0.2s ease' }}>
                 <div style={{ padding: '0.5rem', borderRadius: '50%', background: 'var(--background)', color: 'var(--text-light)', border: '1px solid var(--border)', height: 'fit-content' }}>
                    <CloudRain size={18} />
                 </div>
                 <div>
                    <div style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-dark)', marginBottom: '0.25rem' }}>Deferred Irrigation Due to Alert</div>
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-light)', display: 'flex', alignItems: 'center', gap: 4 }}><Clock size={12} /> 2 days ago</div>
                 </div>
              </motion.div>
           </div>

           <button className={styles.btnSecondary} style={{ color: 'var(--text-dark)', borderColor: 'var(--border)', marginTop: '2rem', width: '100%', fontWeight: 700 }}>
             View Full Event Stream
           </button>
        </motion.div>
      </div>
    </section>
  );
}
