import React, { useState } from 'react';

const PersonaBuilder = ({ onSave }) => {
  const [formData, setFormData] = useState({
    name: '',
    expertise_level: 'beginner',
    tone: 'casual',
    reading_level: 8,
    interests: '',
    preferred_platforms: 'blog',
    vocabulary_notes: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const payload = {
      ...formData,
      interests: formData.interests.split(',').map(s => s.trim()).filter(Boolean),
      preferred_platforms: formData.preferred_platforms.split(',').map(s => s.trim()).filter(Boolean)
    };
    onSave(payload);
  };

  return (
    <div className="bg-white p-6 rounded-2xl shadow-xs border border-stone-200/90">
      <h3 className="text-xl font-serif font-bold mb-4 text-stone-900">Create New Persona</h3>
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <div>
          <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Name</label>
          <input required type="text" name="name" value={formData.name} onChange={handleChange} className="w-full p-3 border border-stone-200 rounded-xl text-xs text-stone-900 bg-[#faf7f2]/50 focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none" />
        </div>
        
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Expertise</label>
            <select name="expertise_level" value={formData.expertise_level} onChange={handleChange} className="w-full p-2.5 border border-stone-200 rounded-xl text-xs text-stone-900 bg-[#faf7f2]/50 focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none">
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="expert">Expert</option>
            </select>
          </div>
          
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Tone</label>
            <select name="tone" value={formData.tone} onChange={handleChange} className="w-full p-2.5 border border-stone-200 rounded-xl text-xs text-stone-900 bg-[#faf7f2]/50 focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none">
              <option value="formal">Formal</option>
              <option value="casual">Casual</option>
              <option value="technical">Technical</option>
              <option value="conversational">Conversational</option>
              <option value="persuasive">Persuasive</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Reading Lvl</label>
            <input type="number" name="reading_level" value={formData.reading_level} onChange={handleChange} className="w-full p-2.5 border border-stone-200 rounded-xl text-xs text-stone-900 bg-[#faf7f2]/50 focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none" min="1" max="20" />
          </div>
        </div>

        <div>
          <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Interests (comma separated)</label>
          <input type="text" name="interests" value={formData.interests} onChange={handleChange} className="w-full p-3 border border-stone-200 rounded-xl text-xs text-stone-900 bg-[#faf7f2]/50 focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none" placeholder="e.g. AI, Gadgets, Space" />
        </div>
        
        <div>
          <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Preferred Platforms</label>
          <input type="text" name="preferred_platforms" value={formData.preferred_platforms} onChange={handleChange} className="w-full p-3 border border-stone-200 rounded-xl text-xs text-stone-900 bg-[#faf7f2]/50 focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none" placeholder="e.g. blog, twitter" />
        </div>
        
        <div>
          <label className="block text-xs font-bold uppercase tracking-wider text-stone-600 mb-1">Vocabulary Notes</label>
          <textarea name="vocabulary_notes" value={formData.vocabulary_notes} onChange={handleChange} className="w-full p-3 border border-stone-200 rounded-xl text-xs text-stone-900 bg-[#faf7f2]/50 focus:ring-2 focus:ring-zinc-800/20 focus:border-zinc-800 outline-none" rows="2" placeholder="e.g. Avoid jargon, use simple analogies"></textarea>
        </div>

        <button type="submit" className="bg-zinc-900 hover:bg-zinc-800 text-white font-bold py-3 px-4 rounded-xl text-xs shadow-xs transition-all cursor-pointer">
          Save Persona
        </button>
      </form>
    </div>
  );
};

export default PersonaBuilder;
