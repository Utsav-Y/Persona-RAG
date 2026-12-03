import React, { useState } from 'react';
import GenerateForm from './components/GenerateForm';
import ContentPreview from './components/ContentPreview';
import PersonaPage from './pages/PersonaPage';
import Dashboard from './pages/Dashboard';
import HistoryPage from './pages/HistoryPage';
import CorpusManager from './pages/CorpusManager';
import QuestionPaperPage from './pages/QuestionPaperPage';
import StudentPortal from './components/StudentPortal';

import { API_BASE_URL } from './config';

function App() {
  const [currentView, setCurrentView] = useState('dashboard');
  const [generateMode, setGenerateMode] = useState('content'); // 'content' | 'questionpaper'
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleGenerate = async (topic, personaId, platforms, retrievalMode = 'auto') => {
    setError(null);
    setResult(null);
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic,
          persona_id: personaId,
          platforms: platforms || ['blog'],
          retrieval_mode: retrievalMode
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || data.error || 'Generation failed');
      }

      if (data.status === 'completed') {
        setResult(data);
      } else {
        throw new Error(data.error || 'Generation failed');
      }
    } catch (err) {
      setError(err.message);
    }
  };

  const navItems = [
    { key: 'students', label: 'Student section', icon: (<svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 14a4 4 0 100-8 4 4 0 000 8zm-7 6a7 7 0 0114 0" /></svg>) },

    { 
      key: 'dashboard', 
      label: 'Dashboard',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v4a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v4a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
        </svg>
      )
    },
    { 
      key: 'generate', 
      label: 'Generate',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
      )
    },
    { 
      key: 'personas', 
      label: 'Personas',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
        </svg>
      )
    },
    { 
      key: 'corpus', 
      label: 'Corpus',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
        </svg>
      )
    },
    { 
      key: 'history', 
      label: 'History',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      )
    },
  ];

  return (
    <div className="min-h-screen bg-[#faf7f2] text-zinc-800 font-sans selection:bg-zinc-200 selection:text-zinc-900 relative">
      {/* Background Books Motif Overlay */}
      <div 
        className="fixed inset-0 pointer-events-none opacity-20 mix-blend-multiply bg-repeat z-0"
        style={{ 
          backgroundImage: 'url(/books-bg.png)',
          backgroundSize: '450px 450px' 
        }}
      />

      {/* Top Editorial Navbar */}
      <header className="bg-[#f5f2eb] border-b border-stone-200/80 sticky top-0 z-50 shadow-xs">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="cursor-pointer" onClick={() => { setCurrentView('dashboard'); setMobileMenuOpen(false); }}>
            <span className="font-bold text-xl text-zinc-900 tracking-tight">
              Persona<span className="text-zinc-600 font-serif italic">RAG</span>
            </span>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center gap-1.5">
            {navItems.map(item => {
              const isActive = currentView === item.key;
              return (
                <button
                  key={item.key}
                  onClick={() => setCurrentView(item.key)}
                  className={`px-4 py-2 rounded-xl text-sm font-semibold flex items-center gap-2 transition-all duration-200 cursor-pointer ${
                    isActive
                      ? 'text-zinc-900 bg-white shadow-xs border border-stone-200/80'
                      : 'text-stone-600 hover:text-zinc-900 hover:bg-stone-200/40'
                  }`}
                >
                  {item.icon}
                  {item.label}
                </button>
              );
            })}
          </nav>

          {/* Mobile Hamburger Button */}
          <div className="md:hidden flex items-center">
            <button
              onClick={() => setMobileMenuOpen(true)}
              className="text-stone-600 hover:text-zinc-900 focus:outline-none p-2 rounded-xl hover:bg-stone-200/40 transition cursor-pointer"
              aria-label="Open Navigation Sidebar"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
          </div>
        </div>

        {/* Mobile Navigation Drawer / Sidebar */}
        {mobileMenuOpen && (
          <div className="fixed inset-0 z-50 md:hidden">
            {/* Backdrop overlay (solid opacity, no blur) */}
            <div 
              className="fixed inset-0 bg-stone-900/60 transition-opacity duration-300"
              onClick={() => setMobileMenuOpen(false)}
            />

            {/* Slide-out Sidebar Panel */}
            <div className="fixed inset-y-0 left-0 max-w-xs w-72 bg-[#f5f2eb] border-r border-stone-200 p-6 flex flex-col justify-between z-50 animate-slide-in shadow-2xl">
              <div>
                {/* Header */}
                <div className="flex items-center justify-between mb-8 pb-4 border-b border-stone-200">
                  <span className="font-bold text-xl text-zinc-900 tracking-tight">
                    Persona<span className="text-zinc-600 font-serif italic">RAG</span>
                  </span>
                  <button
                    onClick={() => setMobileMenuOpen(false)}
                    className="text-stone-500 hover:text-zinc-900 p-1.5 rounded-lg hover:bg-stone-200/40 transition cursor-pointer"
                    aria-label="Close Navigation Sidebar"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>

                {/* Sidebar Navigation Links */}
                <nav className="flex flex-col gap-2">
                  {navItems.map(item => {
                    const isActive = currentView === item.key;
                    return (
                      <button
                        key={item.key}
                        onClick={() => {
                          setCurrentView(item.key);
                          setMobileMenuOpen(false);
                        }}
                        className={`w-full text-left px-4 py-3 rounded-xl text-sm font-semibold flex items-center gap-3.5 transition-all duration-200 cursor-pointer ${
                          isActive
                            ? 'text-zinc-900 bg-white shadow-xs border border-stone-200/80 font-bold'
                            : 'text-stone-600 hover:text-zinc-900 hover:bg-stone-200/40'
                        }`}
                      >
                        <span className={isActive ? 'text-zinc-900' : 'text-stone-500'}>
                          {item.icon}
                        </span>
                        {item.label}
                      </button>
                    );
                  })}
                </nav>
              </div>

              {/* Sidebar Footer */}
              <div className="pt-4 border-t border-stone-200 text-stone-500 text-xs font-serif italic">
                Platform version 0.1.0
              </div>
            </div>
          </div>
        )}
      </header>

      {/* Main Content Area */}
      <main className="py-10 px-4 md:px-8 max-w-7xl mx-auto relative z-10">
        {currentView === 'students' && <StudentPortal />}

        {currentView === 'dashboard' && (
          <div>
            <Dashboard />
          </div>
        )}

        {currentView === 'generate' && (
          <div className="max-w-6xl mx-auto">
            {/* Generate Mode Switcher */}
            <div className="flex justify-center mb-8">
              <div className="bg-[#f5f2eb] p-1.5 rounded-2xl border border-stone-200 flex items-center gap-1 shadow-xs">
                <button
                  onClick={() => setGenerateMode('content')}
                  className={`px-5 py-2.5 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                    generateMode === 'content'
                      ? 'bg-white text-zinc-900 shadow-xs border border-stone-200/80'
                      : 'text-stone-600 hover:text-stone-900'
                  }`}
                >
                  <svg className="w-4 h-4 text-zinc-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3H9M7 16h6M7 8h6v4H7V8z" />
                  </svg>
                  Persona Content
                </button>

                <button
                  onClick={() => setGenerateMode('questionpaper')}
                  className={`px-5 py-2.5 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                    generateMode === 'questionpaper'
                      ? 'bg-white text-zinc-900 shadow-xs border border-stone-200/80'
                      : 'text-stone-600 hover:text-stone-900'
                  }`}
                >
                  <svg className="w-4 h-4 text-zinc-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  Question Paper
                </button>
              </div>
            </div>

            {generateMode === 'content' ? (
              <div>
                <div className="text-center mb-10">
                  <span className="inline-block px-3 py-1 bg-stone-200/80 text-stone-800 text-xs font-bold uppercase tracking-wider rounded-full mb-3 border border-stone-300/60">
                    Editorial Engine
                  </span>
                  <h1 className="text-4xl md:text-5xl font-serif font-extrabold text-stone-900 mb-3 tracking-tight">
                    Create Tailored Content
                  </h1>
                  <p className="text-base text-stone-600 max-w-2xl mx-auto">
                    Select an audience persona, pick your target platforms, and let PersonaRAG verify facts against your knowledge base.
                  </p>
                </div>

                <GenerateForm onGenerate={handleGenerate} />
                
                {error && (
                  <div className="bg-rose-50 border border-rose-200 text-rose-800 px-6 py-4 rounded-2xl mb-8 text-center max-w-2xl mx-auto shadow-xs">
                    <span className="font-bold block mb-1">Generation Error</span>
                    {error}
                  </div>
                )}

                <ContentPreview result={result} />
              </div>
            ) : (
              <div>
                <QuestionPaperPage />
              </div>
            )}
          </div>
        )}

        {currentView === 'personas' && (
          <div>
            <PersonaPage />
          </div>
        )}

        {currentView === 'corpus' && (
          <div>
            <CorpusManager />
          </div>
        )}

        {currentView === 'history' && (
          <div>
            <HistoryPage />
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
