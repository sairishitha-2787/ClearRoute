import { motion, useInView } from 'framer-motion'
import { useRef } from 'react'

/* ─── Inline SVG tech icons ──────────────────────────────────────── */
const PythonIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <path fill="#3572A5" d="M24 3.5c-6.3 0-5.9 2.7-5.9 2.7V9h6v1H12.7S7 9.4 7 16c0 6.6 4.1 6.4 4.1 6.4h2.5v-3c0-3.7 3.2-3.5 3.2-3.5h8.4s3-.1 3-3V6.7S28.9 3.5 24 3.5zM20 7.5a1 1 0 110 2 1 1 0 010-2z"/>
    <path fill="#FFDE57" d="M24 44.5c6.3 0 5.9-2.7 5.9-2.7V39h-6v-1h11.4s5.7.6 5.7-6-4.1-6.4-4.1-6.4h-2.5v3c0 3.7-3.2 3.5-3.2 3.5h-8.4s-3 .1-3 3v5.7s-.6 3.2 4.2 3.2zM28 40.5a1 1 0 110-2 1 1 0 010 2z"/>
  </svg>
)

const PandasIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <rect x="10" y="6"  width="8" height="36" rx="3" fill="#130654"/>
    <rect x="30" y="6"  width="8" height="36" rx="3" fill="#E70488"/>
    <rect x="10" y="18" width="28" height="8" rx="3" fill="#130654" opacity="0.6"/>
    <rect x="10" y="28" width="28" height="8" rx="3" fill="#E70488"  opacity="0.5"/>
  </svg>
)

const SklearnIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <circle cx="24" cy="24" r="18" fill="#F7931E" opacity="0.15"/>
    <path d="M14 30 Q24 10 34 30" stroke="#F7931E" strokeWidth="3" fill="none" strokeLinecap="round"/>
    <circle cx="14" cy="30" r="3" fill="#F7931E"/>
    <circle cx="34" cy="30" r="3" fill="#3499CD"/>
    <circle cx="24" cy="18" r="3" fill="#F7931E"/>
    <path d="M12 32h24" stroke="#3499CD" strokeWidth="2.5" strokeLinecap="round"/>
  </svg>
)

const XGBoostIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <rect x="6"  y="28" width="8" height="14" rx="2" fill="#14B8A6"/>
    <rect x="20" y="18" width="8" height="24" rx="2" fill="#0d9488"/>
    <rect x="34" y="10" width="8" height="32" rx="2" fill="#0F172A"/>
    <polyline points="10,28 24,18 38,10" stroke="#FF6FAF" strokeWidth="2.5"
      fill="none" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
)

const FoliumIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <path d="M24 6C16.3 6 10 12.3 10 20c0 11 14 26 14 26s14-15 14-26c0-7.7-6.3-14-14-14z" fill="#9DC08B"/>
    <circle cx="24" cy="20" r="5" fill="white"/>
  </svg>
)

const ReactIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <ellipse cx="24" cy="24" rx="20" ry="8" stroke="#61DAFB" strokeWidth="2.2" fill="none"/>
    <ellipse cx="24" cy="24" rx="20" ry="8" stroke="#61DAFB" strokeWidth="2.2" fill="none" transform="rotate(60 24 24)"/>
    <ellipse cx="24" cy="24" rx="20" ry="8" stroke="#61DAFB" strokeWidth="2.2" fill="none" transform="rotate(120 24 24)"/>
    <circle cx="24" cy="24" r="3" fill="#61DAFB"/>
  </svg>
)

const TailwindIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <path fill="#38BDF8" d="M24 10c-5.3 0-8.7 2.7-10 8 2-2.7 4.3-3.7 7-3 1.5.4 2.6 1.5 3.8 2.8 2 2.1 4.3 4.5 9.2 4.5 5.3 0 8.7-2.7 10-8-2 2.7-4.3 3.7-7 3-1.5-.4-2.6-1.5-3.8-2.8C31.2 12.4 28.9 10 24 10zm-10 14c-5.3 0-8.7 2.7-10 8 2-2.7 4.3-3.7 7-3 1.5.4 2.6 1.5 3.8 2.8 2 2.1 4.3 4.5 9.2 4.5 5.3 0 8.7-2.7 10-8-2 2.7-4.3 3.7-7 3-1.5-.4-2.6-1.5-3.8-2.8-2-2.1-4.3-4.5-9.2-4.5z"/>
  </svg>
)

