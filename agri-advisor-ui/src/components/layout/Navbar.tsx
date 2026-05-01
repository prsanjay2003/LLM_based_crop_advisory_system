"use client";

import Link from "next/link";
import { User, Bell, Leaf } from "lucide-react";
import styles from "@/app/page.module.css";
import React, { useState, useEffect } from "react";

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 20);
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return (
    <nav className={styles.navbar} style={{ boxShadow: scrolled ? 'var(--shadow-md)' : 'none' }}>
      <div className={styles.logoArea}>
        <Leaf size={28} />
        <span>Agri AI</span>
      </div>

      <ul className={styles.navLinks}>
        <li><Link href="/" className={styles.navItem}>Home</Link></li>
        <li><Link href="#advisory" className={styles.navItem}>Advisory</Link></li>
        <li><Link href="#community" className={styles.navItem}>Community</Link></li>
        <li><Link href="#weather" className={styles.navItem}>Weather</Link></li>
        <li><Link href="#marketplace" className={styles.navItem}>Marketplace</Link></li>
        <li><Link href="#dashboard" className={styles.navItem}>Dashboard</Link></li>
      </ul>

      <div className={styles.navActions}>
        <button className={styles.iconBtn}>
          <Bell size={20} />
        </button>
        <button className={styles.iconBtn}>
          <User size={20} />
        </button>
      </div>
    </nav>
  );
}
