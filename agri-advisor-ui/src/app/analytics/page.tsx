'use client';

import { motion } from "framer-motion";
import GlassCard from "@/components/ui/GlassCard";
import { BarChart3, TrendingUp, Droplets, PieChart, Activity, Loader2 } from "lucide-react";
import { AreaChart, Area, BarChart, Bar, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { useEffect, useState } from "react";
import { fetchAnalyticsData } from "@/lib/api";

export default function AnalyticsPage() {
    const [data, setData] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function load() {
            const res = await fetchAnalyticsData();
            if (res) {
                // Transform for Recharts
                const chartData = res.seasons.map((s: string, i: number) => ({
                    name: s,
                    yield: res.yield_t_ha[i],
                    water: res.water_saving_pct[i]
                }));
                setData(chartData);
            }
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
            <header>
                <motion.h1
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="text-4xl font-black glow-text tracking-tight uppercase"
                >
                    Farm Analytics
                </motion.h1>
                <p className="text-foreground/60 tracking-wider font-medium">Neural Performance Metrics & Database Insights</p>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <GlassCard className="flex items-center space-x-4 border-agri-green/20">
                    <div className="p-3 rounded-xl bg-agri-green/20"><TrendingUp className="text-agri-green" /></div>
                    <div>
                        <p className="text-[10px] uppercase font-bold opacity-40">Avg Yield</p>
                        <p className="text-xl font-bold">4.48 t/ha</p>
                    </div>
                </GlassCard>
                <GlassCard className="flex items-center space-x-4 border-blue-500/20">
                    <div className="p-3 rounded-xl bg-blue-500/20"><Droplets className="text-blue-400" /></div>
                    <div>
                        <p className="text-[10px] uppercase font-bold opacity-40">Water Efficiency</p>
                        <p className="text-xl font-bold">19.5%</p>
                    </div>
                </GlassCard>
                <GlassCard className="flex items-center space-x-4 border-accent/20">
                    <div className="p-3 rounded-xl bg-accent/20"><PieChart className="text-accent" /></div>
                    <div>
                        <p className="text-[10px] uppercase font-bold opacity-40">CO2 Impact</p>
                        <p className="text-xl font-bold">48.5 kg</p>
                    </div>
                </GlassCard>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <GlassCard className="h-[400px]">
                    <h3 className="font-bold mb-8 flex items-center text-agri-green">
                        <Activity className="mr-2 w-5 h-5" />
                        Historical Yield Trend
                    </h3>
                    <div className="h-full w-full pb-10">
                        <ResponsiveContainer width="100%" height="100%">
                            <AreaChart data={data || []}>
                                <defs>
                                    <linearGradient id="colorYield" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                                        <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                                    </linearGradient>
                                </defs>
                                <Area type="monotone" dataKey="yield" stroke="#10b981" strokeWidth={3} fill="url(#colorYield)" />
                                <XAxis dataKey="name" stroke="#ffffff22" fontSize={10} axisLine={false} tickLine={false} />
                                <YAxis stroke="#ffffff22" fontSize={10} axisLine={false} tickLine={false} />
                                <Tooltip contentStyle={{ background: '#020b05', border: '1px solid #10b98133', borderRadius: '12px' }} />
                            </AreaChart>
                        </ResponsiveContainer>
                    </div>
                </GlassCard>

                <GlassCard className="h-[400px]">
                    <h3 className="font-bold mb-8 flex items-center text-blue-400">
                        <BarChart3 className="mr-2 w-5 h-5" />
                        Resource Conservation %
                    </h3>
                    <div className="h-full w-full pb-10">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={data || []}>
                                <Bar dataKey="water" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                                <XAxis dataKey="name" stroke="#ffffff22" fontSize={10} axisLine={false} tickLine={false} />
                                <YAxis stroke="#ffffff22" fontSize={10} axisLine={false} tickLine={false} />
                                <Tooltip contentStyle={{ background: '#020b05', border: '1px solid #3b82f633', borderRadius: '12px' }} />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </GlassCard>
            </div>
        </div>
    );
}
