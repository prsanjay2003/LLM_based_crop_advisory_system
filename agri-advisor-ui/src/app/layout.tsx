import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import styles from "./page.module.css";
import Navbar from "@/components/layout/Navbar";
import FloatingBot from "@/components/layout/FloatingBot";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "LLM-Powered Precision Crop Advisory System",
  description: "Smart Farming with AI Intelligence and Community Insights",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <Navbar />
        <main className={styles.container}>
          {children}
        </main>
        <FloatingBot />
      </body>
    </html>
  );
}
