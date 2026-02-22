/**
 * Page Layout Component
 */

'use client';

import React from 'react';
import Navbar from './Navbar';

interface PageLayoutProps {
  children: React.ReactNode;
  title?: string;
  description?: string;
}

const PageLayout: React.FC<PageLayoutProps> = ({ children, title, description }) => {
  return (
    <div className="min-h-screen bg-slate-900">
      <Navbar />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {title && (
          <div className="mb-8">
            <h1 className="section-title">{title}</h1>
            {description && <p className="text-slate-400">{description}</p>}
          </div>
        )}
        {children}
      </main>
      <footer className="border-t border-slate-700 mt-12 py-8 text-center text-slate-400">
        <p>AI Cost Detection System | v1.0.0 | Built with Next.js + TypeScript</p>
      </footer>
    </div>
  );
};

export default PageLayout;
