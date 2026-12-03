import React, { useState, useEffect } from 'react';
import { API_BASE_URL } from '../config';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API_BASE_URL}/api/v1/history`)
      .then(res => res.json())
      .then(data => {
        const list = Array.isArray(data) ? data : [];
        const totalGenerations = list.length;
        let totalQuality = 0;
        let totalHallucination = 0;
        let contentCount = 0;

        list.forEach(req => {
          req.contents?.forEach(c => {
            contentCount++;
            totalQuality += c.quality_score || 0;
            totalHallucination += c.hallucination_rate || 0;
          });
        });

        setStats({
          totalGenerations,
          avgQualityScore: contentCount > 0 ? (totalQuality / contentCount).toFixed(1) : 'N/A',
          avgHallucinationRate: contentCount > 0 ? ((totalHallucination / contentCount) * 100).toFixed(1) + '%' : 'N/A',
        });
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center py-24">
        <svg className="animate-spin h-8 w-8 text-zinc-700" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>
    );
  }

  const cards = [
    {
      title: 'Total Generations',
      value: stats?.totalGenerations ?? 0,
      icon: (
        <svg className="w-6 h-6 text-zinc-800" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
      ),
      bg: 'bg-white',
      border: 'border-stone-200/80',
      badge: 'Activity',
      badgeColor: 'bg-stone-100 text-stone-800 border-stone-200',
    },
    {
      title: 'Avg Quality Score',
      value: stats?.avgQualityScore ?? 'N/A',
      icon: (
        <svg className="w-6 h-6 text-teal-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
      bg: 'bg-white',
      border: 'border-stone-200/80',
      badge: 'Factuality',
      badgeColor: 'bg-teal-50 text-teal-700 border-teal-200',
    },
    {
      title: 'Avg Hallucination Rate',
      value: stats?.avgHallucinationRate ?? 'N/A',
      icon: (
        <svg className="w-6 h-6 text-stone-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
        </svg>
      ),
      bg: 'bg-white',
      border: 'border-stone-200/80',
      badge: 'Grounding',
      badgeColor: 'bg-stone-100 text-stone-700 border-stone-200',
    },
  ];

  return (
    <div className="max-w-5xl mx-auto">
      <div className="text-center mb-12">
        <span className="inline-block px-3 py-1 bg-stone-200/60 text-stone-700 text-xs font-bold uppercase tracking-wider rounded-full mb-3">
          Overview
        </span>
        <h1 className="text-4xl md:text-5xl font-serif font-extrabold text-stone-900 mb-3 tracking-tight">
          System Dashboard
        </h1>
        <p className="text-base text-stone-600 max-w-xl mx-auto">
          Summary metrics of your RAG content generation & question paper activity.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {cards.map((card, i) => (
          <div
            key={i}
            className={`${card.bg} ${card.border} border rounded-2xl p-6 flex flex-col justify-between shadow-xs hover:shadow-md transition-all duration-300`}
          >
            <div className="flex items-center justify-between mb-4">
              <div className="p-2.5 rounded-xl bg-stone-100/80 border border-stone-200/50">
                {card.icon}
              </div>
              <span className={`text-xs px-2.5 py-0.5 rounded-full font-semibold border ${card.badgeColor}`}>
                {card.badge}
              </span>
            </div>

            <div>
              <div className="text-4xl font-extrabold text-stone-900 tracking-tight mb-1 font-serif">
                {card.value}
              </div>
              <div className="text-xs font-bold text-stone-500 uppercase tracking-wider">
                {card.title}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Dashboard;
