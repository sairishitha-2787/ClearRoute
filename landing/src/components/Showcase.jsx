import { motion, useInView, useScroll, useTransform } from 'framer-motion'
import { useRef } from 'react'

/* ─── Animated SVG floating icons (replacing emoji) ─────────────── */
const IoTIcon = () => (
  <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
    <motion.circle cx="11" cy="11" r="3" fill="#FF6FAF"
      animate={{ r: [3, 4, 3] }} transition={{ duration: 1.8, repeat: Infinity }} />
    <motion.circle cx="11" cy="11" r="7" stroke="#FF6FAF" strokeWidth="1.2" fill="none"
      animate={{ opacity: [0.8, 0.2, 0.8] }} transition={{ duration: 1.8, repeat: Infinity }} />
    <motion.circle cx="11" cy="11" r="10" stroke="#FF6FAF" strokeWidth="0.8" fill="none"
      animate={{ opacity: [0.4, 0.05, 0.4] }} transition={{ duration: 1.8, repeat: Infinity, delay: 0.3 }} />
  </svg>
)

const BrainIcon = () => (
  <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
    {[[4,7],[11,4],[18,7],[4,15],[11,18],[18,15]].map(([cx,cy], i) => (
      <motion.circle key={i} cx={cx} cy={cy} r="2.2" fill="#14B8A6"
        animate={{ opacity: [0.4, 1, 0.4] }}
        transition={{ duration: 1.5, repeat: Infinity, delay: i * 0.18 }} />
    ))}
    {[[4,7,11,4],[11,4,18,7],[4,15,11,18],[11,18,18,15],[4,7,4,15],[18,7,18,15],[11,4,11,18]].map(([x1,y1,x2,y2],i) => (
      <motion.line key={i} x1={x1} y1={y1} x2={x2} y2={y2}
        stroke="#14B8A6" strokeWidth="1" strokeOpacity="0.5"
        animate={{ strokeOpacity: [0.2, 0.8, 0.2] }}
        transition={{ duration: 2, repeat: Infinity, delay: i * 0.15 }} />
    ))}
  </svg>
)

const MapPinIcon = () => (
  <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
    <motion.path d="M11 2 C7 2 4 5 4 9 C4 14 11 20 11 20 C11 20 18 14 18 9 C18 5 15 2 11 2 Z"
      fill="#9DC08B" animate={{ scale: [1, 1.08, 1] }}
      transition={{ duration: 2, repeat: Infinity }}
      style={{ transformOrigin: '11px 11px' }} />
    <circle cx="11" cy="9" r="3" fill="white" opacity="0.8" />
  </svg>
)

const SignalIcon = () => (
  <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
    {[4, 7, 10].map((r, i) => (
      <motion.circle key={i} cx="11" cy="14" r={r} stroke="#FF6FAF" strokeWidth="1.5" fill="none"
        strokeDasharray="3 3"
        animate={{ opacity: [0.3, 1, 0.3] }}
        transition={{ duration: 1.5, repeat: Infinity, delay: i * 0.3 }} />
    ))}
    <circle cx="11" cy="14" r="2" fill="#FF6FAF" />
  </svg>
)

const BarChartIcon = () => (
  <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
    {[{x:3,h:8,d:0},{x:8,h:13,d:0.2},{x:13,h:10,d:0.4},{x:18,h:16,d:0.6}].map((b,i) => (
      <motion.rect key={i} x={b.x} y={19-b.h} width="4" height={b.h} rx="1.5" fill="#14B8A6"
        animate={{ height: [b.h*0.5, b.h, b.h*0.5], y: [19-b.h*0.5, 19-b.h, 19-b.h*0.5] }}
        transition={{ duration: 2, repeat: Infinity, delay: b.d }} />
    ))}
    <line x1="2" y1="19" x2="20" y2="19" stroke="#14B8A6" strokeWidth="1.5" strokeLinecap="round" />
  </svg>
)

