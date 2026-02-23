import { useRef, useState, useEffect, useCallback } from 'react'
import { motion, useInView, animate } from 'framer-motion'

/* ─── Animated number counter ─────────────────────────────────────────── */
function AnimCounter({ from = 0, to, duration = 1.8, prefix = '', suffix = '', active, decimals = 0 }) {
  const [val, setVal] = useState(from)
  useEffect(() => {
    if (!active) { setVal(from); return }
    const ctrl = animate(from, to, {
      duration,
      ease: [0.22, 1, 0.36, 1],
      onUpdate: v => setVal(decimals > 0 ? +v.toFixed(decimals) : Math.round(v)),
    })
    return () => ctrl.stop()
  }, [active, to, from, duration, decimals])
  return <>{prefix}{decimals > 0 ? val.toFixed(decimals) : val.toLocaleString()}{suffix}</>
}

/* ─── Fill bar counter pill ───────────────────────────────────────────── */
function CounterPill({ color, icon, label, active, children }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={active ? { opacity: 1, y: 0 } : { opacity: 0, y: 10 }}
      transition={{ delay: 2.4 }}
      className="inline-flex items-center gap-2 glass-strong rounded-xl px-4 py-2 border text-xs font-bold text-[#0F172A]"
      style={{ borderColor: `${color}30` }}
    >
      <span className="w-2 h-2 rounded-full animate-pulse" style={{ background: color }} />
      <span style={{ color }}>{icon}</span>
      {label}: {children}
    </motion.div>
  )
}

/* ═══════════════════════════════════════════════════════════════════════
   STEP 1 — Waste Generation
   ═══════════════════════════════════════════════════════════════════════ */
