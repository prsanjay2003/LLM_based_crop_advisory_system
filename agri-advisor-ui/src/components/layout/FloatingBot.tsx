"use client";

import { MessageSquareText, Send } from "lucide-react";
import { useState } from "react";
import styles from "@/app/page.module.css";

export default function FloatingBot() {
  const [isOpen, setIsOpen] = useState(false);
  const [asking, setAsking] = useState(false);

  return (
    <>
      <div className={styles.floatingBot} onClick={() => setIsOpen(!isOpen)}>
        <MessageSquareText size={28} />
      </div>

      {isOpen && (
        <div className={styles.chatWindow}>
          <div className={styles.chatHeader}>
            <span>Agri AI Assistant</span>
            <button onClick={() => setIsOpen(false)} style={{ color: 'white' }}>✕</button>
          </div>
          <div className={styles.chatBody}>
            <div style={{ padding: '0.75rem', background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius-md)', marginBottom: '1rem', borderLeft: '3px solid var(--primary)' }}>
              Hello! How can I assist you with your crops today? I can help with plant diseases, marketplace suggestions, and community insights.
            </div>
            {asking && (
              <div style={{ padding: '0.75rem', background: 'var(--background)', borderRadius: 'var(--radius-md)', display: 'inline-block', color: 'var(--primary)', fontWeight: 700 }}>
                <span className={styles.typingDot}>.</span><span className={styles.typingDot} style={{ animationDelay: '0.2s' }}>.</span><span className={styles.typingDot} style={{ animationDelay: '0.4s' }}>.</span>
              </div>
            )}
          </div>
          <div className={styles.chatInput}>
            <input 
              type="text" 
              placeholder="Ask anything..." 
              className={styles.aiInput} 
              style={{ padding: '0.75rem', flex: 1 }}
              onKeyDown={(e) => { if(e.key === 'Enter') setAsking(true); }}
            />
            <button className={styles.iconBtn} onClick={() => setAsking(true)}>
              <Send size={18} />
            </button>
          </div>
        </div>
      )}
    </>
  );
}
