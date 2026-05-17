import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft, Loader2, AlertTriangle, CheckCircle, XCircle, Info, Zap } from 'lucide-react';
import { analyzeWebsite, checkHealth } from '../services/api';
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Tooltip } from 'recharts';

export default function Dashboard() {
  const location = useLocation();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);
  const [scanStep, setScanStep] = useState(0);
  const [debugInfo, setDebugInfo] = useState({ backendReachable: null, currentStatus: 'Initializing', error: null });

  const url = location.state?.url;

  const scanSteps = [
    "Initializing web scraper...",
    "Extracting metadata and semantic tags...",
    "Calculating performance heuristics...",
    "Running deterministic local analyzer...",
    "Querying AI for deep insights..."
  ];

  useEffect(() => {
    if (!url) {
      navigate('/');
      return;
    }

    const startAnalysis = async () => {
      setDebugInfo(prev => ({ ...prev, currentStatus: 'Checking Backend Health' }));
      const isHealthy = await checkHealth();
      setDebugInfo(prev => ({ ...prev, backendReachable: isHealthy }));
      
      if (!isHealthy) {
        setError("Backend offline: Cannot connect to the API server at 127.0.0.1:8000. Please ensure the Python server is running.");
        setLoading(false);
        setDebugInfo(prev => ({ ...prev, error: "Backend offline", currentStatus: 'Failed' }));
        return;
      }

      setDebugInfo(prev => ({ ...prev, currentStatus: 'Analyzing Website' }));
      const interval = setInterval(() => {
        setScanStep(s => Math.min(s + 1, scanSteps.length - 1));
      }, 2000);

      analyzeWebsite(url)
        .then(res => {
          setData(res);
          setLoading(false);
          clearInterval(interval);
          setDebugInfo(prev => ({ ...prev, currentStatus: 'Analysis Complete', error: null }));
        })
        .catch(err => {
          setError(err.message);
          setLoading(false);
          clearInterval(interval);
          setDebugInfo(prev => ({ ...prev, currentStatus: 'Analysis Failed', error: err.message }));
        });

      return () => clearInterval(interval);
    };

    startAnalysis();
  }, [url, navigate]);

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center">
        <motion.div 
          animate={{ rotate: 360 }} 
          transition={{ repeat: Infinity, duration: 2, ease: "linear" }}
          className="w-24 h-24 border-t-4 border-b-4 border-neon-blue rounded-full mb-8 shadow-[0_0_30px_rgba(0,243,255,0.5)]"
        />
        <h2 className="text-2xl font-semibold mb-4 text-glow">Scanning Protocol Initiated</h2>
        <p className="text-neon-purple animate-pulse">{scanSteps[scanStep]}</p>
        <p className="text-gray-500 text-sm mt-4">Target: {url}</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center p-4 relative z-10">
        <motion.div 
          initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}
          className="glass-panel p-8 rounded-2xl max-w-lg text-center border-red-500/30 relative overflow-hidden"
        >
          <div className="absolute inset-0 bg-red-500/5 blur-xl pointer-events-none"></div>
          <AlertTriangle size={56} className="text-red-500 mx-auto mb-6 drop-shadow-[0_0_15px_rgba(239,68,68,0.5)]" />
          <h2 className="text-2xl font-bold mb-3 text-white">Analysis Interrupted</h2>
          <p className="text-gray-400 mb-8">{error}</p>
          <div className="flex justify-center gap-4">
            <button onClick={() => navigate('/')} className="px-6 py-2.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl transition-colors font-medium">
              Go Back
            </button>
            <button onClick={() => window.location.reload()} className="px-6 py-2.5 bg-gradient-to-r from-neon-blue to-neon-purple hover:from-neon-blue/80 hover:to-neon-purple/80 text-white rounded-xl transition-all shadow-[0_0_15px_rgba(0,243,255,0.4)] font-medium">
              Try Again
            </button>
          </div>
        </motion.div>
      </div>
    );
  }

  const { 
    scores: health_scores = {}, 
    ai_insights = {}, 
    fallback_used = false, 
    technical_stats = {}, 
    seo_findings = {}, 
    word_count = 0, 
    scrape_confidence = "high", 
    blocked_by_site = false, 
    partial_analysis = false, 
    scrape_method = "unknown",
    site_type = "unknown",
    retries = 0,
    hydration_completed = false,
    dom_size = 0,
    rendered_content_size = 0,
    stealth_enabled = false,
    browser_channel = "unknown",
    cloudflare_detected = false,
    critical_failure = false,
    screenshot_path = null,
    snapshot_dir = null
  } = data || {};

  const chartData = [
    { subject: 'SEO', A: health_scores?.seo ?? 0, fullMark: 100 },
    { subject: 'Accessibility', A: health_scores?.accessibility ?? 0, fullMark: 100 },
    { subject: 'Security', A: health_scores?.security ?? 0, fullMark: 100 },
    { subject: 'Performance', A: health_scores?.performance ?? 0, fullMark: 100 },
    { subject: 'Content', A: health_scores?.content ?? 0, fullMark: 100 },
    { subject: 'Mobile', A: health_scores?.mobile ?? 0, fullMark: 100 },
  ];

  return (
    <div className="min-h-screen p-4 md:p-8 relative z-10 max-w-7xl mx-auto overflow-x-hidden">
      {/* Temporary Debug Panel */}
      <div className="fixed bottom-4 right-4 bg-black/80 border border-neon-blue/30 p-4 rounded-xl z-50 text-xs text-green-400 font-mono shadow-lg backdrop-blur-md max-w-sm">
        <h4 className="text-white border-b border-gray-700 pb-1 mb-2">Enterprise Debug Panel</h4>
        <p>Backend Reachable: {debugInfo.backendReachable === null ? 'Checking...' : debugInfo.backendReachable ? 'True' : 'False'}</p>
        <p>Status: {debugInfo.currentStatus}</p>
        {debugInfo.error && <p className="text-red-400">Error: {debugInfo.error}</p>}
        {data && (
          <>
            <p>Scrape Method: {scrape_method}</p>
            <p>Retries: {retries}</p>
            <p>Site Type: {site_type}</p>
            <p>Confidence: {scrape_confidence}</p>
            <p className={cloudflare_detected ? "text-red-400 font-bold" : ""}>Cloudflare: {cloudflare_detected ? 'Detected' : 'Clear'}</p>
            <p>Blocked Status: {blocked_by_site ? 'True' : 'False'}</p>
            <p>Hydration: {hydration_completed ? 'Completed' : 'Timeout/Failed'}</p>
            <p>Raw DOM: {(dom_size / 1024).toFixed(1)} KB</p>
            <p>Rendered: {(rendered_content_size / 1024).toFixed(1)} KB</p>
            <p>Stealth Engine: {stealth_enabled ? 'Active' : 'Off'}</p>
            <p>Browser Channel: {browser_channel}</p>
            <p>Extracted Words: {word_count}</p>
          </>
        )}
      </div>
      <button onClick={() => navigate('/')} className="flex items-center gap-2 text-gray-400 hover:text-white mb-8 transition-colors">
        <ArrowLeft size={20} /> Back to Search
      </button>

      {critical_failure && (
        <div className="bg-red-500/20 border border-red-500/50 p-4 rounded-xl mb-8 flex flex-col md:flex-row items-start gap-4">
          <AlertTriangle className="text-red-400 shrink-0 mt-1" size={24} />
          <div className="flex-1">
            <h3 className="text-red-400 font-bold text-lg">Critical Extraction Failure</h3>
            <p className="text-gray-300 text-sm mb-2">
              The auditing engine was unable to extract any meaningful content from the target URL. This typically occurs when a site is heavily protected by anti-bot measures, requires authentication, or simply failed to render in the headless browser.
            </p>
            {screenshot_path && (
               <div className="mt-4">
                 <p className="text-xs text-gray-400 mb-2 font-mono">DEBUG: Captured Screenshot</p>
                 <img src={`http://127.0.0.1:8000${screenshot_path}`} alt="Debug Screenshot" className="max-w-md w-full border border-red-500/30 rounded shadow-lg" />
               </div>
            )}
            {snapshot_dir && (
               <p className="text-xs text-gray-400 mt-2 font-mono">Snapshot saved to: {snapshot_dir}</p>
            )}
          </div>
        </div>
      )}

      {!critical_failure && scrape_confidence === 'low' && (
        <div className="bg-red-500/20 border border-red-500/50 p-4 rounded-xl mb-8 flex items-start gap-4">
          <AlertTriangle className="text-red-400 shrink-0 mt-1" size={24} />
          <div>
            <h3 className="text-red-400 font-bold text-lg">Low Data Confidence Warning</h3>
            <p className="text-gray-300 text-sm">
              The scraper could not confidently extract the page content. This is likely due to strong anti-bot protection (like Cloudflare), strict CAPTCHAs, or heavily restricted client-side rendering. The scores and recommendations shown are severely limited and may not reflect the actual page.
            </p>
          </div>
        </div>
      )}

      <div className="flex flex-col md:flex-row justify-between items-start md:items-end mb-12 gap-6">
        <div className="w-full md:w-auto overflow-hidden">
          <h1 className="text-3xl md:text-5xl font-bold mb-2 flex flex-col md:flex-row items-start md:items-center gap-4">
            Analysis Report 
            <div className="flex flex-wrap gap-2 mt-2 md:mt-0">
              {fallback_used && (
                 <span className="text-xs bg-orange-500/20 text-orange-400 px-3 py-1 rounded-full border border-orange-500/30 flex items-center gap-1 shrink-0">
                   <AlertTriangle size={12} /> Local AI Fallback Active
                 </span>
              )}
              {blocked_by_site && (
                 <span className="text-xs bg-red-500/20 text-red-400 px-3 py-1 rounded-full border border-red-500/30 flex items-center gap-1 shrink-0">
                   <XCircle size={12} /> Blocked by Site (Cloudflare/Bot Check)
                 </span>
              )}
              {partial_analysis && (
                 <span className="text-xs bg-yellow-500/20 text-yellow-400 px-3 py-1 rounded-full border border-yellow-500/30 flex items-center gap-1 shrink-0">
                   <AlertTriangle size={12} /> Limited Analysis Available
                 </span>
              )}
              {critical_failure && (
                 <span className="text-xs bg-red-600/20 text-red-500 px-3 py-1 rounded-full border border-red-600/30 flex items-center gap-1 shrink-0">
                   <XCircle size={12} /> Critical Failure
                 </span>
              )}
            </div>
          </h1>
          <div className="flex flex-col sm:flex-row items-start sm:items-center gap-4">
            <a href={url} target="_blank" rel="noreferrer" className="text-neon-blue hover:underline flex items-center gap-1 text-lg truncate block">
              {url}
            </a>
            <div className="flex gap-2">
              <button 
                onClick={() => {
                  const blob = new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'});
                  const link = document.createElement('a');
                  link.href = URL.createObjectURL(blob);
                  link.download = `webscope_report_${new URL(url).hostname}.json`;
                  link.click();
                }}
                className="px-3 py-1.5 bg-gray-800 hover:bg-gray-700 border border-gray-600 rounded text-xs text-white transition-colors flex items-center gap-1"
              >
                Export JSON
              </button>
              {screenshot_path && !critical_failure && (
                <button 
                  onClick={() => window.open(`http://127.0.0.1:8000${screenshot_path}`, '_blank')}
                  className="px-3 py-1.5 bg-neon-blue/20 hover:bg-neon-blue/30 border border-neon-blue/50 rounded text-xs text-neon-blue transition-colors flex items-center gap-1"
                >
                  View Screenshot
                </button>
              )}
            </div>
          </div>
        </div>
        
        <div className="glass-panel px-6 py-4 rounded-2xl flex items-center gap-6 border-neon-blue/30 shrink-0 w-full md:w-auto justify-between md:justify-start">
          <div>
            <p className="text-sm text-gray-400">Overall Health</p>
            <p className="text-4xl font-bold text-glow">{health_scores?.overall ?? 0}</p>
          </div>
          <div className="w-16 h-16 rounded-full border-4 border-neon-blue flex items-center justify-center relative shadow-[0_0_15px_rgba(0,243,255,0.3)]">
             <span className="text-xs absolute -bottom-6 text-gray-500">/ 100</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Column: Radar Chart and Raw Stats */}
        <div className="flex flex-col gap-8">
          <motion.div 
            initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }}
            className="glass-panel p-4 md:p-6 rounded-2xl h-[300px] md:h-[350px] flex flex-col"
          >
            <h3 className="text-xl font-semibold mb-2">Metrics Radar</h3>
            <div className="flex-1 w-full min-h-[200px]">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart cx="50%" cy="50%" outerRadius="70%" data={chartData}>
                  <PolarGrid stroke="rgba(255,255,255,0.1)" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: 'rgba(255,255,255,0.8)', fontSize: window.innerWidth < 768 ? 10 : 12 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />
                  <Radar name="Score" dataKey="A" stroke="#00f3ff" fill="#00f3ff" fillOpacity={0.3} />
                  <Tooltip contentStyle={{ backgroundColor: 'rgba(10,10,30,0.9)', border: '1px solid rgba(0,243,255,0.3)' }} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </motion.div>

          <motion.div 
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
            className="glass-panel p-6 rounded-2xl"
          >
            <h3 className="text-xl font-semibold mb-4 border-b border-white/10 pb-2">Technical Stats</h3>
            <ul className="space-y-3 text-sm">
              <li className="flex justify-between"><span className="text-gray-400">Title</span> <span className="truncate w-32 text-right">{seo_findings.title || 'N/A'}</span></li>
              <li className="flex justify-between"><span className="text-gray-400">Word Count</span> <span>{word_count}</span></li>
              <li className="flex justify-between"><span className="text-gray-400">HTTPS</span> <span>{technical_stats.is_https ? 'Yes' : 'No'}</span></li>
              <li className="flex justify-between"><span className="text-gray-400">Internal Links</span> <span>{seo_findings.internal_links_count || 0}</span></li>
              <li className="flex justify-between"><span className="text-gray-400">Scripts / CSS</span> <span>{technical_stats.scripts_count || 0} / {technical_stats.css_count || 0}</span></li>
            </ul>
          </motion.div>
        </div>

        {/* Right Column: AI Insights */}
        <div className="lg:col-span-2 flex flex-col gap-8">
          <motion.div 
            initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }}
            className="glass-panel p-1 rounded-2xl bg-gradient-to-br from-neon-blue/20 to-neon-purple/20 relative"
          >
            <div className="bg-dark-bg/90 backdrop-blur-xl rounded-xl p-6 h-full">
              <div className="flex items-center gap-2 mb-6 text-neon-purple">
                <Zap size={24} className="animate-pulse-glow rounded-full" />
                <h3 className="text-2xl font-bold">AI Intelligence Report</h3>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                <div>
                  <h4 className="text-lg font-medium text-green-400 flex items-center gap-2 mb-3"><CheckCircle size={18} /> Strengths</h4>
                  <ul className="space-y-2">
                    {ai_insights.strengths?.map((s, i) => (
                      <li key={i} className="text-sm text-gray-300 flex items-start gap-2"><span className="text-green-500 mt-1">•</span> {s}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h4 className="text-lg font-medium text-red-400 flex items-center gap-2 mb-3"><XCircle size={18} /> Weaknesses</h4>
                  <ul className="space-y-2">
                    {ai_insights.weaknesses?.map((w, i) => (
                      <li key={i} className="text-sm text-gray-300 flex items-start gap-2"><span className="text-red-500 mt-1">•</span> {w}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="space-y-6">
                <div>
                  <h4 className="text-lg font-medium text-neon-blue flex items-center gap-2 mb-3"><Info size={18} /> Actionable Recommendations</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="bg-white/5 p-4 rounded-lg border border-white/5">
                      <p className="text-xs text-neon-blue uppercase tracking-wider mb-2">SEO</p>
                      <ul className="space-y-2">
                        {ai_insights.seo_recommendations?.map((r, i) => <li key={i} className="text-sm text-gray-400">- {r}</li>)}
                      </ul>
                    </div>
                    <div className="bg-white/5 p-4 rounded-lg border border-white/5">
                      <p className="text-xs text-neon-blue uppercase tracking-wider mb-2">UX & Accessibility</p>
                      <ul className="space-y-2">
                        {ai_insights.ux_recommendations?.map((r, i) => <li key={i} className="text-sm text-gray-400">- {r}</li>)}
                      </ul>
                    </div>
                  </div>
                </div>

                <div className="bg-neon-purple/10 border border-neon-purple/20 p-4 rounded-xl">
                  <h4 className="text-md font-medium text-white mb-2">Content Quality Analysis</h4>
                  <p className="text-sm text-gray-300 italic">"{ai_insights.content_quality_analysis}"</p>
                </div>
              </div>

            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