function BinIll({ active }) {
  return (
    <div className="relative flex flex-col items-center justify-center w-full h-72">
      <svg viewBox="0 0 260 280" className="w-56 h-64" fill="none">
        <defs>
          <filter id="glow-pink" x="-30%" y="-30%" width="160%" height="160%">
            <feGaussianBlur stdDeviation="5" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
          <clipPath id="bin-fill-clip">
            <rect x="77" y="92" width="106" height="166" rx="6" />
          </clipPath>
        </defs>

        {/* Ground shadow */}
        <ellipse cx="130" cy="272" rx="72" ry="8" fill="#FF6FAF" opacity="0.1" />

        {/* Handle */}
        <motion.rect x="104" y="56" width="52" height="15" rx="7.5" fill="none"
          stroke="#FF6FAF" strokeWidth="1.8"
          initial={{ opacity: 0 }}
          animate={active ? { opacity: 1 } : { opacity: 0 }}
          transition={{ duration: 0.4, delay: 0.1 }}
        />

        {/* Lid */}
        <motion.rect x="63" y="68" width="134" height="26" rx="5"
          fill="rgba(255,111,175,0.10)" stroke="#FF6FAF" strokeWidth="1.8"
          initial={{ opacity: 0, y: -12 }}
          animate={active ? { opacity: 1, y: 0 } : { opacity: 0, y: -12 }}
          transition={{ duration: 0.5 }}
        />

        {/* Body shell */}
        <motion.rect x="77" y="90" width="106" height="170" rx="8"
          fill="rgba(255,111,175,0.05)" stroke="#FF6FAF" strokeWidth="1.8"
          initial={{ opacity: 0, y: 16 }}
          animate={active ? { opacity: 1, y: 0 } : { opacity: 0, y: 16 }}
          transition={{ duration: 0.55, delay: 0.05 }}
        />

        {/* Interior fill (animates up) */}
        <motion.rect x="79" rx="5"
          fill="rgba(255,111,175,0.32)"
          clipPath="url(#bin-fill-clip)"
          initial={{ height: 0, y: 256 }}
          animate={active ? { height: 116, y: 140 } : { height: 0, y: 256 }}
          transition={{ duration: 1.6, delay: 0.75, ease: [0.22, 1, 0.36, 1] }}
          style={{ width: 102 }}
        />

        {/* Dashed level markers */}
        {[0.33, 0.66].map((p, i) => (
          <line key={i}
            x1="84" y1={258 - 166 * p} x2="176" y2={258 - 166 * p}
            stroke="#FF6FAF" strokeWidth="0.8" strokeDasharray="5 4" opacity="0.22"
          />
        ))}

        {/* Threshold glow pulse after fill */}
        <motion.rect x="77" y="90" width="106" height="170" rx="8"
          fill="none" stroke="#FF6FAF" strokeWidth="4"
          filter="url(#glow-pink)"
          initial={{ opacity: 0 }}
          animate={active ? { opacity: [0, 0, 0, 1, 0.35, 1, 0.35, 0] } : { opacity: 0 }}
          transition={{ delay: 2.6, duration: 0.9 }}
        />

        {/* IoT sensor */}
        <motion.circle cx="173" cy="110" r="5" fill="#14B8A6"
          animate={active ? { r: [4, 6.5, 4], opacity: [0.7, 1, 0.7] } : { opacity: 0 }}
          transition={{ duration: 1.6, repeat: Infinity, delay: 1.2 }}
        />
        <motion.circle cx="173" cy="110" r="12" fill="none" stroke="#14B8A6" strokeWidth="1"
          animate={active ? { r: [9, 16, 9], opacity: [0.4, 0, 0.4] } : { opacity: 0 }}
          transition={{ duration: 1.6, repeat: Infinity, delay: 1.2 }}
        />

        {/* 70% badge */}
        <motion.g
          initial={{ opacity: 0, x: 12 }}
          animate={active ? { opacity: 1, x: 0 } : { opacity: 0, x: 12 }}
          transition={{ delay: 1.9 }}
        >
          <rect x="182" y="130" width="64" height="24" rx="7"
            fill="rgba(255,111,175,0.13)" stroke="rgba(255,111,175,0.35)" strokeWidth="1" />
          <text x="214" y="147" textAnchor="middle"
            fill="#FF6FAF" fontSize="10.5" fontFamily="'Plus Jakarta Sans',sans-serif" fontWeight="800">
            70% FULL
          </text>
        </motion.g>

        {/* Ribs on bin */}
        {[115, 145, 175].map((y, i) => (
          <motion.line key={i}
            x1="82" y1={y} x2="178" y2={y}
            stroke="#FF6FAF" strokeWidth="0.5" opacity="0.15"
            initial={{ opacity: 0 }}
            animate={active ? { opacity: 0.15 } : { opacity: 0 }}
            transition={{ delay: 0.5 + i * 0.1 }}
          />
        ))}
      </svg>

      <CounterPill color="#FF6FAF" icon="■" label="Fill Level" active={active}>
        <AnimCounter from={0} to={70} suffix="%" active={active} duration={1.6} />
        <span className="ml-2 text-[#FF6FAF]">THRESHOLD</span>
      </CounterPill>
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════════════
   STEP 2 — Smart Dispatch
   ═══════════════════════════════════════════════════════════════════════ */
function DispatchIll({ active }) {
  return (
    <div className="relative flex flex-col items-center justify-center w-full h-72">
      <svg viewBox="0 0 280 260" className="w-64 h-60" fill="none">
        {/* City grid */}
        {[0, 1, 2, 3].map(i => (
          <line key={`h${i}`} x1="20" y1={50 + i * 50} x2="260" y2={50 + i * 50}
            stroke="#14B8A6" strokeWidth="0.5" opacity="0.12" strokeDasharray="5 7" />
        ))}
        {[0, 1, 2, 3, 4].map(i => (
          <line key={`v${i}`} x1={20 + i * 60} y1="30" x2={20 + i * 60} y2="240"
            stroke="#14B8A6" strokeWidth="0.5" opacity="0.12" strokeDasharray="5 7" />
        ))}

        {/* Glow halo on route */}
        <motion.path
          d="M 50 190 C 80 150 120 130 160 160 C 195 185 215 155 240 110"
          stroke="#14B8A6" strokeWidth="8" strokeLinecap="round" opacity="0.08"
          initial={{ pathLength: 0 }}
          animate={active ? { pathLength: 1 } : { pathLength: 0 }}
          transition={{ duration: 1.8, delay: 0.5 }}
        />
        {/* Route path (dashed animated draw) */}
        <motion.path
          d="M 50 190 C 80 150 120 130 160 160 C 195 185 215 155 240 110"
          stroke="#14B8A6" strokeWidth="2.2" strokeLinecap="round" strokeDasharray="8 6"
          initial={{ pathLength: 0, opacity: 0 }}
          animate={active ? { pathLength: 1, opacity: 1 } : { pathLength: 0, opacity: 0 }}
          transition={{ duration: 1.8, delay: 0.5 }}
        />

        {/* Bin (start node) */}
        <motion.g
          initial={{ opacity: 0, scale: 0 }} style={{ transformOrigin: '50px 190px' }}
          animate={active ? { opacity: 1, scale: 1 } : { opacity: 0, scale: 0 }}
          transition={{ duration: 0.4 }}
        >
          <rect x="38" y="176" width="24" height="30" rx="4"
            fill="rgba(255,111,175,0.14)" stroke="#FF6FAF" strokeWidth="1.5" />
          <rect x="34" y="170" width="32" height="10" rx="3"
            fill="rgba(255,111,175,0.14)" stroke="#FF6FAF" strokeWidth="1.5" />
          <circle cx="50" cy="185" r="3.5" fill="#FF6FAF" opacity="0.7" />
        </motion.g>

        {/* Destination dot */}
        <motion.g
          initial={{ opacity: 0, scale: 0 }} style={{ transformOrigin: '240px 110px' }}
          animate={active ? { opacity: 1, scale: 1 } : { opacity: 0, scale: 0 }}
          transition={{ delay: 2.0, duration: 0.4 }}
        >
          <circle cx="240" cy="110" r="14" fill="rgba(20,184,166,0.14)" stroke="#14B8A6" strokeWidth="1.5" />
          <circle cx="240" cy="110" r="6" fill="#14B8A6" />
          <motion.circle cx="240" cy="110" r="14" fill="none" stroke="#14B8A6" strokeWidth="2"
            animate={active ? { r: [14, 22, 14], opacity: [0.5, 0, 0.5] } : { opacity: 0 }}
            transition={{ duration: 1.8, repeat: Infinity, delay: 2.5 }}
          />
        </motion.g>

        {/* Truck (slides along approximate route) */}
        <motion.g
          initial={{ opacity: 0 }}
          animate={active ? { opacity: 1 } : { opacity: 0 }}
          transition={{ delay: 0.3 }}
        >
          <motion.g
            initial={{ x: 0, y: 0 }}
            animate={active ? { x: [0, 32, 70, 112, 160, 188], y: [0, -38, -58, -32, -72, -82] } : {}}
            transition={{ duration: 2.4, delay: 1.6, ease: 'easeInOut' }}
          >
            {/* Cargo bay */}
            <rect x="30" y="178" width="18" height="16" rx="2"
              fill="rgba(20,184,166,0.18)" stroke="#14B8A6" strokeWidth="1.4" />
            {/* Cab */}
            <rect x="44" y="175" width="20" height="19" rx="3"
              fill="rgba(20,184,166,0.22)" stroke="#14B8A6" strokeWidth="1.4" />
            {/* Windshield */}
            <rect x="46" y="177" width="11" height="8" rx="1.5"
              fill="rgba(255,255,255,0.4)" stroke="#14B8A6" strokeWidth="0.8" />
            {/* Wheels */}
            <circle cx="37" cy="196" r="4" fill="#14B8A6" opacity="0.75" />
            <circle cx="55" cy="196" r="4" fill="#14B8A6" opacity="0.75" />
            <circle cx="37" cy="196" r="1.5" fill="white" opacity="0.6" />
            <circle cx="55" cy="196" r="1.5" fill="white" opacity="0.6" />
          </motion.g>
        </motion.g>

        {/* "OPTIMIZED" label */}
        <motion.g
          initial={{ opacity: 0 }}
          animate={active ? { opacity: 1 } : { opacity: 0 }}
          transition={{ delay: 2.6 }}
        >
          <rect x="90" y="112" width="90" height="22" rx="7"
            fill="rgba(20,184,166,0.1)" stroke="rgba(20,184,166,0.3)" strokeWidth="1" />
          <text x="135" y="127" textAnchor="middle"
            fill="#14B8A6" fontSize="8.5" fontFamily="sans-serif" fontWeight="700">
            OPTIMIZED ROUTE
          </text>
        </motion.g>
      </svg>

      <div className="flex gap-3 mt-1">
        <CounterPill color="#14B8A6" icon="↗" label="Trips Saved" active={active}>
          <AnimCounter from={0} to={69} suffix="%" active={active} />
        </CounterPill>
        <CounterPill color="#9DC08B" icon="₹" label="Cost" active={active}>
          <AnimCounter from={0} to={14.57} suffix=" Cr" active={active} decimals={2} />
        </CounterPill>
      </div>
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════════════
   STEP 3 — Landfill Arrival
   ═══════════════════════════════════════════════════════════════════════ */
function LandfillIll({ active }) {
  return (
    <div className="relative flex flex-col items-center justify-center w-full h-72">
      <svg viewBox="0 0 280 260" className="w-64 h-60" fill="none">
        {/* Sky background tint */}
        <rect x="0" y="0" width="280" height="200" rx="16"
          fill="rgba(157,192,139,0.04)" />

        {/* Ground */}
        <motion.path
          d="M 0 210 Q 60 196 120 206 Q 180 216 240 200 Q 260 196 280 204 L 280 260 L 0 260 Z"
          fill="rgba(157,192,139,0.14)" stroke="rgba(157,192,139,0.35)" strokeWidth="1"
          initial={{ opacity: 0 }}
          animate={active ? { opacity: 1 } : { opacity: 0 }}
          transition={{ duration: 0.6 }}
        />

        {/* Landfill mound */}
        <motion.path
          d="M 148 206 Q 182 165 218 206 Z"
          fill="rgba(157,192,139,0.24)" stroke="#9DC08B" strokeWidth="1.5"
          initial={{ scaleX: 0 }} style={{ transformOrigin: '183px 206px' }}
          animate={active ? { scaleX: 1 } : { scaleX: 0 }}
          transition={{ delay: 0.4, duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
        />

        {/* Truck body (slides in from left) */}
        <motion.g
          initial={{ x: -160, opacity: 0 }}
          animate={active ? { x: 0, opacity: 1 } : { x: -160, opacity: 0 }}
          transition={{ duration: 1.4, delay: 0.3, ease: 'easeOut' }}
        >
          {/* Cargo */}
          <rect x="52" y="178" width="36" height="26" rx="3"
            fill="rgba(157,192,139,0.18)" stroke="#9DC08B" strokeWidth="1.5" />
          {/* Cab */}
          <rect x="84" y="174" width="30" height="30" rx="4"
            fill="rgba(157,192,139,0.22)" stroke="#9DC08B" strokeWidth="1.5" />
          {/* Windshield */}
          <rect x="86" y="177" width="16" height="11" rx="2"
            fill="rgba(255,255,255,0.45)" stroke="#9DC08B" strokeWidth="1" />
          {/* Wheels */}
          <circle cx="64" cy="206" r="5.5" fill="#9DC08B" opacity="0.8" />
          <circle cx="96" cy="206" r="5.5" fill="#9DC08B" opacity="0.8" />
          <circle cx="64" cy="206" r="2" fill="white" opacity="0.6" />
          <circle cx="96" cy="206" r="2" fill="white" opacity="0.6" />
        </motion.g>

        {/* Unload particles */}
        {[0, 1, 2, 3].map(i => (
          <motion.circle key={i}
            cx={155 + i * 14} cy={196} r={4 + i}
            fill="rgba(157,192,139,0.35)" stroke="#9DC08B" strokeWidth="1"
            initial={{ y: -24, opacity: 0, scale: 0 }}
            animate={active ? { y: 0, opacity: 1, scale: 1 } : { y: -24, opacity: 0, scale: 0 }}
            transition={{ delay: 1.9 + i * 0.14, duration: 0.45, ease: 'easeOut' }}
          />
        ))}

        {/* CO2 cloud */}
        <motion.g
          initial={{ opacity: 0, y: 18 }}
          animate={active ? { opacity: 1, y: 0 } : { opacity: 0, y: 18 }}
          transition={{ delay: 2.3 }}
        >
          <ellipse cx="195" cy="92" rx="42" ry="30"
            fill="rgba(157,192,139,0.10)" stroke="rgba(157,192,139,0.3)" strokeWidth="1" />
          <ellipse cx="172" cy="102" rx="22" ry="16"
            fill="rgba(157,192,139,0.08)" stroke="rgba(157,192,139,0.22)" strokeWidth="1" />
          <ellipse cx="218" cy="106" rx="20" ry="14"
            fill="rgba(157,192,139,0.08)" stroke="rgba(157,192,139,0.22)" strokeWidth="1" />
        </motion.g>

        {/* CO2 badge */}
        <motion.g
          initial={{ opacity: 0, scale: 0 }} style={{ transformOrigin: '195px 72px' }}
          animate={active ? { opacity: 1, scale: 1 } : { opacity: 0, scale: 0 }}
          transition={{ delay: 2.7, duration: 0.4 }}
        >
          <rect x="152" y="56" width="86" height="28" rx="9"
            fill="rgba(157,192,139,0.22)" stroke="#9DC08B" strokeWidth="1.5" />
          <motion.rect x="152" y="56" width="86" height="28" rx="9"
            fill="none" stroke="#9DC08B" strokeWidth="2.5"
            animate={active ? { opacity: [0.6, 1, 0.6] } : { opacity: 0 }}
            transition={{ duration: 1.6, repeat: Infinity, delay: 3.0 }}
          />
          <text x="195" y="75" textAnchor="middle"
            fill="#5C9457" fontSize="10" fontFamily="sans-serif" fontWeight="800">
            CO2 REDUCED
          </text>
        </motion.g>
      </svg>

      <CounterPill color="#9DC08B" icon="↓" label="CO2 Avoided" active={active}>
        <AnimCounter from={0} to={32400} suffix=" kg/yr" active={active} />
      </CounterPill>
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════════════
   STEP 4 — Smart Segregation
   ═══════════════════════════════════════════════════════════════════════ */
const STREAMS = [
  { label: 'Organic', color: '#9DC08B', x: 64,  fill: 38 },
  { label: 'Plastic', color: '#14B8A6', x: 108, fill: 28 },
  { label: 'Paper',   color: '#FF6FAF', x: 152, fill: 20 },
  { label: 'Metal',   color: '#1E3A8A', x: 196, fill: 14 },
]

function SegrIll({ active }) {
  return (
    <div className="relative flex flex-col items-center justify-center w-full h-72">
      <svg viewBox="0 0 260 290" className="w-60 h-72" fill="none">
        {/* Funnel */}
        <motion.path d="M 80 44 L 180 44 L 152 104 L 108 104 Z"
          fill="rgba(255,111,175,0.07)" stroke="#FF6FAF" strokeWidth="1.8"
          initial={{ opacity: 0, y: -14 }}
          animate={active ? { opacity: 1, y: 0 } : { opacity: 0, y: -14 }}
          transition={{ duration: 0.5 }}
        />
        <motion.text x="130" y="76" textAnchor="middle"
          fill="#FF6FAF" fontSize="8.5" fontFamily="sans-serif" fontWeight="700"
          initial={{ opacity: 0 }}
          animate={active ? { opacity: 1 } : { opacity: 0 }}
          transition={{ delay: 0.3 }}
        >MIXED WASTE</motion.text>

        {/* AI Sort machine */}
        <motion.rect x="102" y="102" width="56" height="18" rx="5"
          fill="rgba(255,111,175,0.10)" stroke="rgba(255,111,175,0.4)" strokeWidth="1.4"
          initial={{ opacity: 0 }}
          animate={active ? { opacity: 1 } : { opacity: 0 }}
          transition={{ delay: 0.45 }}
        />
        <motion.text x="130" y="115" textAnchor="middle"
          fill="#FF6FAF" fontSize="7.5" fontFamily="sans-serif" fontWeight="700"
          initial={{ opacity: 0 }}
          animate={active ? { opacity: 1 } : { opacity: 0 }}
          transition={{ delay: 0.5 }}
        >AI SORT</motion.text>

        {STREAMS.map((s, i) => (
          <motion.g key={s.label}>
            {/* Stream line */}
            <motion.path d={`M 130 120 L ${s.x} 194`}
              stroke={s.color} strokeWidth="1.8" strokeDasharray="5 4"
              initial={{ pathLength: 0, opacity: 0 }}
              animate={active ? { pathLength: 1, opacity: 0.85 } : { pathLength: 0, opacity: 0 }}
              transition={{ delay: 0.75 + i * 0.15, duration: 0.55 }}
            />

            {/* Container shell */}
            <motion.rect x={s.x - 17} y="194" width="34" height="52" rx="4"
              fill={`${s.color}10`} stroke={s.color} strokeWidth="1.5"
              initial={{ scaleY: 0, opacity: 0 }} style={{ transformOrigin: `${s.x}px 246px` }}
              animate={active ? { scaleY: 1, opacity: 1 } : { scaleY: 0, opacity: 0 }}
              transition={{ delay: 1.2 + i * 0.14, duration: 0.38 }}
            />

            {/* Container fill */}
            <motion.rect x={s.x - 15} rx="3"
              fill={s.color} opacity="0.32"
              initial={{ height: 0, y: 244 }}
              animate={active ? { height: 44 * (s.fill / 38), y: 244 - 44 * (s.fill / 38) } : { height: 0, y: 244 }}
              transition={{ delay: 1.55 + i * 0.18, duration: 0.65, ease: 'easeOut' }}
              style={{ width: 30 }}
            />

            {/* Label + pct */}
            <motion.text x={s.x} y="260" textAnchor="middle"
              fill={s.color} fontSize="7" fontFamily="sans-serif" fontWeight="700"
              initial={{ opacity: 0 }}
              animate={active ? { opacity: 1 } : { opacity: 0 }}
              transition={{ delay: 1.7 + i * 0.12 }}
            >{s.label}</motion.text>
            <motion.text x={s.x} y="272" textAnchor="middle"
              fill={s.color} fontSize="8" fontFamily="sans-serif" fontWeight="800"
              initial={{ opacity: 0 }}
              animate={active ? { opacity: 1 } : { opacity: 0 }}
              transition={{ delay: 2.1 + i * 0.1 }}
            >{s.fill}%</motion.text>
          </motion.g>
        ))}
      </svg>

      <CounterPill color="#14B8A6" icon="⟳" label="Recyclable" active={active}>
        <AnimCounter from={0} to={58} suffix="% of waste" active={active} />
      </CounterPill>
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════════════
   STEP 5 — Recycling & Revenue
   ═══════════════════════════════════════════════════════════════════════ */
const SPARKLE_POS = [
  [78, 108, '#FF6FAF'], [148, 100, '#14B8A6'], [208, 110, '#9DC08B'],
  [58, 142, '#FF6FAF'], [220, 144, '#14B8A6'], [130, 96, '#9DC08B'],
]

function RecycleIll({ active }) {
  return (
    <div className="relative flex flex-col items-center justify-center w-full h-72">
      <svg viewBox="0 0 280 260" className="w-64 h-60" fill="none">
        <defs>
          <filter id="glow-sage" x="-40%" y="-40%" width="180%" height="180%">
            <feGaussianBlur stdDeviation="5" result="b" />
            <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>

        {/* Ambient floor glow */}
        <ellipse cx="140" cy="248" rx="100" ry="10" fill="#14B8A6" opacity="0.08" />

        {/* Paper roll */}
        <motion.g
          initial={{ opacity: 0, y: 28, scale: 0.65 }} style={{ transformOrigin: '76px 148px' }}
          animate={active ? { opacity: 1, y: 0, scale: 1 } : { opacity: 0, y: 28, scale: 0.65 }}
          transition={{ delay: 0.35, duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
        >
          <ellipse cx="76" cy="154" rx="24" ry="9"
            fill="rgba(255,111,175,0.12)" stroke="#FF6FAF" strokeWidth="1.5" />
          <rect x="52" y="128" width="48" height="26" rx="3"
            fill="rgba(255,111,175,0.08)" stroke="#FF6FAF" strokeWidth="1.5" />
          <ellipse cx="76" cy="128" rx="24" ry="9"
            fill="rgba(255,111,175,0.15)" stroke="#FF6FAF" strokeWidth="1.5" />
          <line x1="76" y1="119" x2="76" y2="163" stroke="#FF6FAF" strokeWidth="0.8" opacity="0.35" />
          <text x="76" y="178" textAnchor="middle"
            fill="#FF6FAF" fontSize="9" fontFamily="sans-serif" fontWeight="700">Paper</text>
        </motion.g>

        {/* Plastic pellets */}
        <motion.g
          initial={{ opacity: 0, y: 28, scale: 0.65 }} style={{ transformOrigin: '140px 143px' }}
          animate={active ? { opacity: 1, y: 0, scale: 1 } : { opacity: 0, y: 28, scale: 0.65 }}
          transition={{ delay: 0.6, duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
        >
          {[[132, 128], [146, 123], [138, 142], [126, 140], [154, 136],
            [132, 156], [147, 152], [122, 132]].map(([cx, cy], i) => (
            <circle key={i} cx={cx} cy={cy} r="7"
              fill="rgba(20,184,166,0.16)" stroke="#14B8A6" strokeWidth="1.2" />
          ))}
          <text x="140" y="178" textAnchor="middle"
            fill="#14B8A6" fontSize="9" fontFamily="sans-serif" fontWeight="700">Plastic</text>
        </motion.g>

        {/* Metal bars */}
        <motion.g
          initial={{ opacity: 0, y: 28, scale: 0.65 }} style={{ transformOrigin: '202px 143px' }}
          animate={active ? { opacity: 1, y: 0, scale: 1 } : { opacity: 0, y: 28, scale: 0.65 }}
          transition={{ delay: 0.85, duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
        >
          {[0, 1, 2].map(i => (
            <rect key={i} x="178" y={122 + i * 14} width="48" height="11" rx="2.5"
              fill="rgba(30,58,138,0.10)" stroke="#1E3A8A" strokeWidth="1.3"
              opacity={1 - i * 0.18} />
          ))}
          <text x="202" y="178" textAnchor="middle"
            fill="#1E3A8A" fontSize="9" fontFamily="sans-serif" fontWeight="700">Metal</text>
        </motion.g>

        {/* Sparkles */}
        {SPARKLE_POS.map(([cx, cy, c], i) => (
          <motion.g key={i}
            style={{ transformOrigin: `${cx}px ${cy}px` }}
            initial={{ opacity: 0, scale: 0 }}
            animate={active ? { opacity: [0, 1, 0], scale: [0, 1.3, 0] } : { opacity: 0 }}
            transition={{ delay: 1.3 + i * 0.18, duration: 0.55, repeat: Infinity, repeatDelay: 2.8 }}
          >
            <line x1={cx - 5} y1={cy} x2={cx + 5} y2={cy} stroke={c} strokeWidth="1.5" strokeLinecap="round" />
            <line x1={cx} y1={cy - 5} x2={cx} y2={cy + 5} stroke={c} strokeWidth="1.5" strokeLinecap="round" />
            <line x1={cx - 3} y1={cy - 3} x2={cx + 3} y2={cy + 3} stroke={c} strokeWidth="1" strokeLinecap="round" />
            <line x1={cx + 3} y1={cy - 3} x2={cx - 3} y2={cy + 3} stroke={c} strokeWidth="1" strokeLinecap="round" />
          </motion.g>
        ))}

        {/* CO2 reduction glow badge */}
        <motion.g
          initial={{ opacity: 0, scale: 0 }} style={{ transformOrigin: '140px 74px' }}
          animate={active ? { opacity: 1, scale: 1 } : { opacity: 0, scale: 0 }}
          transition={{ delay: 1.8, duration: 0.5 }}
        >
          <rect x="82" y="56" width="116" height="34" rx="11"
            fill="rgba(157,192,139,0.18)" stroke="#9DC08B" strokeWidth="1.5" />
          <motion.rect x="82" y="56" width="116" height="34" rx="11"
            fill="none" stroke="#9DC08B" strokeWidth="3" filter="url(#glow-sage)"
            animate={active ? { opacity: [0.5, 1, 0.5] } : { opacity: 0 }}
            transition={{ duration: 1.6, repeat: Infinity, delay: 2.2 }}
          />
          <text x="140" y="78" textAnchor="middle"
            fill="#5C9457" fontSize="11" fontFamily="sans-serif" fontWeight="800">
            CO2 -32,400 kg/yr
          </text>
        </motion.g>
      </svg>

      <CounterPill color="#14B8A6" icon="₹" label="Revenue" active={active}>
        <AnimCounter from={0} to={2.31} suffix=" Cr/yr" active={active} decimals={2} prefix="Rs " />
      </CounterPill>
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════════════
   STEPS CONFIG
   ═══════════════════════════════════════════════════════════════════════ */
const STEPS = [
  {
    step: '01',
    title: 'Waste Generation',
    color: '#FF6FAF',
    Ill: BinIll,
    icon: (
      <svg viewBox="0 0 24 24" className="w-5 h-5" fill="none" stroke="#FF6FAF" strokeWidth="1.8">
        <rect x="3" y="7" width="18" height="14" rx="2" />
        <path d="M8 7V5a2 2 0 014 0v2" />
        <line x1="9" y1="11" x2="9" y2="17" />
        <line x1="15" y1="11" x2="15" y2="17" />
      </svg>
    ),
    text: 'Urban zones generate daily waste influenced by population, activity patterns, and seasonal factors. Smart IoT monitoring tracks bin fill levels in real time, enabling predictive dispatch before overflow occurs.',
  },
  {
    step: '02',
    title: 'Smart Dispatch',
    color: '#14B8A6',
    Ill: DispatchIll,
    icon: (
      <svg viewBox="0 0 24 24" className="w-5 h-5" fill="none" stroke="#14B8A6" strokeWidth="1.8">
        <rect x="1" y="10" width="22" height="10" rx="2" />
        <path d="M16 10V6a2 2 0 00-2-2H8" />
        <circle cx="6" cy="20" r="2" />
        <circle cx="18" cy="20" r="2" />
      </svg>
    ),
    text: 'When predicted fill level crosses threshold, the system dispatches collection vehicles using ML-optimized routes — reducing unnecessary trips, fuel consumption, and operational cost.',
  },
  {
    step: '03',
    title: 'Landfill Arrival',
    color: '#9DC08B',
    Ill: LandfillIll,
    icon: (
      <svg viewBox="0 0 24 24" className="w-5 h-5" fill="none" stroke="#9DC08B" strokeWidth="1.8">
        <path d="M12 2C8 2 4 6 4 10c0 6 8 12 8 12s8-6 8-12c0-4-4-8-8-8z" />
        <circle cx="12" cy="10" r="3" />
      </svg>
    ),
    text: 'Collection routes are optimized to reduce total distance traveled, lowering fuel consumption and carbon emissions. Each successful collection is logged and feeds back into the ML model for continuous improvement.',
  },
  {
    step: '04',
    title: 'Smart Segregation',
    color: '#FF6FAF',
    Ill: SegrIll,
    icon: (
      <svg viewBox="0 0 24 24" className="w-5 h-5" fill="none" stroke="#FF6FAF" strokeWidth="1.8">
        <path d="M12 2l4 8H8L12 2z" />
        <line x1="8" y1="14" x2="4" y2="22" />
        <line x1="12" y1="10" x2="12" y2="22" />
        <line x1="16" y1="14" x2="20" y2="22" />
      </svg>
    ),
    text: 'Collected waste is segregated into organic, plastic, paper, and metal streams using AI-assisted efficiency modeling. Higher segregation rates directly increase recycling revenue and reduce landfill dependency.',
  },
  {
    step: '05',
    title: 'Recycling & Revenue',
    color: '#14B8A6',
    Ill: RecycleIll,
    icon: (
      <svg viewBox="0 0 24 24" className="w-5 h-5" fill="none" stroke="#14B8A6" strokeWidth="1.8">
        <path d="M4 12l3-6h10l3 6" />
        <path d="M8 12v4a4 4 0 008 0v-4" />
        <path d="M4 12h16" />
      </svg>
    ),
    text: 'Recyclable materials generate Rs 2.31 Cr in annual revenue, offsetting 10.9% of total operational expenditure. A 30% improvement in source segregation could push this to Rs 3.0 Cr — demonstrating the economic case for smart waste management.',
  },
]

/* ─── Side progress indicator ─────────────────────────────────────────── */
function ProgressDots({ active, visible }) {
  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={visible ? { opacity: 1, x: 0 } : { opacity: 0, x: 20 }}
      transition={{ duration: 0.4 }}
      className="fixed right-5 top-1/2 -translate-y-1/2 z-50
        flex flex-col items-center gap-3 hidden lg:flex"
    >
      {/* Connecting line */}
      <div className="absolute inset-y-2 left-1/2 -translate-x-1/2 w-px
        bg-gradient-to-b from-[#FF6FAF]/20 via-[#14B8A6]/20 to-[#9DC08B]/20" />

      {STEPS.map((s, i) => (
        <div key={i} className="relative z-10 flex items-center gap-2">
          <motion.div
            animate={{ scale: active === i ? 1.35 : 1 }}
            className="relative w-3 h-3 rounded-full flex items-center justify-center"
            style={{
              background: active === i
                ? `linear-gradient(135deg, ${s.color}, #14B8A6)`
                : 'rgba(43,45,66,0.15)',
            }}
          >
            {active === i && (
              <motion.div
                className="absolute inset-0 rounded-full"
                style={{ border: `1.5px solid ${s.color}` }}
                animate={{ scale: [1, 2.2, 1], opacity: [0.7, 0, 0.7] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              />
            )}
          </motion.div>
          <motion.span
            animate={{ opacity: active === i ? 1 : 0, x: active === i ? 0 : 4 }}
            className="text-[9px] font-bold whitespace-nowrap"
            style={{ color: s.color }}
          >
            {s.step}
          </motion.span>
        </div>
      ))}
    </motion.div>
  )
}

/* ─── Single story step ───────────────────────────────────────────────── */
function StoryStep({ step, title, color, Ill, icon, text, index, onActive }) {
  const ref = useRef(null)
  const inView = useInView(ref, { once: false, margin: '-15% 0px -35% 0px' })

  useEffect(() => {
    if (inView) onActive(index)
  }, [inView, index, onActive])

  const fadeLeft = { hidden: { opacity: 0, x: -40 }, visible: { opacity: 1, x: 0, transition: { duration: 0.7, ease: [0.22, 1, 0.36, 1] } } }
  const fadeRight = { hidden: { opacity: 0, x: 40 }, visible: { opacity: 1, x: 0, transition: { duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: 0.1 } } }

  return (
    <div ref={ref} className="relative min-h-[88vh] flex items-center py-16">
      {/* Ambient gradient orb */}
      <div
        className="absolute inset-0 pointer-events-none"
        style={{
          background: `radial-gradient(ellipse 60% 55% at ${index % 2 === 0 ? '25% 50%' : '75% 50%'}, ${color}08 0%, transparent 70%)`,
        }}
      />

      <div className="max-w-6xl mx-auto px-6 lg:px-16 w-full
        grid lg:grid-cols-2 gap-10 lg:gap-20 items-center">

        {/* ── Left: Illustration ── */}
        <motion.div
          variants={fadeLeft}
          initial="hidden"
          animate={inView ? 'visible' : 'hidden'}
          className="relative"
        >
          {/* Glass illustration frame */}
          <div className="relative glass rounded-3xl p-6 shadow-xl overflow-hidden"
            style={{ boxShadow: `0 20px 60px ${color}14, 0 4px 20px ${color}08` }}>
            {/* Top accent line */}
            <div className="absolute top-0 left-8 right-8 h-[2px] rounded-full"
              style={{ background: `linear-gradient(90deg, transparent, ${color}, transparent)` }} />
            <Ill active={inView} />
          </div>
        </motion.div>

        {/* ── Right: Text card ── */}
        <motion.div
          variants={fadeRight}
          initial="hidden"
          animate={inView ? 'visible' : 'hidden'}
          className="flex flex-col gap-5"
        >
          {/* Step number */}
          <div className="flex items-center gap-3">
            <span className="text-xs font-bold tracking-[0.22em] uppercase"
              style={{ color: `${color}90` }}>
              Step
            </span>
            <span className="font-display text-5xl font-bold leading-none"
              style={{
                background: `linear-gradient(135deg, ${color}25, ${color}08)`,
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
                backgroundClip: 'text',
                textShadow: 'none',
              }}>
              {step}
            </span>
            <div className="flex-1 h-px" style={{ background: `linear-gradient(90deg, ${color}30, transparent)` }} />
          </div>

          {/* Icon + Title */}
          <div className="flex items-start gap-3">
            <div className="mt-0.5 p-2.5 rounded-xl glass-strong border"
              style={{ borderColor: `${color}25`, boxShadow: `0 4px 16px ${color}12` }}>
              <motion.div
                animate={inView ? { scale: [1, 1.12, 1] } : {}}
                transition={{ duration: 2, repeat: Infinity, delay: 0.5 }}
              >
                {icon}
              </motion.div>
            </div>
            <h3 className="font-display text-2xl lg:text-3xl font-bold text-[#0F172A] leading-tight">
              {title}
            </h3>
          </div>

          {/* Body text */}
          <p className="text-[#2B2D42] text-base leading-relaxed max-w-md">
            {text}
          </p>

          {/* Gradient rule */}
          <div className="w-16 h-1 rounded-full"
            style={{ background: `linear-gradient(90deg, ${color}, #14B8A6)` }} />
        </motion.div>
      </div>
    </div>
  )
}

/* ─── CTA buttons ─────────────────────────────────────────────────────── */
function StoryCTA() {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-10% 0px' })

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 32 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
      className="flex flex-col items-center gap-8 py-20 px-6"
    >
      <div className="text-center space-y-3">
        <h3 className="font-display text-2xl lg:text-3xl font-bold text-[#0F172A]">
          See the System in Action
        </h3>
        <p className="text-[#2B2D42]/70 text-base max-w-sm">
          Explore real-time analytics or dive into the methodology behind ClearRoute.
        </p>
      </div>

      <div className="flex flex-wrap gap-4 justify-center">
        <motion.a
          href="http://localhost:8501"
          target="_blank"
          rel="noreferrer"
          whileHover={{ scale: 1.05, boxShadow: '0 20px 44px rgba(255,111,175,0.40)' }}
          whileTap={{ scale: 0.96 }}
          className="px-8 py-3.5 rounded-2xl font-semibold text-white
            bg-gradient-to-r from-[#FF6FAF] to-[#14B8A6]
            shadow-lg shadow-[#FF6FAF]/25 transition-all duration-300"
        >
          View Dashboard →
        </motion.a>

        <motion.button
          whileHover={{ scale: 1.05, boxShadow: '0 12px 32px rgba(20,184,166,0.24)' }}
          whileTap={{ scale: 0.96 }}
          onClick={() => document.getElementById('modules')?.scrollIntoView({ behavior: 'smooth' })}
          className="px-8 py-3.5 rounded-2xl font-semibold text-[#1E3A8A]
            glass border border-[#14B8A6]/30
            hover:bg-white/50 transition-all duration-300"
        >
          View Methodology
        </motion.button>
      </div>
    </motion.div>
  )
}

/* ─── Main export ─────────────────────────────────────────────────────── */
export default function StorySection() {
  const [activeStep, setActiveStep] = useState(0)
  const [replayKey, setReplayKey] = useState(0)
  const sectionRef = useRef(null)
  const sectionInView = useInView(sectionRef, { margin: '-5% 0px -5% 0px' })

  const handleActive = useCallback((i) => setActiveStep(i), [])

  const handleReplay = () => {
    sectionRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    setTimeout(() => setReplayKey(k => k + 1), 700)
  }

  return (
    <section ref={sectionRef} id="story" className="relative overflow-hidden">
      {/* Background gradient strip */}
      <div className="absolute inset-0 pointer-events-none"
        style={{ background: 'linear-gradient(180deg, rgba(255,240,246,0) 0%, rgba(240,253,251,0.35) 50%, rgba(244,250,240,0) 100%)' }} />

      {/* ── Section header ── */}
      <div className="max-w-6xl mx-auto px-6 lg:px-16 pt-20 pb-4 text-center">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-10% 0px' }}
          transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
        >
          <span className="inline-flex items-center gap-2 glass rounded-full px-4 py-1.5
            text-xs font-bold uppercase tracking-[0.18em] text-[#1E3A8A] mb-5">
            <span className="w-1.5 h-1.5 rounded-full bg-[#FF6FAF] animate-pulse" />
            How It Works
          </span>

          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-bold
            text-[#0F172A] leading-tight mb-4">
            The Smart Waste{' '}
            <span className="text-gradient">Journey</span>
          </h2>

          <p className="text-[#2B2D42]/70 text-base lg:text-lg max-w-xl mx-auto leading-relaxed">
            From overflowing bins to recycling revenue — five data-driven stages
            that transform urban waste management.
          </p>
        </motion.div>
      </div>

      {/* Side progress dots */}
      <ProgressDots active={activeStep} visible={sectionInView} />

      {/* ── 5 Story steps ── */}
      {STEPS.map((s, i) => (
        <StoryStep key={`${i}-${replayKey}`} {...s} index={i} onActive={handleActive} />
      ))}

      {/* ── Replay button ── */}
      <div className="flex justify-center pb-4">
        <motion.button
          onClick={handleReplay}
          whileHover={{ scale: 1.04, boxShadow: '0 8px 24px rgba(255,111,175,0.22)' }}
          whileTap={{ scale: 0.96 }}
          className="inline-flex items-center gap-2 glass-strong rounded-xl
            px-5 py-2.5 border border-[#FF6FAF]/20 text-sm font-semibold text-[#1E3A8A]
            hover:bg-white/50 transition-all duration-300"
        >
          <svg viewBox="0 0 20 20" className="w-4 h-4" fill="none" stroke="#FF6FAF" strokeWidth="2">
            <path d="M4 10a6 6 0 0112 0" strokeLinecap="round" />
            <polyline points="16,6 16,10 12,10" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          Replay Story
        </motion.button>
      </div>

      {/* ── CTA ── */}
      <StoryCTA />
    </section>
  )
}
