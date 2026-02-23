import { motion, useInView } from 'framer-motion'
import { useRef } from 'react'

/* ─── Animated SVG Icons ─────────────────────────────────────────── */

/** 1. Waste Data Simulation — stacked database cylinders */
const DataSimIcon = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
    <motion.ellipse cx="18" cy="9" rx="13" ry="4.5"
      fill="#FF6FAF" animate={{ scaleX: [1, 1.06, 1] }}
      transition={{ duration: 2.4, repeat: Infinity, ease: 'easeInOut' }} />
    <rect x="5" y="9" width="26" height="9" fill="#FF6FAF" opacity="0.75" />
    <motion.ellipse cx="18" cy="18" rx="13" ry="4.5"
      fill="#FF6FAF" opacity="0.85" animate={{ scaleX: [1, 1.04, 1] }}
      transition={{ duration: 2.8, repeat: Infinity, ease: 'easeInOut', delay: 0.4 }} />
    <rect x="5" y="18" width="26" height="9" fill="#FF6FAF" opacity="0.5" />
    <motion.ellipse cx="18" cy="27" rx="13" ry="4.5"
      fill="#FF6FAF" opacity="0.65" animate={{ scaleX: [1, 1.07, 1] }}
      transition={{ duration: 3.2, repeat: Infinity, ease: 'easeInOut', delay: 0.8 }} />
  </svg>
)

/** 2. AI-Based Prediction — neural network nodes */
const AIIcon = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
    {/* Connections */}
    {[
      ['6','10','18','6'], ['6','26','18','18'], ['6','18','18','6'],
      ['18','6','30','10'], ['18','18','30','26'], ['18','6','30','26'],
    ].map(([x1,y1,x2,y2], i) => (
      <motion.line key={i} x1={x1} y1={y1} x2={x2} y2={y2}
        stroke="#14B8A6" strokeWidth="1.4" strokeOpacity="0.5"
        animate={{ strokeOpacity: [0.3, 0.9, 0.3] }}
        transition={{ duration: 2, repeat: Infinity, delay: i * 0.25 }} />
    ))}
    {/* Nodes */}
    {[['6','10'],['6','18'],['6','26'],['18','6'],['18','18'],['30','10'],['30','26']].map(([cx,cy], i) => (
      <motion.circle key={i} cx={cx} cy={cy} r="4"
        fill="#14B8A6" animate={{ r: [3.5, 5, 3.5] }}
        transition={{ duration: 2.2, repeat: Infinity, delay: i * 0.2 }} />
    ))}
  </svg>
)

/** 3. Smart Dispatch — truck with speed lines */
const TruckIcon = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
    {/* Speed lines */}
    {[10, 15, 20].map((y, i) => (
      <motion.line key={i} x1="2" y1={y} x2="10" y2={y}
        stroke="#14B8A6" strokeWidth="2" strokeLinecap="round"
        animate={{ x1: [2, 6, 2], opacity: [0.3, 1, 0.3] }}
        transition={{ duration: 1.2, repeat: Infinity, delay: i * 0.2 }} />
    ))}
    {/* Truck body */}
    <rect x="10" y="12" width="18" height="12" rx="2" fill="#14B8A6" />
    {/* Cab */}
    <path d="M28 16 L33 16 L33 24 L28 24 Z" fill="#14B8A6" opacity="0.85" />
    <path d="M28 16 L32 16 L32 20 L28 20 Z" fill="white" opacity="0.35" rx="1" />
    {/* Wheels */}
    <motion.circle cx="15" cy="25" r="3.5" fill="#0F172A"
      animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
      style={{ transformOrigin: '15px 25px' }} />
    <motion.circle cx="28" cy="25" r="3.5" fill="#0F172A"
      animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
      style={{ transformOrigin: '28px 25px' }} />
    <circle cx="15" cy="25" r="1.5" fill="#14B8A6" />
    <circle cx="28" cy="25" r="1.5" fill="#14B8A6" />
  </svg>
)

/** 4. Techno-Economic Analysis — growing bar chart */
const ChartIcon = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
    <line x1="5" y1="30" x2="32" y2="30" stroke="#FF6FAF" strokeWidth="2" strokeLinecap="round" />
    {[
      { x: 8, h: 10, delay: 0 },
      { x: 15, h: 16, delay: 0.15 },
      { x: 22, h: 12, delay: 0.3 },
      { x: 29, h: 20, delay: 0.45 },
    ].map((b, i) => (
      <motion.rect key={i} x={b.x} y={30 - b.h} width="5" height={b.h}
        rx="2" fill="#FF6FAF"
        animate={{ height: [b.h * 0.5, b.h, b.h * 0.5], y: [30 - b.h * 0.5, 30 - b.h, 30 - b.h * 0.5] }}
        transition={{ duration: 2.5, repeat: Infinity, delay: b.delay, ease: 'easeInOut' }} />
    ))}
  </svg>
)

