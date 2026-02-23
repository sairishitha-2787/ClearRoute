import { motion } from 'framer-motion'

/* ─── Animated SVG: Abstract AI orb paths inside the sphere ──────── */
function SphereInner() {
  return (
    <svg viewBox="0 0 200 200" className="absolute inset-0 w-full h-full opacity-30">
      <motion.path
        d="M 30 100 Q 100 30 170 100 Q 100 170 30 100"
        stroke="white" strokeWidth="1.5" fill="none"
        animate={{ pathLength: [0, 1, 0] }}
        transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
      />
      <motion.path
        d="M 100 30 Q 170 100 100 170 Q 30 100 100 30"
        stroke="white" strokeWidth="1" fill="none"
        animate={{ pathLength: [0, 1, 0] }}
        transition={{ duration: 5, repeat: Infinity, ease: 'easeInOut', delay: 1 }}
      />
      <motion.circle cx="100" cy="100" r="40"
        stroke="white" strokeWidth="1" fill="none" strokeDasharray="8 6"
        animate={{ rotate: 360 }}
        transition={{ duration: 12, repeat: Infinity, ease: 'linear' }}
        style={{ transformOrigin: '100px 100px' }}
      />
    </svg>
  )
}

/* ─── Floating 3-D Sphere — pink / teal / sage palette ───────────── */
function FloatingSphere() {
  return (
    <div className="relative w-64 h-64 sm:w-80 sm:h-80 lg:w-[420px] lg:h-[420px] select-none">

      {/* Outer ambient glow */}
      <div className="absolute inset-0 scale-[1.35] rounded-full
        bg-gradient-to-br from-[#FF6FAF]/30 via-[#14B8A6]/20 to-[#9DC08B]/30 blur-3xl" />

      {/* Main sphere body */}
      <motion.div
        animate={{ y: [0, -22, 0] }}
        transition={{ duration: 5.5, repeat: Infinity, ease: 'easeInOut' }}
        className="absolute inset-0 rounded-full overflow-hidden
          bg-gradient-to-br from-[#FF6FAF] via-[#14B8A6] to-[#9DC08B]
          shadow-2xl shadow-[#FF6FAF]/40"
      >
        <SphereInner />
        {/* Specular highlights */}
        <div className="absolute top-7 left-9 w-32 h-24 rounded-full bg-white/35 blur-2xl" />
        <div className="absolute top-5 left-12 w-14 h-8 rounded-full bg-white/55 blur-md" />
        <div className="absolute bottom-0 left-0 right-0 h-1/3 bg-gradient-to-t from-[#0F172A]/20 to-transparent" />
      </motion.div>

      {/* Orbiting ring 1 */}
      <motion.div
        animate={{ rotateZ: 360 }}
        transition={{ duration: 18, repeat: Infinity, ease: 'linear' }}
        className="absolute inset-[-18px] rounded-full border-2 border-[#FF6FAF]/30"
        style={{ transform: 'rotateX(72deg)' }}
      />
      {/* Orbiting ring 2 */}
      <motion.div
        animate={{ rotateZ: -360 }}
        transition={{ duration: 28, repeat: Infinity, ease: 'linear' }}
        className="absolute inset-[-36px] rounded-full border border-[#14B8A6]/20"
        style={{ transform: 'rotateX(65deg) rotateY(20deg)' }}
      />

      {/* Satellite orb — top right */}
      <motion.div
        animate={{ y: [0, -14, 0], x: [0, 7, 0] }}
        transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut', delay: 0.6 }}
        className="absolute -top-3 right-2 w-14 h-14 rounded-full
          bg-gradient-to-br from-[#FF6FAF] to-[#14B8A6]
          shadow-lg shadow-[#FF6FAF]/50"
      >
        <div className="absolute top-2 left-2 w-5 h-4 rounded-full bg-white/45 blur-sm" />
      </motion.div>

      {/* Satellite orb — bottom left */}
      <motion.div
        animate={{ y: [0, 13, 0], x: [0, -7, 0] }}
        transition={{ duration: 5.5, repeat: Infinity, ease: 'easeInOut', delay: 1.8 }}
        className="absolute -bottom-3 left-2 w-10 h-10 rounded-full
          bg-gradient-to-br from-[#14B8A6] to-[#9DC08B]
          shadow-lg shadow-[#14B8A6]/50"
      >
        <div className="absolute top-1.5 left-1.5 w-4 h-3 rounded-full bg-white/45 blur-sm" />
      </motion.div>

      {/* Ribbon — right */}
      <motion.div
        animate={{ rotateZ: [0, 12, 0, -12, 0], x: [0, 10, 0] }}
        transition={{ duration: 6, repeat: Infinity, ease: 'easeInOut', delay: 1 }}
        className="absolute -right-12 top-[38%] w-20 h-[14px] rounded-full
          bg-gradient-to-r from-[#FF6FAF]/65 to-[#14B8A6]/65 blur-[2px]"
      />
      {/* Ribbon — left */}
      <motion.div
        animate={{ rotateZ: [0, -10, 0, 10, 0], x: [0, -8, 0] }}
        transition={{ duration: 7, repeat: Infinity, ease: 'easeInOut', delay: 2.5 }}
        className="absolute -left-10 top-[60%] w-16 h-[10px] rounded-full
          bg-gradient-to-r from-[#9DC08B]/65 to-[#14B8A6]/65 blur-[2px]"
      />

      {/* Floating dots */}
      {[
        { top: '12%',  left: '-14%', w: 'w-3 h-3', delay: 0.5, from: '#FF6FAF', to: '#14B8A6' },
        { top: '72%',  left: '87%',  w: 'w-4 h-4', delay: 1.2, from: '#14B8A6', to: '#9DC08B' },
        { top: '88%',  left: '18%',  w: 'w-2 h-2', delay: 2,   from: '#9DC08B', to: '#FF6FAF' },
        { top: '8%',   left: '62%',  w: 'w-3 h-3', delay: 0.8, from: '#FF6FAF', to: '#9DC08B' },
      ].map((d, i) => (
        <motion.div
          key={i}
          animate={{ y: [0, -10, 0] }}
          transition={{ duration: 3.5 + i * 0.4, repeat: Infinity, ease: 'easeInOut', delay: d.delay }}
          className={`absolute ${d.w} rounded-full shadow-md`}
          style={{
            top: d.top, left: d.left,
            background: `linear-gradient(135deg, ${d.from}, ${d.to})`,
          }}
        />
      ))}
    </div>
  )
}

/* ─── Hero ────────────────────────────────────────────────────────── */
const stats = [
  { value: '69%',        label: 'Trip Reduction'  },
  { value: '₹14.57 Cr',  label: 'Annual Savings'  },
  { value: '80 Zones',   label: 'Simulated'        },
]

const container = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.11 } },
}
const item = {
  hidden:  { opacity: 0, y: 26 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.7, ease: [0.22, 1, 0.36, 1] } },
}

export default function Hero() {
  return (
    <section className="relative min-h-[92vh] flex items-center px-6 lg:px-16 pt-10 pb-14">
      <div className="max-w-7xl mx-auto w-full grid lg:grid-cols-2 gap-14 items-center">

        {/* ── Left ── */}
        <motion.div variants={container} initial="hidden" animate="visible">

          {/* Badge */}
          <motion.div variants={item} className="mb-6 inline-flex">
            <span className="glass rounded-full px-4 py-1.5 inline-flex items-center gap-2
              text-sm text-[#1E3A8A] font-semibold">
              <span className="w-2 h-2 rounded-full bg-[#14B8A6] animate-pulse shadow shadow-teal-300" />
              Research Project · Woxsen University · 2025
            </span>
          </motion.div>

          {/* Title */}
          <motion.h1
            variants={item}
            className="font-display text-4xl sm:text-5xl lg:text-6xl font-bold leading-[1.08] text-[#0F172A] mb-3"
          >
            Techno-Economic{' '}
            <span className="text-gradient block">Smart Waste</span>
            Management
          </motion.h1>

          {/* Sub-label */}
          <motion.p variants={item}
            className="text-xs font-bold uppercase tracking-[0.2em] text-[#14B8A6] mb-5">
            Using IoT &amp; Machine Learning
          </motion.p>

          {/* Description */}
          <motion.p variants={item}
            className="text-[#2B2D42] text-base lg:text-lg leading-relaxed mb-8 max-w-lg">
            This project simulates and evaluates smart waste management systems
            using realistic data modeling. It integrates machine learning, route
            optimization, and environmental impact analysis to assess operational
            efficiency, cost savings, and emission reduction — providing a
            data-driven framework for sustainable urban waste management.
          </motion.p>

          {/* CTA buttons */}
          <motion.div variants={item} className="flex flex-wrap gap-4 mb-10">
            <motion.a
              href="http://localhost:8501"
              target="_blank"
              rel="noreferrer"
              whileHover={{ scale: 1.05, boxShadow: '0 18px 40px rgba(255,111,175,0.38)' }}
              whileTap={{ scale: 0.96 }}
              className="px-7 py-3.5 rounded-2xl font-semibold text-white
                bg-gradient-to-r from-[#FF6FAF] to-[#14B8A6]
                shadow-lg shadow-[#FF6FAF]/30 transition-all duration-300"
            >
              Explore Dashboard →
            </motion.a>
            <motion.button
              whileHover={{ scale: 1.05, boxShadow: '0 12px 30px rgba(20,184,166,0.22)' }}
              whileTap={{ scale: 0.96 }}
              onClick={() => document.getElementById('modules')?.scrollIntoView({ behavior: 'smooth' })}
              className="px-7 py-3.5 rounded-2xl font-semibold text-[#1E3A8A]
                glass border border-[#14B8A6]/30
                hover:bg-white/50 transition-all duration-300"
            >
              View Methodology
            </motion.button>
          </motion.div>

          {/* Stats */}
          <motion.div
            variants={item}
            className="flex flex-wrap gap-8 pt-6 border-t border-[#FF6FAF]/15"
          >
            {stats.map((s) => (
              <div key={s.label}>
                <div className="text-2xl font-bold font-display text-[#0F172A]">{s.value}</div>
                <div className="text-xs text-[#2B2D42]/70 mt-0.5">{s.label}</div>
              </div>
            ))}
          </motion.div>
        </motion.div>

        {/* ── Right: Sphere ── */}
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.9, delay: 0.3, ease: [0.22, 1, 0.36, 1] }}
          className="flex justify-center items-center"
        >
          <FloatingSphere />
        </motion.div>
      </div>

      {/* Scroll hint */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1.5 }}
        className="absolute bottom-6 left-1/2 -translate-x-1/2 flex flex-col items-center gap-1.5"
      >
        <span className="text-xs text-[#2B2D42]/50 font-medium tracking-widest uppercase">Scroll</span>
        <motion.div
          animate={{ y: [0, 6, 0] }}
          transition={{ duration: 1.4, repeat: Infinity, ease: 'easeInOut' }}
          className="w-0.5 h-7 rounded-full bg-gradient-to-b from-[#FF6FAF]/60 to-transparent"
        />
      </motion.div>
    </section>
  )
}