const LeafSmallIcon = () => (
  <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
    <motion.path d="M11 19 Q4 12 7 5 Q13 2 18 8 Q21 14 11 19 Z"
      fill="#9DC08B"
      animate={{ scale: [1, 1.1, 1] }}
      transition={{ duration: 2.5, repeat: Infinity }}
      style={{ transformOrigin: '11px 11px' }} />
    <path d="M11 19 Q10 13 9 7" stroke="white" strokeWidth="1" strokeLinecap="round" fill="none" opacity="0.7" />
  </svg>
)

/* ─── Floating icon config ─────────────────────────────────────────── */
const floatingItems = [
  { Icon: IoTIcon,      label: 'IoT Sensing',        x: '7%',  y: '18%', delay: 0    },
  { Icon: BrainIcon,    label: 'ML Models',          x: '76%', y: '10%', delay: 0.4  },
  { Icon: MapPinIcon,   label: 'Zone Mapping',       x: '86%', y: '62%', delay: 0.7  },
  { Icon: SignalIcon,   label: 'Real-Time Dispatch', x: '4%',  y: '68%', delay: 0.3  },
  { Icon: BarChartIcon, label: 'Cost Analytics',     x: '44%', y: '80%', delay: 0.9  },
  { Icon: LeafSmallIcon,label: 'Carbon Tracking',    x: '60%', y: '15%', delay: 0.5  },
]

/* ─── Metric cards ──────────────────────────────────────────────────── */
const metrics = [
  { value: '0',          label: 'Overflow Events',  Icon: () => (
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
      <motion.circle cx="10" cy="10" r="8" stroke="#9DC08B" strokeWidth="2" fill="none"
        animate={{ scale: [1, 1.08, 1] }} transition={{ duration: 2, repeat: Infinity }} />
      <path d="M6 10 L9 13 L14 7" stroke="#9DC08B" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )},
  { value: '4,58,814', label: 'kg CO₂ Avoided',     Icon: () => (
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
      <motion.path d="M10 17 Q4 11 6 5 Q12 2 16 7 Q18 13 10 17 Z" fill="#9DC08B"
        animate={{ scale: [1, 1.08, 1] }} transition={{ duration: 2.5, repeat: Infinity }}
        style={{ transformOrigin: '10px 10px' }} />
    </svg>
  )},
  { value: 'R² 0.99',   label: 'XGBoost Accuracy',  Icon: () => (
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
      {[2,5,8,11,14,17].map((x,i) => (
        <motion.circle key={i} cx={x} cy={10+Math.sin(i)*5} r="1.5" fill="#14B8A6"
          animate={{ cy: [10+Math.sin(i)*5, 10+Math.sin(i+0.5)*5, 10+Math.sin(i)*5] }}
          transition={{ duration: 1.5, repeat: Infinity, delay: i * 0.15 }} />
      ))}
    </svg>
  )},
  { value: '₹14.57 Cr', label: 'Annual Cost Saved',  Icon: () => (
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
      {[{x:3,h:6},{x:7,h:10},{x:11,h:8},{x:15,h:13}].map((b,i) => (
        <motion.rect key={i} x={b.x} y={17-b.h} width="3.5" height={b.h} rx="1" fill="#FF6FAF"
          animate={{ height: [b.h*0.5, b.h, b.h*0.5] }}
          transition={{ duration: 2, repeat: Infinity, delay: i*0.2 }} />
      ))}
    </svg>
  )},
]

