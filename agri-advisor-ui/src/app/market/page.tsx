'use client';

import { motion } from "framer-motion";
import GlassCard from "@/components/ui/GlassCard";
import { ShoppingCart, TrendingUp, TrendingDown, ArrowUpRight, Store, Loader2, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";
import { fetchMarketIntelligence } from "@/lib/api";

export default function MarketPage() {
    const [marketData, setMarketData] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function load() {
            const res = await fetchMarketIntelligence("Mandya", "Paddy");
            if (res) setMarketData(res);
            setLoading(false);
        }
        load();
    }, []);

    const prices = [
        { crop: "Paddy (Sona Masuri)", price: marketData ? `₹${marketData.apmc_price_inr_per_kg * 100}` : "₹2,840", change: "+2.1%", up: true, market: marketData ? marketData.recommended_market : "Mandya APMC" },
        { crop: "Ragi", price: "₹3,150", change: "-0.5%", up: false, market: "Tumakuru APMC" },
        { crop: "Tomato", price: "₹15/kg", change: "+5.4%", up: true, market: "Kolar APMC" },
        { crop: "Arecanut", price: "₹45,200/q", change: "+1.2%", up: true, market: "Shimoga APMC" },
    ];

    return (
        <div className="space-y-8">
            <header>
                <motion.h1
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="text-4xl font-black glow-text tracking-tight uppercase"
                >
                    Market Strategist
                </motion.h1>
                <p className="text-foreground/60 tracking-wider font-medium">Real-Time Price Intelligence & Forecasts</p>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {prices.map((p, i) => (
                    <GlassCard key={i} className="group hover:border-agri-green/40 transition-all border-white/5">
                        <div className="flex justify-between items-start mb-4">
                            <div className="p-2 rounded-lg bg-white/5 border border-white/10 group-hover:bg-agri-green/10 transition-colors">
                                <Store className="w-4 h-4 text-agri-green" />
                            </div>
                            <span className={`text-[10px] font-bold flex items-center ${p.up ? 'text-agri-green' : 'text-red-400'}`}>
                                {p.up ? <ArrowUpRight className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
                                {p.change}
                            </span>
                        </div>
                        <h3 className="font-bold text-sm mb-1">{p.crop}</h3>
                        <p className="text-2xl font-black mb-2">{p.price}</p>
                        <p className="text-[10px] opacity-40 uppercase tracking-widest font-bold">{p.market}</p>
                    </GlassCard>
                ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <GlassCard className="lg:col-span-2 relative overflow-hidden">
                    <h3 className="font-bold text-lg mb-6 flex items-center">
                        <TrendingUp className="mr-2 w-5 h-5 text-agri-green" />
                        Neural Price Forecasting (7 Days)
                    </h3>
                    <div className="flex items-end justify-between h-40 space-x-2">
                        {[40, 60, 45, 80, 70, 90, 85].map((h, i) => (
                            <div key={i} className="flex-1 group relative">
                                <motion.div
                                    initial={{ height: 0 }}
                                    animate={{ height: `${h}%` }}
                                    className="bg-agri-green/10 border border-agri-green/30 rounded-t-lg group-hover:bg-agri-green/40 transition-all shadow-[0_0_15px_rgba(16,185,129,0.1)]"
                                />
                                <p className="text-[8px] text-center mt-2 opacity-40 font-bold">DAY 0{i + 1}</p>
                            </div>
                        ))}
                    </div>
                </GlassCard>

                <GlassCard className="bg-agri-green/5 border-agri-green/20 relative">
                    <div className="absolute top-4 right-4 animate-pulse">
                        <Sparkles className="w-5 h-5 text-agri-green opacity-40" />
                    </div>
                    <h3 className="font-bold text-lg mb-4">AI Smart Recommendation</h3>
                    <div className="p-5 bg-black/60 rounded-xl border border-agri-green/10 space-y-6">
                        <div>
                            <p className="text-[10px] text-agri-green font-bold uppercase mb-2 tracking-tighter">Recommended Action: Sell Signal</p>
                            <p className="text-sm font-medium leading-relaxed italic text-foreground/80">"APMC Mandya shows peak resistance at {prices[0].price}. High probability of price correction in 48h. Offload stocks for max ROI."</p>
                        </div>
                        <div className="pt-6 border-t border-white/5">
                            <p className="text-[10px] text-accent font-bold uppercase mb-2 tracking-tighter">Estimated Profit Projection</p>
                            <p className="text-2xl font-black">₹1,24,500 <span className="text-xs font-medium text-foreground/40 font-sans ml-1">/ acre</span></p>
                        </div>
                    </div>
                </GlassCard>
            </div>
        </div>
    );
}
