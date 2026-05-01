'use client';

import { MessageSquare, Mic, Send, X, Loader2, Sparkles } from "lucide-react";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { askAgriBot } from "@/lib/api";

export default function AIAssistant() {
    const [isOpen, setIsOpen] = useState(false);
    const [query, setQuery] = useState("");
    const [loading, setLoading] = useState(false);
    const [messages, setMessages] = useState<any[]>([
        { role: 'assistant', text: 'Namaste! I am your Agri-Advisor AI. How can I help you with your crop today?' }
    ]);

    const [isListening, setIsListening] = useState(false);

    const handleSend = async () => {
        if (!query.trim()) return;

        const userMsg = query;
        setMessages(prev => [...prev, { role: 'user', text: userMsg }]);
        setQuery("");
        setLoading(true);

        try {
            const data = await askAgriBot(userMsg, { cropType: "Paddy", location: "Mandya" });
            if (data && data.module_7_chat_response) {
                setMessages(prev => [...prev, { role: 'assistant', text: data.module_7_chat_response }]);
            } else {
                setMessages(prev => [...prev, { role: 'assistant', text: "I'm having trouble connecting to my knowledge base. Please try again." }]);
            }
        } catch (err) {
            setMessages(prev => [...prev, { role: 'assistant', text: "Network error. Please ensure the backend is running." }]);
        } finally {
            setLoading(false);
        }
    };

    const startListening = () => {
        if (!('webkitSpeechRecognition' in window)) {
            alert('Speech Recognition is not supported in this browser.');
            return;
        }

        const SpeechRecognition = window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();

        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US';

        recognition.onstart = () => {
            setIsListening(true);
        };

        recognition.onresult = (event: any) => {
            const transcript = event.results[0][0].transcript;
            setQuery(prev => prev + " " + transcript);
        };

        recognition.onerror = (event: any) => {
            console.error('Speech recognition error', event.error);
            setIsListening(false);
        };

        recognition.onend = () => {
            setIsListening(false);
        };

        recognition.start();
    };

    return (
        <div className="fixed bottom-8 right-8 z-[100]">
            <AnimatePresence>
                {isOpen && (
                    <motion.div
                        initial={{ opacity: 0, y: 20, scale: 0.8 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 20, scale: 0.8 }}
                        className="glass-panel w-96 h-[500px] mb-4 flex flex-col p-0 overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.5)] border-agri-green/30"
                    >
                        <div className="p-4 bg-agri-green/10 border-b border-agri-green/20 flex justify-between items-center">
                            <div className="flex items-center space-x-2">
                                <Sparkles className="w-4 h-4 text-agri-green" />
                                <span className="font-bold text-sm tracking-tight text-agri-green">AGRI-ADVISOR AI</span>
                            </div>
                            <button onClick={() => setIsOpen(false)} className="hover:bg-agri-green/20 p-1 rounded">
                                <X className="w-4 h-4" />
                            </button>
                        </div>

                        <div className="flex-1 overflow-y-auto p-4 space-y-4 custom-scrollbar">
                            {messages.map((m, i) => (
                                <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                                    <div className={`max-w-[80%] p-3 rounded-2xl text-sm ${m.role === 'user'
                                        ? 'bg-agri-green/20 border border-agri-green/30 rounded-tr-none'
                                        : 'bg-white/5 border border-white/10 rounded-tl-none'
                                        }`}>
                                        {m.text}
                                    </div>
                                </div>
                            ))}
                            {loading && (
                                <div className="flex justify-start">
                                    <div className="p-3 bg-white/5 border border-white/10 rounded-2xl rounded-tl-none">
                                        <Loader2 className="w-4 h-4 text-agri-green animate-spin" />
                                    </div>
                                </div>
                            )}
                        </div>

                        <div className="p-4 bg-black/40 border-t border-white/10">
                            <div className="flex items-center space-x-2">
                                <input
                                    type="text"
                                    value={query}
                                    onChange={(e) => setQuery(e.target.value)}
                                    onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                                    placeholder={isListening ? "Listening..." : "Type your query..."}
                                    className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-agri-green/40 transition-all font-medium"
                                />
                                <button
                                    onClick={startListening}
                                    className={`p-2 rounded-xl hover:scale-105 transition-transform ${isListening ? 'bg-red-500 text-white animate-pulse' : 'bg-white/10 text-white'}`}
                                    title="Voice Input"
                                >
                                    <Mic className="w-4 h-4" />
                                </button>
                                <button
                                    onClick={handleSend}
                                    className="p-2 bg-agri-green text-agri-dark rounded-xl hover:scale-105 transition-transform"
                                >
                                    <Send className="w-4 h-4" />
                                </button>
                            </div>
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>

            <button
                onClick={() => setIsOpen(!isOpen)}
                className="w-16 h-16 rounded-full bg-agri-green text-agri-dark flex items-center justify-center shadow-[0_0_20px_#10b981] hover:scale-110 active:scale-95 transition-all relative group"
            >
                {isOpen ? <X className="w-8 h-8" /> : <MessageSquare className="w-8 h-8" />}
                <div className="absolute inset-0 border-4 border-agri-green rounded-full animate-ping opacity-20 pointer-events-none" />

                {!isOpen && (
                    <span className="absolute -top-12 right-0 bg-agri-green text-agri-dark text-[10px] font-black px-3 py-1 rounded-full opacity-0 group-hover:opacity-100 transition-opacity">
                        AI AGENT ONLINE
                    </span>
                )}
            </button>
        </div>
    );
}
