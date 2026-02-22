/**
 * Stat Card Component
 */

'use client';

import React from 'react';

interface StatCardProps {
  title: string;
  value: string | number;
  subtext?: string;
  icon?: string;
  variant?: 'primary' | 'success' | 'warning' | 'danger';
}

const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  subtext,
  icon,
  variant = 'primary',
}) => {
  const variantClasses: Record<string, string> = {
    primary: 'text-indigo-400 border-indigo-400/30',
    success: 'text-green-400 border-green-400/30',
    warning: 'text-amber-400 border-amber-400/30',
    danger: 'text-red-400 border-red-400/30',
  };

  return (
    <div className={`stat-card border ${variantClasses[variant]}`}>
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wide">
          {title}
        </h3>
        {icon && <span className="text-2xl">{icon}</span>}
      </div>
      <p className={`stat-value ${variantClasses[variant]}`}>{value}</p>
      {subtext && <p className="stat-subtext">{subtext}</p>}
    </div>
  );
};

export default StatCard;
