/**
 * Navigation Bar Component
 */

'use client';

import Link from 'next/link';
import { useState } from 'react';

interface NavLink {
  label: string;
  href: string;
}

const Nav: React.FC = () => {
  const [activeLink, setActiveLink] = useState('dashboard');

  const navLinks: NavLink[] = [
    { label: 'Dashboard', href: '/' },
    { label: 'Calculator', href: '/calculator' },
    { label: 'Comparator', href: '/comparator' },
    { label: 'Predictor', href: '/predictor' },
    { label: 'Optimizer', href: '/optimizer' },
  ];

  return (
    <nav className="bg-gradient-primary sticky top-0 z-50 shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-20">
          {/* Brand */}
          <div className="flex-shrink-0">
            <h1 className="text-2xl font-bold text-white">🧠 AI Cost Detection</h1>
            <p className="text-sm text-white/90">Multi-Modal LLM Cost Tracking</p>
          </div>

          {/* Navigation Links */}
          <div className="flex gap-8">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-all ${
                  activeLink === link.href.slice(1) || link.href === '/'
                    ? 'bg-white/20 text-white'
                    : 'text-white/80 hover:bg-white/10'
                }`}
                onClick={() =>
                  setActiveLink(link.href === '/' ? 'dashboard' : link.href.slice(1))
                }
              >
                {link.label}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Nav;
