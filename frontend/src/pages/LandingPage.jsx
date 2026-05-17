import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Globe, Search, Zap, Shield, Cpu, Activity } from 'lucide-react';

export default function LandingPage() {
  const [url, setUrl] = useState('');
  const navigate = useNavigate();

  const handleAnalyze = (e) => {
    e.preventDefault();
    if (url) {
      let formattedUrl = url;
      if (!/^https?:\/\//i.test(url)) {
        formattedUrl = 'https://' + url;
      }
      navigate('/dashboard', { state: { url: formattedUrl } });
    }
  };

  return (
    <div className="min-h-screen flex flex-col justify-center items-center px-4 relative z-10">
      
      {/* Hero Section */}
      <motion.div 
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
        className="max-w-4xl w-full text-center"
      >
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass-panel border-neon-blue/30 text-neon-blue text-sm mb-8">
          <Zap size={16} className="text-neon-blue" />
          <span className="font-medium tracking-wide uppercase">Next-Gen AI Analysis</span>
        </div>

        <h1 className="text-5xl md:text-7xl font-bold mb-6 tracking-tight text-white">
          Analyze Any Website <br />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-neon-blue to-neon-purple text-glow">
            With AI Precision
          </span>
        </h1>
        
        <p className="text-lg md:text-xl text-gray-400 mb-12 max-w-2xl mx-auto font-light">
          WebScope AI instantly extracts, scores, and provides intelligent recommendations for your site's SEO, performance, and accessibility.
        </p>

        {/* Input Form */}
        <form onSubmit={handleAnalyze} className="relative max-w-2xl mx-auto mb-20 group">
          <div className="absolute -inset-1 bg-gradient-to-r from-neon-blue to-neon-purple rounded-2xl blur opacity-25 group-hover:opacity-50 transition duration-1000 group-hover:duration-200"></div>
          <div className="relative flex items-center bg-dark-bg/80 backdrop-blur-xl border border-white/10 rounded-2xl p-2 shadow-2xl">
            <Globe className="absolute left-6 text-gray-500" size={24} />
            <input 
              type="text" 
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="Enter website URL (e.g., example.com)" 
              className="w-full bg-transparent border-none outline-none text-white text-lg py-4 pl-16 pr-32 placeholder-gray-600 focus:ring-0"
              required
            />
            <button 
              type="submit"
              className="absolute right-2 top-2 bottom-2 bg-gradient-to-r from-neon-blue to-neon-purple hover:from-neon-blue/80 hover:to-neon-purple/80 text-white font-semibold rounded-xl px-6 flex items-center gap-2 transition-all shadow-[0_0_15px_rgba(0,243,255,0.4)] hover:shadow-[0_0_25px_rgba(176,38,255,0.6)]"
            >
              <span>Analyze</span>
              <Search size={18} />
            </button>
          </div>
        </form>

        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto mt-20">
          {[
            { icon: <Cpu size={24} />, title: "Deep AI Insights", desc: "Automated analysis of UX, Content, and technical SEO issues." },
            { icon: <Activity size={24} />, title: "Real-time Metrics", desc: "Live scoring for Performance, Accessibility, and Mobile readiness." },
            { icon: <Shield size={24} />, title: "Secure & Resilient", desc: "Failsafe architecture with local deterministic fallbacks." },
          ].map((feature, idx) => (
            <motion.div 
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.2 + (idx * 0.1) }}
              className="glass-panel p-6 rounded-2xl flex flex-col items-center text-center group hover:border-neon-blue/40 transition-colors"
            >
              <div className="w-12 h-12 rounded-full bg-white/5 border border-white/10 flex items-center justify-center text-neon-blue mb-4 group-hover:scale-110 group-hover:text-neon-purple transition-all">
                {feature.icon}
              </div>
              <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
              <p className="text-gray-400 text-sm">{feature.desc}</p>
            </motion.div>
          ))}
        </div>
      </motion.div>
    </div>
  );
}
