"use client";

import Hero from "@/components/modules/Hero";
import Advisory from "@/components/modules/Advisory";
import Community from "@/components/modules/Community";
import Weather from "@/components/modules/Weather";
import Marketplace from "@/components/modules/Marketplace";
import Dashboard from "@/components/modules/Dashboard";
import styles from "./page.module.css";
import React from "react";

export default function Home() {
  return (
    <div className={styles.mainLayout}>
      <Hero />
      <Advisory />
      <Community />
      <Weather />
      <Marketplace />
      <Dashboard />
    </div>
  );
}