/** 5. CO₂ Emission Modeling — leaf with pulse */
const LeafIcon = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
    <motion.path
      d="M 18 30 Q 5 18 10 8 Q 20 4 28 12 Q 32 22 18 30 Z"
      fill="#9DC08B"
      animate={{ scale: [1, 1.07, 1] }}
      transition={{ duration: 2.5, repeat: Infinity, ease: 'easeInOut' }}
      style={{ transformOrigin: '18px 17px' }}
    />
    {/* Vein */}
    <motion.path d="M 18 30 Q 16 20 14 12" stroke="white" strokeWidth="1.4"
      strokeLinecap="round" fill="none"
      animate={{ pathLength: [0, 1, 1] }}
      transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut' }} />
    {/* Small cloud */}
    <motion.circle cx="26" cy="9" r="4" fill="#14B8A6" opacity="0.6"
      animate={{ y: [0, -3, 0], opacity: [0.4, 0.8, 0.4] }}
      transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }} />
    <motion.circle cx="30" cy="10" r="3" fill="#14B8A6" opacity="0.5"
      animate={{ y: [0, -3, 0], opacity: [0.3, 0.7, 0.3] }}
      transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut', delay: 0.3 }} />
  </svg>
)

/** 6. Revenue from Recycling — recycle arrows */
const RecycleIcon = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
    <motion.path
      d="M18 6 L24 14 L20 14 Q20 22 14 24 L12 20 Q17 18 17 14 L13 14 Z"
      fill="#14B8A6"
      animate={{ rotate: [0, 360] }}
      transition={{ duration: 6, repeat: Infinity, ease: 'linear' }}
      style={{ transformOrigin: '18px 18px' }}
    />
    <motion.path
      d="M18 6 L24 14 L20 14 Q20 22 14 24 L12 20 Q17 18 17 14 L13 14 Z"
      fill="#9DC08B" opacity="0.7"
      animate={{ rotate: [120, 480] }}
      transition={{ duration: 6, repeat: Infinity, ease: 'linear' }}
      style={{ transformOrigin: '18px 18px' }}
    />
    <motion.path
      d="M18 6 L24 14 L20 14 Q20 22 14 24 L12 20 Q17 18 17 14 L13 14 Z"
      fill="#FF6FAF" opacity="0.6"
      animate={{ rotate: [240, 600] }}
      transition={{ duration: 6, repeat: Infinity, ease: 'linear' }}
      style={{ transformOrigin: '18px 18px' }}
    />
    <circle cx="18" cy="18" r="4" fill="white" opacity="0.85" />
    <circle cx="18" cy="18" r="2" fill="#14B8A6" />
  </svg>
)

/* ─── Module data ─────────────────────────────────────────────────── */
const modules = [
  {
    Icon: DataSimIcon,
    title: 'Waste Data Simulation',
    desc: 'Realistic zone-level waste generation modeling with seasonal patterns, festival spikes, and weather-driven variability across 80 Hyderabad zones.',
    accentFrom: '#FF6FAF',
    accentTo:   '#FF6FAF',
    bg:         'from-[#FF6FAF]/8 to-[#FF6FAF]/4',
    border:     'border-[#FF6FAF]/25',
    tag:        'Module 01',
  },
  {
    Icon: AIIcon,
    title: 'AI-Based Prediction',
    desc: 'XGBoost, Random Forest, and Linear Regression models forecast bin fill levels and waste trends across daily, weekly, and monthly horizons.',
    accentFrom: '#14B8A6',
    accentTo:   '#14B8A6',
    bg:         'from-[#14B8A6]/8 to-[#14B8A6]/4',
    border:     'border-[#14B8A6]/25',
    tag:        'Module 02',
  },
  {
    Icon: TruckIcon,
    title: 'Smart Dispatch Optimization',
    desc: 'Collection triggered only when AI-predicted fill levels exceed the optimal threshold — cutting fleet dispatches by 69% with zero overflow events.',
    accentFrom: '#14B8A6',
    accentTo:   '#9DC08B',
    bg:         'from-[#9DC08B]/8 to-[#14B8A6]/4',
    border:     'border-[#9DC08B]/25',
    tag:        'Module 03',
  },
  {
    Icon: ChartIcon,
    title: 'Techno-Economic Analysis',
    desc: 'Rigorous cost, fuel, and operational efficiency evaluation showing ₹14.57 Cr annual savings against the static scheduling baseline.',
    accentFrom: '#FF6FAF',
    accentTo:   '#14B8A6',
    bg:         'from-[#FF6FAF]/8 to-[#14B8A6]/4',
    border:     'border-[#FF6FAF]/20',
    tag:        'Module 04',
  },
  {
    Icon: LeafIcon,
    title: 'CO₂ Emission Modeling',
    desc: 'Environmental impact assessment derived from fuel consumption data. AI dispatch avoids 4,58,814 kg of CO₂ emissions annually across all zones.',
    accentFrom: '#9DC08B',
    accentTo:   '#14B8A6',
    bg:         'from-[#9DC08B]/8 to-[#9DC08B]/4',
    border:     'border-[#9DC08B]/25',
    tag:        'Module 05',
  },
  {
    Icon: RecycleIcon,
    title: 'Revenue from Recycling',
    desc: 'Material recovery and revenue forecasting model. A 30% improvement in source segregation unlocks ₹69.4 L in additional annual revenue.',
    accentFrom: '#14B8A6',
    accentTo:   '#FF6FAF',
    bg:         'from-[#14B8A6]/8 to-[#FF6FAF]/4',
    border:     'border-[#14B8A6]/20',
    tag:        'Module 06',
  },
]

