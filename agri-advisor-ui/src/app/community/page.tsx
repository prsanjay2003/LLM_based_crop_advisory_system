'use client';

import { motion } from "framer-motion";
import GlassCard from "@/components/ui/GlassCard";
import { Users, MessageSquare, ThumbsUp, Share2, Award, Loader2, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";
import { fetchCommunityFeed } from "@/lib/api";

export default function CommunityPage() {
    const [posts, setPosts] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function load() {
            const res = await fetchCommunityFeed();
            if (res) setPosts(res);
            setLoading(false);
        }
        load();
    }, []);

    if (loading) return (
        <div className="h-full flex items-center justify-center">
            <Loader2 className="w-12 h-12 text-agri-green animate-spin" />
        </div>
    );

    return (
        <div className="space-y-8">
            <header className="flex justify-between items-end">
                <div>
                    <motion.h1
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="text-4xl font-black glow-text tracking-tight uppercase"
                    >
                        Farmer Sync
                    </motion.h1>
                    <p className="text-foreground/60 tracking-wider font-medium">Community Hive Core — Real-Time Knowledge Share</p>
                </div>
                <button className="px-10 py-3 bg-agri-green text-agri-dark font-black rounded-xl shadow-[0_0_25px_rgba(16,185,129,0.3)] hover:scale-105 transition-transform uppercase tracking-tighter text-xs">
                    Broadcast Question
                </button>
            </header>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="lg:col-span-2 space-y-6">
                    {posts.length > 0 ? posts.map((post, i) => (
                        <GlassCard key={i} className="group hover:border-agri-green/40 transition-all border-white/5 relative overflow-hidden">
                            <div className="absolute -right-4 -top-4 opacity-5 pointer-events-none group-hover:rotate-12 transition-transform">
                                <MessageSquare className="w-32 h-32" />
                            </div>
                            <div className="flex items-center space-x-3 mb-5 relative z-10">
                                <div className="w-12 h-12 rounded-2xl bg-agri-green/10 border border-agri-green/30 flex items-center justify-center font-black text-agri-green uppercase">
                                    {post.user[0]}
                                </div>
                                <div>
                                    <p className="text-md font-black italic">{post.user}</p>
                                    <p className="text-[10px] opacity-40 uppercase tracking-widest font-black">{post.location} • {new Date(post.timestamp).toLocaleDateString()}</p>
                                </div>
                            </div>
                            <h3 className="text-lg font-black mb-4 leading-relaxed tracking-tight group-hover:text-agri-green transition-colors">" {post.question} "</h3>
                            <div className="p-5 bg-agri-green/5 rounded-2xl border border-agri-green/10 mb-6 backdrop-blur-xl relative z-10">
                                <p className="text-sm opacity-80 leading-relaxed font-medium">
                                    <span className="text-agri-green font-black mr-3 uppercase text-[10px] tracking-widest bg-agri-green/10 px-2 py-0.5 rounded">Expert Core:</span>
                                    {post.answer || "Knowledge core processing... awaiting neural inference."}
                                </p>
                            </div>
                            <div className="flex items-center space-x-8 relative z-10">
                                <button className="flex items-center text-[10px] font-black uppercase opacity-40 hover:text-agri-green transition-colors">
                                    <ThumbsUp className="w-4 h-4 mr-2" /> 24 Votes
                                </button>
                                <button className="flex items-center text-[10px] font-black uppercase opacity-40 hover:text-agri-green transition-colors">
                                    <MessageSquare className="w-4 h-4 mr-2" /> 12 Threads
                                </button>
                                <button className="flex items-center text-[10px] font-black uppercase opacity-40 hover:text-agri-green transition-colors ml-auto">
                                    <Share2 className="w-4 h-4" />
                                </button>
                            </div>
                        </GlassCard>
                    )) : (
                        <div className="flex flex-col items-center justify-center py-20 text-center space-y-4">
                            <div className="w-20 h-20 bg-white/5 border border-white/10 rounded-full flex items-center justify-center animate-pulse">
                                <Sparkles className="w-10 h-10 text-agri-green opacity-40" />
                            </div>
                            <p className="opacity-40 uppercase font-black text-xs">Awaiting broadcast stream...</p>
                        </div>
                    )}
                </div>

                <div className="space-y-8">
                    <GlassCard className="bg-agri-green/10 relative overflow-hidden border-agri-green/20">
                        <div className="absolute top-0 right-0 p-4 opacity-10">
                            <Award className="w-16 h-16" />
                        </div>
                        <h3 className="font-black flex items-center mb-6 text-sm uppercase tracking-tighter text-agri-green">
                            <Award className="mr-2 w-5 h-5" />
                            System Leaders
                        </h3>
                        <div className="space-y-4 relative z-10">
                            {[1, 2, 3, 4].map(i => (
                                <div key={i} className="flex justify-between items-center p-3 rounded-xl hover:bg-white/5 transition-all border border-transparent hover:border-white/5 cursor-pointer">
                                    <div className="flex items-center space-x-4">
                                        <div className="w-10 h-10 rounded-xl bg-slate-800 border border-white/5 flex items-center justify-center font-black">L{i}</div>
                                        <span className="text-xs font-black tracking-tight uppercase">Advocate Profile {i + 100}</span>
                                    </div>
                                    <span className="text-[10px] font-black text-agri-green bg-agri-green/10 px-2 rounded-full border border-agri-green/20">{i + 15} Credits</span>
                                </div>
                            ))}
                        </div>
                    </GlassCard>

                    <GlassCard className="border-white/5 bg-black/40">
                        <h3 className="font-black text-xs uppercase mb-6 opacity-40 tracking-widest">Trending Vectors</h3>
                        <div className="flex flex-wrap gap-2">
                            {["#PADDY_CORE", "#BIO_TECH", "#MONSOON_V3", "#SUBSIDY_GATEWAY", "#ORGANIC_INF", "#PEST_NEURAL"].map(tag => (
                                <span key={tag} className="px-4 py-1.5 bg-white/5 border border-white/10 rounded-lg text-[10px] font-black cursor-pointer hover:border-agri-green hover:text-agri-green transition-all tracking-tighter">
                                    {tag}
                                </span>
                            ))}
                        </div>
                    </GlassCard>
                </div>
            </div>
        </div>
    );
}
