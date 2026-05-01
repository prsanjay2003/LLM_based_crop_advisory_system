"use client";

import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera, MeshDistortMaterial, Float } from '@react-three/drei';
import { useRef, useEffect, useState } from 'react';
import * as THREE from 'three';
import { motion } from 'framer-motion';

function AgriField() {
    const meshRef = useRef<THREE.Mesh>(null!);

    useFrame((state) => {
        const time = state.clock.getElapsedTime();
        meshRef.current.rotation.y = time * 0.15;
    });

    return (
        <group>
            {/* Base Field Canvas */}
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1, 0]}>
                <planeGeometry args={[25, 25, 64, 64]} />
                <meshStandardMaterial
                    color="#f3f4f6"
                    wireframe
                    transparent
                    opacity={0.8}
                />
            </mesh>

            {/* Pulsing AI Core */}
            <Float speed={3} rotationIntensity={0.6} floatIntensity={1.5}>
                <mesh ref={meshRef} position={[0, 1.5, 0]}>
                    <icosahedronGeometry args={[1.5, 0]} />
                    <MeshDistortMaterial
                        color="#4CAF50"
                        speed={4}
                        distort={0.3}
                        radius={1}
                        emissive="#A5D6A7"
                        emissiveIntensity={0.8}
                        clearcoat={1}
                        clearcoatRoughness={0.1}
                        roughness={0.2}
                        metalness={0.5}
                    />
                </mesh>
            </Float>

            {/* Floating Data Particles */}
            {[...Array(40)].map((_, i) => (
                <mesh
                    key={i}
                    position={[
                        (Math.random() - 0.5) * 15,
                        Math.random() * 8,
                        (Math.random() - 0.5) * 15
                    ]}
                >
                    <sphereGeometry args={[0.08, 16, 16]} />
                    <meshStandardMaterial color="#34d399" emissive="#34d399" emissiveIntensity={0.5} />
                </mesh>
            ))}
        </group>
    );
}

export default function FuturisticFarm() {
    const [isWebGLSupported, setIsWebGLSupported] = useState(true);
    const [scanData, setScanData] = useState("ANALYZING SOIL MOISTURE");

    // Real-time updates simulation
    useEffect(() => {
        const events = [
            "ANALYZING SOIL MOISTURE",
            "MAPPING CANOPY DENSITY",
            "CALCULATING NDVI INDEX",
            "SYNCING SATELLITE TELEMETRY",
            "AI DIAGNOSING LEAF HEALTH"
        ];
        let i = 0;
        const interval = setInterval(() => {
            i = (i + 1) % events.length;
            setScanData(events[i]);
        }, 2500);
        return () => clearInterval(interval);
    }, []);

    useEffect(() => {
        const canvas = document.createElement('canvas');
        const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
        if (!gl) setIsWebGLSupported(false);
    }, []);

    return (
        <motion.div 
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            style={{ 
                width: '100%', 
                height: '450px', 
                position: 'relative', 
                borderRadius: 'var(--radius-xl)', 
                overflow: 'hidden',
                background: 'linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%)',
                boxShadow: 'var(--shadow-lg)',
                border: '1px solid var(--border)'
            }}
        >
            {isWebGLSupported ? (
                <Canvas shadows dpr={[1, 2]}>
                    <PerspectiveCamera makeDefault position={[12, 8, 12]} />
                    <OrbitControls enableZoom={false} autoRotate autoRotateSpeed={1.0} maxPolarAngle={Math.PI / 2.5} />
                    <ambientLight intensity={0.7} />
                    <pointLight position={[10, 15, 10]} intensity={1.5} color="#ffffff" />
                    <spotLight position={[-10, 15, 10]} angle={0.2} penumbra={1} intensity={2} color="#4CAF50" castShadow />
                    <spotLight position={[10, -15, -10]} angle={0.2} penumbra={1} intensity={1} color="#A5D6A7" />
                    <AgriField />
                    <gridHelper args={[30, 30, '#d1d5db', '#e5e7eb']} position={[0, -1.01, 0]} />
                </Canvas>
            ) : (
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%' }}>
                    WebGL Not Supported
                </div>
            )}

            {/* Premium SaaS Real-time Overlays */}
            <div style={{ position: 'absolute', top: 24, left: 24, display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <motion.div 
                    initial={{ x: -20, opacity: 0 }}
                    animate={{ x: 0, opacity: 1 }}
                    transition={{ delay: 0.5 }}
                    style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 12px', background: 'rgba(255,255,255,0.8)', border: '1px solid var(--border)', borderRadius: '99px', backdropFilter: 'blur(10px)', boxShadow: 'var(--shadow-sm)' }}
                >
                    <div style={{ width: 8, height: 8, background: 'var(--primary)', borderRadius: '50%', animation: 'pulse 1.5s infinite' }} />
                    <span style={{ fontSize: '0.75rem', fontWeight: 800, color: 'var(--text-dark)', letterSpacing: '0.5px' }}>LIVE SATELLITE UPLINK</span>
                </motion.div>
                
                <motion.div 
                    key={scanData}
                    initial={{ opacity: 0, y: 5 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                    style={{ padding: '8px 12px', background: 'rgba(255,255,255,0.9)', border: '1px solid var(--border)', borderRadius: '8px', backdropFilter: 'blur(10px)', width: 'fit-content' }}
                >
                    <span style={{ fontSize: '0.7rem', fontWeight: 800, color: 'var(--primary)', letterSpacing: '1px' }}>{scanData}</span>
                </motion.div>
            </div>

            <div style={{ position: 'absolute', bottom: 24, right: 24, textAlign: 'right' }}>
                <div style={{ fontSize: '0.75rem', fontWeight: 800, color: 'var(--text-dark)', background: 'rgba(255,255,255,0.8)', padding: '4px 8px', borderRadius: '4px', border: '1px solid var(--border)', backdropFilter: 'blur(10px)' }}>
                    RESOLUTION: 0.5m/px
                </div>
                <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-light)', marginTop: '4px' }}>
                    SENTINEL-2 FUSION ACTIVE
                </div>
            </div>
            
        </motion.div>
    );
}
