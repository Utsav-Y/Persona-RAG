import React, { useState, useEffect } from 'react';
import PersonaBuilder from '../components/PersonaBuilder';
import { API_BASE_URL } from '../config';

const PersonaPage = () => {
  const [personas, setPersonas] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchPersonas = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/personas`);
      if (res.ok) {
        const data = await res.json();
        setPersonas(Array.isArray(data) ? data : []);
      } else {
        setPersonas([]);
      }
    } catch (err) {
      console.error(err);
      setPersonas([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPersonas();
  }, []);

  const handleSavePersona = async (payload) => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/v1/personas`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        fetchPersonas();
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="max-w-6xl mx-auto py-4">
      <div className="text-center mb-10">
        <span className="inline-block px-3 py-1 bg-stone-200/60 text-stone-700 text-xs font-bold uppercase tracking-wider rounded-full mb-3">
          Audience Profiles
        </span>
        <h1 className="text-4xl md:text-5xl font-serif font-extrabold text-stone-900 mb-3 tracking-tight">
          Persona Manager
        </h1>
        <p className="text-base text-stone-600 max-w-xl mx-auto">
          Manage target audience profiles used for factual content generation.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1">
          <PersonaBuilder onSave={handleSavePersona} />
        </div>
        
        <div className="lg:col-span-2">
          <div className="bg-white p-6 rounded-2xl shadow-xs border border-stone-200/90">
            <h3 className="text-xl font-serif font-bold mb-4 text-stone-900">Existing Personas</h3>
            {loading ? (
              <div className="flex justify-center py-8">
                <svg className="animate-spin h-6 w-6 text-teal-600" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {personas.map(p => (
                  <div key={p.id} className="border border-stone-200/80 rounded-xl p-4 bg-[#faf7f2]/50 hover:border-zinc-800 transition-all">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-bold text-stone-900 text-sm">{p.name}</h4>
                      <span className="text-[10px] bg-stone-100 text-zinc-900 border border-stone-200 px-2 py-0.5 rounded-full font-bold capitalize">
                        {p.tone}
                      </span>
                    </div>
                    <div className="text-xs text-stone-600 space-y-1">
                      <p><span className="font-semibold text-stone-700">Expertise:</span> {p.expertise_level}</p>
                      <p><span className="font-semibold text-stone-700">Reading Level:</span> Grade {p.reading_level}</p>
                      {p.interests?.length > 0 && (
                        <p><span className="font-semibold text-stone-700">Interests:</span> {p.interests.join(', ')}</p>
                      )}
                    </div>
                  </div>
                ))}
                {personas.length === 0 && <p className="text-stone-400 italic text-sm">No personas found.</p>}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PersonaPage;
