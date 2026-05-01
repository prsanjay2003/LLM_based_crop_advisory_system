"use client";

import { CloudRain, Sun, Leaf, AlertTriangle, Wind, Info } from "lucide-react";
import styles from "@/app/page.module.css";
import React from "react";

export default function Weather() {
  const forecast = [
    { day: "Today", temp: "28", icon: <CloudRain size={32} color="#60a5fa" /> },
    { day: "Tue", temp: "29", icon: <Sun size={32} color="#facc15" /> },
    { day: "Wed", temp: "30", icon: <Sun size={32} color="#facc15" /> },
    { day: "Thu", temp: "27", icon: <CloudRain size={32} color="#60a5fa" /> },
    { day: "Fri", temp: "26", icon: <Wind size={32} color="#9ca3af" /> },
  ];

  return (
    <section id="weather">
      <h2 className={styles.sectionTitle}>
        <CloudRain size={28} style={{ color: '#60a5fa' }} />
        Weather & Smart Alerts
      </h2>
      <p className={styles.sectionSubtitle}>Hyper-local climate impact analytics for Paddy.</p>

      <div className={styles.advisoryGrid}>
        <div className={styles.weatherDashboard}>
          {forecast.map((f, i) => (
            <div key={i} className={styles.weatherCard}>
              <div style={{ fontWeight: 800, fontSize: '0.9rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>{f.day}</div>
              {f.icon}
              <div className={styles.tempVal}>{f.temp}°C</div>
            </div>
          ))}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {/* Alert cards */}
          <div className={`${styles.glassCard} ${styles.aiOutputCard}`} style={{ borderLeftColor: '#ef4444' }}>
             <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', color: '#ef4444', fontWeight: 800, marginBottom: '0.5rem' }}>
                <AlertTriangle size={24} /> Red Alert: Heavy Rain
             </div>
             <p style={{ margin: 0, fontSize: '0.95rem' }}>Expected 45mm rainfall in the next 12 hours. High risk of field waterlogging.</p>
          </div>

          <div className={styles.aiSummaryBox} style={{ borderColor: 'var(--secondary)', backgroundColor: '#f0fdf4' }}>
             <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', color: 'var(--primary)', fontWeight: 800, marginBottom: '0.5rem' }}>
                <Leaf size={20} /> AI Suggestion
             </div>
             <p style={{ margin: 0, fontSize: '0.9rem' }}>"Based on the impending weather, prioritize opening drainage channels. Delay planned fertilization until Thursday to prevent nutrient runoff."</p>
          </div>
        </div>
      </div>
    </section>
  );
}
