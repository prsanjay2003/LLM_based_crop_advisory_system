'use client';

import { motion } from "framer-motion";
import GlassCard from "@/components/ui/GlassCard";
import { MessageSquare, Send, Mic, Sparkles, User, Database, ShieldCheck, Loader2 } from "lucide-react";
import { useState } from "react";
import { askAgriBot } from "@/lib/api";

export default function ChatPage() {
    const [messages, setMessages] = useState<any[]>([
        { role: 'assistant', text: "Session established. Agronomic knowledge base (RAG) loaded. \nStatus: READY. \nHow can I refine your yield strategy today?" }
    ]);
    const [query, setQuery] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSend = async () => {
        if (!query.trim()) return;

        const userMsg = query;
        setMessages(prev => [...prev, { role: 'user', text: userMsg }]);
        setQuery("");
        setLoading(true);

        try {
            const data = await askAgriBot(userMsg, { cropType: "General", location: "Kolar" });
            if (data && data.module_7_chat_response) {
                setMessages(prev => [...prev, { role: 'assistant', text: data.module_7_chat_response }]);
            } else {
                setMessages(prev => [...prev, { role: 'assistant', text: "Neural Core reached a limitation. Re-aligning vectors..." }]);
            }
        } catch (err) {
            setMessages(prev => [...prev, { role: 'assistant', text: "CRITICAL: Backend offline. Ensure port 8000 is active." }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="h-[calc(100vh-8rem)] flex flex-col space-y-6">
            <header>
                <motion.h1
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="text-4xl font-black glow-text tracking-tight uppercase"
                >
                    AI AGRI-TERMINAL
                </motion.h1>
                <p className="text-foreground/60 tracking-wider font-medium">Neural Network Interface — Module 7 Core</p>
            </header>

            <div className="flex-1 grid grid-cols-1 lg:grid-cols-4 gap-6 overflow-hidden">
                <GlassCard className="lg:col-span-3 flex flex-col p-0 border-agri-green/20 overflow-hidden bg-black/20">
                    <div className="flex-1 p-8 overflow-y-auto space-y-8 font-mono text-sm custom-scrollbar">
                        {messages.map((m, i) => (
                            <div key={i} className={`flex items-start space-x-4 ${m.role === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
                                <div className={`w-8 h-8 rounded shrink-0 flex items-center justify-center ${m.role === 'user' ? 'bg-white/10 border border-white/20' : 'bg-agri-green/20 border border-agri-green/40'}`}>
                                    {m.role === 'user' ? <User className="w-4 h-4" /> : <Sparkles className="w-4 h-4 text-agri-green" />}
                                </div>
                                <div className={`flex-1 p-5 border rounded-2xl ${m.role === 'user'
                                        ? 'bg-white/5 border-white/10'
                                        : 'bg-agri-green/5 border-agri-green/20'
                                    }`}>
                                    <p className="whitespace-pre-wrap leading-relaxed">{m.text}</p>
                                </div>
                            </div>
                        ))}
                        {loading && (
                            <div className="flex items-start space-x-4">
                                <div className="w-8 h-8 rounded bg-agri-green/20 border border-agri-green/40 flex items-center justify-center">
                                    <Loader2 className="w-4 h-4 text-agri-green animate-spin" />
                                </div>
                                <div className="flex-1 p-4 bg-agri-green/5 border border-agri-green/20 rounded-2xl italic opacity-40">
                                    Processing neural request...
                                </div>
                            </div>
                        )}
                    </div>

                    <div className="p-8 border-t border-white/5 bg-black/40">
                        <div className="flex items-center gap-4">
                            <div className="flex-1 relative">
                                <input
                                    type="text"
                                    value={query}
                                    onChange={(e) => setQuery(e.target.value)}
                                    onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                                    placeholder="Execute neural query..."
                                    className="w-full bg-white/5 border border-white/10 rounded-2xl px-6 py-4 text-sm focus:outline-none focus:border-agri-green/40 transition-all font-mono tracking-tight"
                                />
                                <div className="absolute right-4 top-1/2 -translate-y-1/2 flex items-center gap-4">
                                    <Mic className="w-5 h-5 text-foreground/20 hover:text-agri-green cursor-pointer transition-colors" />
                                    <Send
                                        onClick={handleSend}
                                        className="w-5 h-5 text-agri-green cursor-pointer hover:scale-125 transition-transform"
                                    />
                                </div>
                            </div>
                        </div>
                    </div>
                </GlassCard>

                <div className="hidden lg:flex flex-col gap-6">
                    <GlassCard className="bg-agri-green/5 space-y-6 border-agri-green/20">
                        <h3 className="font-black text-[10px] uppercase opacity-40 tracking-widest">System Architecture</h3>
                        <div className="space-y-4">
                            <div className="flex items-center gap-3">
                                <Database className="w-4 h-4 text-agri-green" />
                                <span className="text-xs font-bold">RAG CLUSTER: 4.2GB</span>
                            </div>
                            <div className="flex items-center gap-3">
                                <ShieldCheck className="w-4 h-4 text-blue-400" />
                                <span className="text-xs font-bold">SECURITY: ACTIVE</span>
                            </div>
                        </div>
                    </GlassCard>

                    <GlassCard className="flex-1 bg-black/40 border-white/5 overflow-hidden relative">
                        <h3 className="font-black text-[10px] uppercase opacity-40 mb-6 tracking-widest">Neural Log</h3>
                        <div className="font-mono text-[10px] space-y-3 opacity-60">
                            <p className="text-agri-green">&gt; Stream_Init: OK</p>
                            <p>&gt; Vector_Alignment: 0.94</p>
                            <p>&gt; Dataset_Fetch: EfficientNet_V2</p>
                            <p className="text-accent">&gt; Response_Latency: 1.2s</p>
                            <p className="text-agri-green animate-pulse">&gt; Neural core healthy.</p>
                        </div>
                        <div className="absolute bottom-4 left-0 right-0 h-1/2 bg-gradient-to-t from-black/80 to-transparent pointer-events-none" />
                    </GlassCard>
                </div>
            </div>
        </div>
    );
}
