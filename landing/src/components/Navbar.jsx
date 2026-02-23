import { motion } from 'framer-motion'

/* Static navbar — appears once at top, scrolls away with the page */
export default function Navbar() {
  return (
    <motion.nav
      initial={{ y: -70, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
      className="relative z-40 w-full px-6 lg:px-16 pt-5 pb-2"
    >
      <div className="max-w-7xl mx-auto flex items-center justify-between
        glass rounded-2xl px-6 py-3 shadow-md shadow-[#FF6FAF]/10">

        {/* Logo */}
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-xl
            bg-gradient-to-br from-[#FF6FAF] to-[#14B8A6]
            flex items-center justify-center shadow-md shadow-[#FF6FAF]/30">
            <span className="text-white text-xs font-bold">CR</span>
          </div>
          <span className="font-display font-bold text-[#0F172A] text-lg tracking-tight">
            ClearRoute
          </span>
        </div>

        {/* Nav links */}
        <div className="hidden md:flex items-center gap-8 text-sm font-medium text-[#2B2D42]">
          {[
            { label: 'Modules',    href: '#modules'     },
            { label: 'Technology', href: '#technology'  },
            { label: 'Showcase',   href: '#showcase'    },
          ].map((item) => (
            <motion.a
              key={item.label}
              href={item.href}
              whileHover={{ color: '#FF6FAF' }}
              className="transition-colors duration-200 hover:text-[#FF6FAF]"
            >
              {item.label}
            </motion.a>
          ))}
        </div>

        {/* CTA */}
        <motion.a
          href="http://localhost:8501"
          target="_blank"
          rel="noreferrer"
          whileHover={{
            scale: 1.05,
            boxShadow: '0 8px 28px rgba(255,111,175,0.45)',
          }}
          whileTap={{ scale: 0.96 }}
          className="text-sm px-5 py-2.5 rounded-xl font-semibold text-white
            bg-gradient-to-r from-[#FF6FAF] to-[#14B8A6]
            shadow-md shadow-[#FF6FAF]/25 transition-all duration-300"
        >
          Open Dashboard →
        </motion.a>
      </div>
    </motion.nav>
  )
}
