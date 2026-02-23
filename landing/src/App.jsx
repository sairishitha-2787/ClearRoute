import Navbar       from './components/Navbar'
import Hero         from './components/Hero'
import StorySection from './components/StorySection'
import Modules      from './components/Modules'
import Showcase     from './components/Showcase'
import TechStack    from './components/TechStack'
import Footer       from './components/Footer'

export default function App() {
  return (
    <div className="relative min-h-screen overflow-x-hidden">
      {/* Fixed ambient background blobs — pink / teal / sage */}
      <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
        <div className="absolute -top-40 -left-40 w-[700px] h-[700px] rounded-full bg-[#FF6FAF]/14 blur-[130px] animate-blob" />
        <div className="absolute top-1/3 -right-60 w-[600px] h-[600px] rounded-full bg-[#14B8A6]/12 blur-[110px] animate-blob [animation-delay:3s]" />
        <div className="absolute -bottom-40 left-1/3 w-[600px] h-[600px] rounded-full bg-[#9DC08B]/12 blur-[110px] animate-blob [animation-delay:6s]" />
      </div>

      <Navbar />
      <Hero />
      <StorySection />
      <Modules />
      <Showcase />
      <TechStack />
      <Footer />
    </div>
  )
}