const StreamlitIcon = () => (
  <svg viewBox="0 0 48 48" className="w-7 h-7">
    <motion.path d="M24 8 L40 36 L8 36 Z" fill="#FF6FAF" opacity="0.85"
      animate={{ rotate: [0, 5, -5, 0] }} transition={{ duration: 4, repeat: Infinity }} />
    <motion.path d="M24 16 L36 38 L12 38 Z" fill="#FF4B8B" opacity="0.5"
      animate={{ rotate: [0, -5, 5, 0] }} transition={{ duration: 4, repeat: Infinity, delay: 0.5 }} />
  </svg>
)

const technologies = [
  { icon: <PythonIcon />,   name: 'Python',       desc: 'Core language',       border: 'border-blue-200/40',    glow: 'rgba(53,114,165,0.3)'    },
  { icon: <PandasIcon />,   name: 'Pandas & NumPy',desc: 'Data processing',    border: 'border-purple-200/40',  glow: 'rgba(231,4,136,0.25)'    },
  { icon: <SklearnIcon />,  name: 'Scikit-learn', desc: 'ML pipeline',         border: 'border-orange-200/40',  glow: 'rgba(247,147,30,0.3)'    },
  { icon: <XGBoostIcon />,  name: 'XGBoost',      desc: 'Prediction engine',   border: 'border-[#14B8A6]/40',   glow: 'rgba(20,184,166,0.3)'    },
  { icon: <FoliumIcon />,   name: 'Folium',       desc: 'Zone visualisation',  border: 'border-[#9DC08B]/40',   glow: 'rgba(157,192,139,0.3)'   },
  { icon: <ReactIcon />,    name: 'React',         desc: 'Dashboard UI',       border: 'border-cyan-200/40',    glow: 'rgba(97,218,251,0.3)'    },
  { icon: <TailwindIcon />, name: 'Tailwind CSS', desc: 'Styling system',      border: 'border-sky-200/40',     glow: 'rgba(56,189,248,0.3)'    },
  { icon: <StreamlitIcon />,name: 'Streamlit',    desc: 'Analytics dashboard', border: 'border-[#FF6FAF]/40',   glow: 'rgba(255,111,175,0.3)'   },
]

export default function TechStack() {
  const ref    = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-80px' })

  return (
    <section id="technology" ref={ref} className="relative py-24 px-6 lg:px-16">
      <div className="max-w-7xl mx-auto">

        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={inView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.7 }}
          className="text-center mb-16"
        >
          <span className="inline-block text-xs font-bold uppercase tracking-[0.2em] text-[#14B8A6] mb-3">
            Built With
          </span>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-bold text-[#0F172A] mb-4">
            Technology{' '}
            <span className="text-gradient">Stack</span>
          </h2>
          <p className="text-[#2B2D42]/70 max-w-md mx-auto text-base">
            Industry-standard tools powering every layer — from raw data ingestion to
            interactive dashboarding.
          </p>
        </motion.div>

        {/* Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {technologies.map((tech, i) => (
            <motion.div
              key={tech.name}
              initial={{ opacity: 0, y: 30 }}
              animate={inView ? { opacity: 1, y: 0 } : {}}
              transition={{ duration: 0.5, delay: i * 0.07, ease: [0.22, 1, 0.36, 1] }}
              whileHover={{
                y: -6,
                scale: 1.04,
                boxShadow: `0 16px 40px ${tech.glow}`,
              }}
              className={`group p-5 rounded-2xl glass border ${tech.border}
                hover:bg-white/50 transition-all duration-300 cursor-default text-center`}
            >
              {/* Icon with hover wobble */}
              <motion.div
                whileHover={{ rotate: [0, -8, 8, 0], scale: 1.1 }}
                transition={{ duration: 0.4 }}
                className="w-14 h-14 mx-auto mb-3 rounded-xl glass flex items-center justify-center
                  group-hover:shadow-md transition-shadow duration-300"
              >
                {tech.icon}
              </motion.div>
              <div className="font-display font-bold text-[#0F172A] text-sm">{tech.name}</div>
              <div className="text-[#2B2D42]/60 text-xs mt-0.5">{tech.desc}</div>
            </motion.div>
          ))}
        </div>

        {/* Secondary pill row */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={inView ? { opacity: 1 } : {}}
          transition={{ duration: 0.7, delay: 0.5 }}
          className="flex flex-wrap justify-center gap-3 mt-12"
        >
          {['Matplotlib', 'Seaborn', 'IsolationForest', 'Framer Motion', 'Vite', 'PostCSS'].map((lib) => (
            <motion.span
              key={lib}
              whileHover={{ scale: 1.06, boxShadow: '0 4px 16px rgba(255,111,175,0.2)' }}
              className="glass px-4 py-1.5 rounded-full text-xs font-semibold text-[#1E3A8A]
                border border-[#FF6FAF]/20 hover:bg-white/50 transition-all cursor-default"
            >
              {lib}
            </motion.span>
          ))}
        </motion.div>
      </div>
    </section>
  )
}
