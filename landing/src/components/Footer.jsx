import { motion } from 'framer-motion'

const links = [
  { label: 'Overview',   href: '#'           },
  { label: 'Modules',    href: '#modules'    },
  { label: 'Technology', href: '#technology' },
  { label: 'Dashboard',  href: 'http://localhost:8501', external: true },
]

/* Animated logo mark SVG */
const LogoMark = () => (
  <motion.svg width="34" height="34" viewBox="0 0 34 34" fill="none"
    animate={{ rotate: [0, 5, -5, 0] }}
    transition={{ duration: 6, repeat: Infinity, ease: 'easeInOut' }}>
    <rect width="34" height="34" rx="10" fill="url(#footerLg)" />
    <defs>
      <linearGradient id="footerLg" x1="0" y1="0" x2="34" y2="34">
        <stop offset="0%" stopColor="#FF6FAF" />
        <stop offset="100%" stopColor="#14B8A6" />
      </linearGradient>
    </defs>
    <path d="M11 23 L17 11 L23 23" stroke="white" strokeWidth="2.5"
      strokeLinecap="round" strokeLinejoin="round" fill="none" />
    <path d="M13 19 L21 19" stroke="white" strokeWidth="2" strokeLinecap="round" />
  </motion.svg>
)

export default function Footer() {
  return (
    <footer className="relative py-16 px-6 lg:px-16 border-t border-[#FF6FAF]/10">
      <div className="absolute inset-0 -z-10 bg-gradient-to-t from-[#FF6FAF]/5 to-transparent" />

      <div className="max-w-7xl mx-auto">
        <div className="flex flex-col md:flex-row items-center justify-between gap-8">

          {/* Brand */}
          <div className="flex flex-col items-center md:items-start gap-2">
            <div className="flex items-center gap-2.5">
              <LogoMark />
              <span className="font-display font-bold text-[#0F172A] text-xl tracking-tight">
                ClearRoute
              </span>
            </div>
            <p className="text-[#2B2D42]/60 text-xs max-w-xs text-center md:text-left leading-relaxed">
              Techno-Economic Evaluation of Smart Waste Management Systems Using IoT and Machine Learning
            </p>
            <p className="text-[#2B2D42]/50 text-xs font-medium">
              Woxsen University · School of Technology
            </p>
          </div>

          {/* Nav links */}
          <div className="flex flex-wrap justify-center gap-x-8 gap-y-2">
            {links.map((l) => (
              <motion.a
                key={l.label}
                href={l.href}
                target={l.external ? '_blank' : undefined}
                rel={l.external ? 'noreferrer' : undefined}
                whileHover={{ color: '#FF6FAF' }}
                className="text-sm text-[#2B2D42]/65 hover:text-[#FF6FAF] transition-colors duration-200"
              >
                {l.label}{l.external && ' ↗'}
              </motion.a>
            ))}
          </div>
        </div>

        {/* Bottom strip — live status only, no copyright */}
        <div className="mt-10 pt-6 border-t border-[#FF6FAF]/10 flex justify-center">
          <div className="flex items-center gap-2">
            <motion.span
              className="w-2 h-2 rounded-full bg-[#14B8A6]"
              animate={{ scale: [1, 1.4, 1], opacity: [0.7, 1, 0.7] }}
              transition={{ duration: 2, repeat: Infinity }}
            />
            <span className="text-xs text-[#2B2D42]/55 font-medium">
              Dashboard live on localhost:8501
            </span>
          </div>
        </div>
      </div>
    </footer>
  )
}