/* ─── Section ──────────────────────────────────────────────────────── */
export default function Showcase() {
  const sectionRef = useRef(null)
  const inView     = useInView(sectionRef, { once: true, margin: '-100px' })
  const { scrollYProgress } = useScroll({ target: sectionRef, offset: ['start end', 'end start'] })
  const y1 = useTransform(scrollYProgress, [0, 1], [28, -28])
  const y2 = useTransform(scrollYProgress, [0, 1], [-18, 18])

  return (
    <section id="showcase" ref={sectionRef} className="relative py-28 px-6 lg:px-16 overflow-hidden">

      {/* Soft pastel gradient panel — dark text friendly */}
      <div className="absolute inset-0 mx-4 rounded-[3rem] -z-10
        bg-gradient-to-br from-[#FF6FAF]/12 via-[#14B8A6]/10 to-[#9DC08B]/12" />
      <div className="absolute inset-0 mx-4 rounded-[3rem] -z-10 glass" />

      {/* Parallax accent orbs */}
      <motion.div style={{ y: y1 }}
        className="absolute top-8 left-1/4 w-72 h-72 rounded-full
          bg-gradient-to-br from-[#FF6FAF]/10 to-[#14B8A6]/10 blur-3xl pointer-events-none" />
      <motion.div style={{ y: y2 }}
        className="absolute bottom-8 right-1/4 w-56 h-56 rounded-full
          bg-gradient-to-br from-[#9DC08B]/10 to-[#FF6FAF]/10 blur-3xl pointer-events-none" />

      {/* Floating icon chips */}
      {floatingItems.map((it, i) => (
        <motion.div
          key={it.label}
          initial={{ opacity: 0, scale: 0.7 }}
          animate={inView ? { opacity: 1, scale: 1 } : {}}
          transition={{ duration: 0.5, delay: it.delay }}
          style={{ position: 'absolute', left: it.x, top: it.y }}
          className="hidden lg:flex items-center gap-2 px-3 py-2 rounded-xl
            glass border border-[#FF6FAF]/20 text-[#1E3A8A]
            shadow-sm select-none pointer-events-none"
        >
          <motion.span
            animate={{ y: [0, -5, 0] }}
            transition={{ duration: 2.5 + i * 0.3, repeat: Infinity, ease: 'easeInOut' }}
          >
            <it.Icon />
          </motion.span>
          <span className="text-xs font-semibold whitespace-nowrap">{it.label}</span>
        </motion.div>
      ))}

      {/* Central content */}
      <div className="relative max-w-3xl mx-auto text-center">
        <motion.span
          initial={{ opacity: 0, y: 20 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.6 }}
          className="inline-block text-xs font-bold uppercase tracking-[0.2em] text-[#14B8A6] mb-5"
        >
          Vision &amp; Impact
        </motion.span>

        <motion.h2
          initial={{ opacity: 0, y: 30 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.7, delay: 0.1 }}
          className="font-display text-3xl sm:text-4xl lg:text-5xl font-bold text-[#0F172A] mb-6 leading-tight"
        >
          Data-Driven Sustainability
          <span className="block text-gradient">for Smart Cities</span>
        </motion.h2>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.7, delay: 0.2 }}
          className="text-[#2B2D42]/80 text-base lg:text-lg leading-relaxed mb-12 max-w-xl mx-auto"
        >
          ClearRoute demonstrates how AI-powered dispatch, predictive analytics,
          and rigorous techno-economic modelling can transform municipal waste
          operations — reducing costs, emissions, and service failures simultaneously.
        </motion.p>

        {/* Metric cards */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.7, delay: 0.35 }}
          className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-10"
        >
          {metrics.map((m) => (
            <motion.div
              key={m.label}
              whileHover={{ scale: 1.05, boxShadow: '0 12px 32px rgba(255,111,175,0.18)' }}
              className="glass-strong rounded-2xl p-4 text-center
                border border-[#FF6FAF]/15 hover:border-[#FF6FAF]/30 transition-all duration-300"
            >
              <div className="flex justify-center mb-1.5"><m.Icon /></div>
              <div className="font-display font-bold text-[#0F172A] text-lg leading-tight">{m.value}</div>
              <div className="text-[#2B2D42]/65 text-xs mt-1">{m.label}</div>
            </motion.div>
          ))}
        </motion.div>

        {/* CTA */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={inView ? { opacity: 1 } : {}}
          transition={{ duration: 0.7, delay: 0.5 }}
        >
          <motion.a
            href="http://localhost:8501"
            target="_blank"
            rel="noreferrer"
            whileHover={{
              scale: 1.06,
              boxShadow: '0 18px 48px rgba(255,111,175,0.35)',
            }}
            whileTap={{ scale: 0.96 }}
            className="inline-block px-8 py-4 rounded-2xl font-semibold text-white
              bg-gradient-to-r from-[#FF6FAF] to-[#14B8A6]
              shadow-lg shadow-[#FF6FAF]/30 transition-all duration-300"
          >
            Open Interactive Dashboard →
          </motion.a>
        </motion.div>
      </div>
    </section>
  )
}
