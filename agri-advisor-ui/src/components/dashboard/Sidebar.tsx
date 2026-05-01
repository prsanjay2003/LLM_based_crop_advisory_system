'use client';

import { Home, Sprout, BarChart3, Users, ShoppingCart, MessageSquare, Menu, X, Globe } from "lucide-react";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
    { icon: Home, label: "Home Dashboard", href: "/" },
    { icon: Sprout, label: "AI Advisor Hub", href: "/advisor" },
    { icon: BarChart3, label: "Analytics Core", href: "/analytics" },
    { icon: ShoppingCart, label: "Market Intel", href: "/market" },
    { icon: Users, label: "Farmer Sync", href: "/community" },
    { icon: MessageSquare, label: "AI Terminal", href: "/chat" },
];

export default function Sidebar() {
    const pathname = usePathname();
    const [collapsed, setCollapsed] = useState(false);
    const [lang, setLang] = useState("EN");

    return (
        <motion.div
            initial={{ x: -100, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            className={cn(
                "h-screen fixed left-0 top-0 glass-panel rounded-none border-y-0 border-l-0 flex flex-col transition-all duration-300 z-50 bg-black/40",
                collapsed ? "w-20" : "w-64"
            )}
        >
            <div className="p-6 flex items-center justify-between mb-8">
                {!collapsed && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="flex flex-col"
                    >
                        <span className="font-black text-2xl tracking-tighter glow-text text-agri-green uppercase">AGRI-BOT</span>
                        <span className="text-[8px] font-bold text-foreground/40 tracking-[0.3em] uppercase">Precision Core v4.0</span>
                    </motion.div>
                )}
                <button onClick={() => setCollapsed(!collapsed)} className="p-3 hover:bg-agri-green/10 rounded-2xl transition-colors border border-transparent hover:border-agri-green/20">
                    {collapsed ? <Menu className="w-6 h-6 text-agri-green" /> : <X className="w-6 h-6 text-foreground/40" />}
                </button>
            </div>

            <nav className="flex-1 px-4 py-6 space-y-4">
                {navItems.map((item) => {
                    const isActive = pathname === item.href;
                    return (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={cn(
                                "w-full flex items-center p-4 rounded-2xl transition-all group relative overflow-hidden",
                                isActive
                                    ? "bg-agri-green/10 text-agri-green border border-agri-green/20"
                                    : "text-foreground/40 hover:bg-white/5 hover:text-foreground/80 border border-transparent"
                            )}
                        >
                            <item.icon className={cn("w-6 h-6 min-w-6", isActive ? "glow-text drop-shadow-[0_0_8px_#10b981]" : "opacity-50")} />
                            <AnimatePresence>
                                {!collapsed && (
                                    <motion.span
                                        initial={{ opacity: 0, x: -10 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        exit={{ opacity: 0, x: -10 }}
                                        className="ml-4 font-black text-xs uppercase tracking-widest italic"
                                    >
                                        {item.label}
                                    </motion.span>
                                )}
                            </AnimatePresence>
                            {isActive && (
                                <motion.div
                                    layoutId="active-nav-glow"
                                    className="absolute left-0 w-1 h-10 bg-agri-green rounded-r-full shadow-[0_0_15px_#10b981] z-20"
                                />
                            )}
                        </Link>
                    );
                })}
            </nav>

            <div className="p-4 space-y-4">
                {/* Language Toggler (Old Version Concept) */}
                <div className={cn(
                    "flex items-center space-x-2 p-2 bg-white/5 border border-white/10 rounded-2xl transition-all",
                    collapsed ? "justify-center" : "justify-between"
                )}>
                    <Globe className="w-4 h-4 text-foreground/20 shrink-0" />
                    {!collapsed && (
                        <div className="flex space-x-2 text-[10px] font-black uppercase">
                            {["EN", "KN", "HI"].map(l => (
                                <button
                                    key={l}
                                    onClick={() => setLang(l)}
                                    className={cn(
                                        "px-2 py-0.5 rounded transition-colors",
                                        lang === l ? "bg-agri-green text-agri-dark" : "opacity-40 hover:opacity-100"
                                    )}
                                >
                                    {l}
                                </button>
                            ))}
                        </div>
                    )}
                </div>

                <div className={cn(
                    "glass-panel bg-agri-green/5 p-5 rounded-2xl text-[10px] space-y-3 transition-opacity duration-300 relative overflow-hidden",
                    collapsed ? "opacity-0 invisible" : "opacity-100 visible"
                )}>
                    <div className="absolute -right-4 -bottom-4 opacity-5">
                        <ShieldCheck className="w-16 h-16 text-agri-green" />
                    </div>
                    <div className="flex justify-between items-center relative z-10">
                        <span className="font-black uppercase tracking-widest opacity-40">System Vector</span>
                        <span className="w-2 h-2 bg-agri-green rounded-full shadow-[0_0_8px_#10b981] animate-pulse" />
                    </div>
                    <p className="text-white font-black italic uppercase relative z-10">Neural Core: ONLINE</p>
                    <p className="text-foreground/40 font-mono tracking-tighter relative z-10">Uplink: Sentinel-2 Fusion</p>
                </div>
            </div>
        </motion.div>
    );
}

function ShieldCheck({ className }: { className?: string }) {
    return (
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}>
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
            <path d="m9 12 2 2 4-4" />
        </svg>
    );
}