/* ─── Card ────────────────────────────────────────────────────────── */
function ModuleCard({ mod, index }) {
  const ref    = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 44 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay: (index % 3) * 0.1, ease: [0.22, 1, 0.36, 1] }}
      whileHover={{ y: -7, rotateX: 3, rotateY: -3, scale: 1.02 }}
      style={{ transformStyle: 'preserve-3d', perspective: 1000 }}
      className={`group relative p-6 rounded-2xl glass border ${mod.border}
        bg-gradient-to-br ${mod.bg} cursor-default
        hover:shadow-xl transition-all duration-300`}
    >
      {/* Subtle inner glow on hover */}
      <div className="absolute inset-0 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none"
        style={{ boxShadow: `inset 0 0 30px ${mod.accentFrom}18` }} />

      {/* Tag chip */}
      <span className="absolute top-4 right-4 text-[10px] font-bold uppercase tracking-widest
        text-[#2B2D42]/60 glass px-2.5 py-1 rounded-full border border-white/40">
        {mod.tag}
      </span>

      {/* Animated SVG icon with glow on hover */}
      <motion.div
        whileHover={{ scale: 1.12 }}
        transition={{ type: 'spring', stiffness: 400, damping: 18 }}
        className="w-14 h-14 rounded-xl glass flex items-center justify-center mb-4
          shadow-sm group-hover:shadow-md transition-shadow duration-300"
        style={{
          background: `linear-gradient(135deg, ${mod.accentFrom}18, ${mod.accentTo}10)`,
          border: `1px solid ${mod.accentFrom}30`,
        }}
      >
        <mod.Icon />
      </motion.div>

      <h3 className="font-display font-bold text-[#0F172A] text-lg mb-2 leading-snug">
        {mod.title}
      </h3>
      <p className="text-[#2B2D42]/75 text-sm leading-relaxed">
        {mod.desc}
      </p>

      {/* Bottom accent line */}
      <div className="absolute bottom-0 left-6 right-6 h-[2px] rounded-full opacity-0
        group-hover:opacity-40 transition-opacity duration-300"
        style={{ background: `linear-gradient(90deg, ${mod.accentFrom}, ${mod.accentTo})` }} />
    </motion.div>
  )
}

/* ─── Section ─────────────────────────────────────────────────────── */
export default function Modules() {
  const hRef   = useRef(null)
  const hView  = useInView(hRef, { once: true, margin: '-80px' })

  return (
    <section id="modules" className="relative py-24 px-6 lg:px-16">
      <div className="absolute inset-0 -z-10 bg-gradient-to-b from-transparent via-white/20 to-transparent" />

      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          ref={hRef}
          initial={{ opacity: 0, y: 30 }}
          animate={hView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.7 }}
          className="text-center mb-16"
        >
          <span className="inline-block text-xs font-bold uppercase tracking-[0.2em] text-[#FF6FAF] mb-3">
            System Architecture
          </span>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-bold text-[#0F172A] mb-4">
            Six Analytical{' '}
            <span className="text-gradient">Modules</span>
          </h2>
          <p className="text-[#2B2D42]/70 max-w-xl mx-auto text-base leading-relaxed">
            Each module builds upon the last — from raw data simulation to
            revenue optimisation — forming a complete smart-city evaluation pipeline.
          </p>
        </motion.div>

        {/* Cards */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {modules.map((mod, i) => (
            <ModuleCard key={mod.title} mod={mod} index={i} />
          ))}
        </div>
      </div>
    </section>
  )
}
