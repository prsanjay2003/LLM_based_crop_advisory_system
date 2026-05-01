"use client";

import { Sparkles, Users } from "lucide-react";
import styles from "@/app/page.module.css";
import { motion } from "framer-motion";

export default function Hero() {
  return (
    <section className={styles.hero}>
      <motion.img 
         initial={{ scale: 1.1, opacity: 0 }}
         animate={{ scale: 1, opacity: 1 }}
         transition={{ duration: 1.5, ease: "easeOut" }}
         src="https://images.unsplash.com/photo-1592982537447-6f29633c7069?q=80&w=2669&auto=format&fit=crop" 
         alt="Smart Farm" 
         className={styles.heroBg} 
      />
      <div className={styles.heroOverlay} />
      
      <div className={styles.heroContent}>
        <motion.h1 
           initial={{ y: 30, opacity: 0 }}
           animate={{ y: 0, opacity: 1 }}
           transition={{ duration: 0.8, delay: 0.2, ease: "easeOut" }}
           className={styles.heroTitle}
        >
           Smart Farming with AI Intelligence
        </motion.h1>
        
        <motion.p 
           initial={{ y: 30, opacity: 0 }}
           animate={{ y: 0, opacity: 1 }}
           transition={{ duration: 0.8, delay: 0.4, ease: "easeOut" }}
           className={styles.heroSubtext}
        >
          Get real-time crop advice powered by leading LLMs + deep community insights. Optimize your yield today.
        </motion.p>
        
        <motion.div 
           initial={{ y: 30, opacity: 0 }}
           animate={{ y: 0, opacity: 1 }}
           transition={{ duration: 0.8, delay: 0.6, ease: "easeOut" }}
           className={styles.buttonGroup}
        >
          <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }} className={styles.btnPrimary}>
            <Sparkles size={20} /> Ask AI
          </motion.button>
          <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }} className={styles.btnSecondary} style={{ color: "white" }}>
            <Users size={20} /> Explore Community
          </motion.button>
        </motion.div>
      </div>
    </section>
  );
}
