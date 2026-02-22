/**
 * Chart Card Component
 */

'use client';

import React from 'react';

interface ChartCardProps {
  title: string;
  children: React.ReactNode;
}

const ChartCard: React.FC<ChartCardProps> = ({ title, children }) => {
  return (
    <div className="card mt-8">
      <h3 className="text-lg font-semibold text-white mb-6">{title}</h3>
      <div className="relative">
        {children}
      </div>
    </div>
  );
};

export default ChartCard;
