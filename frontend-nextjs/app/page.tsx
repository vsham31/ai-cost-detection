/**
 * Dashboard Page - Main Home Page
 */

'use client';

import { useEffect, useState } from 'react';
import PageLayout from '@/components/PageLayout';
import StatCard from '@/components/StatCard';
import ChartCard from '@/components/ChartCard';
import { apiClient, HealthResponse } from '@/lib/api-client';
import toast from 'react-hot-toast';

export default function Dashboard() {
  const [healthStatus, setHealthStatus] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAPIHealth();
  }, []);

  const checkAPIHealth = async () => {
    try {
      const health = await apiClient.healthCheck();
      setHealthStatus(health);
      toast.success('✓ Backend is online and ready');
    } catch (error) {
      toast.error('✕ Could not connect to backend. Please start the FastAPI server on http://localhost:8001');
      console.error('Health check failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <PageLayout
      title="💹 Dashboard"
      description="Real-time Cost Tracking & System Overview"
    >
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
        <StatCard
          icon="💰"
          title="Monthly Spend"
          value="$0.00"
          subtext="₹0.00"
          variant="primary"
        />
        <StatCard
          icon="📊"
          title="Budget Used"
          value="0%"
          subtext="of ₹83,500"
          variant="warning"
        />
        <StatCard
          icon="🔢"
          title="API Calls"
          value="0"
          subtext="this month"
          variant="primary"
        />
        <StatCard
          icon="📈"
          title="Cost Trend"
          value="Stable"
          subtext="±0% MoM"
          variant="success"
        />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <ChartCard title="Spending by Provider (Last 30 Days)">
          <div className="h-64 bg-slate-700/30 rounded-lg flex items-center justify-center">
            <p className="text-slate-400">Chart will appear here</p>
          </div>
        </ChartCard>

        <ChartCard title="Daily Cost Trend">
          <div className="h-64 bg-slate-700/30 rounded-lg flex items-center justify-center">
            <p className="text-slate-400">Chart will appear here</p>
          </div>
        </ChartCard>
      </div>

      {/* System Status */}
      <div className="mt-12">
        <h2 className="text-xl font-bold text-white mb-4">⚙️ System Status</h2>
        <div className="stat-card">
          {loading ? (
            <p className="text-slate-400">Checking system status...</p>
          ) : healthStatus ? (
            <>
              <p className="text-green-400 font-semibold">✓ API Status: ONLINE</p>
              <p className="text-slate-400 text-sm mt-2">
                Environment: {healthStatus.environment} | Debug: {healthStatus.debug ? 'Yes' : 'No'}
              </p>
            </>
          ) : (
            <>
              <p className="text-red-400 font-semibold">✕ API Status: OFFLINE</p>
              <p className="text-slate-400 text-sm mt-2">
                Make sure the backend server is running on http://localhost:8001
              </p>
            </>
          )}
        </div>
      </div>

      {/* Quick Start Guide */}
      <div className="mt-12 bg-slate-800 border border-slate-700 rounded-lg p-6">
        <h2 className="text-xl font-bold text-white mb-4">🚀 Quick Start</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <a
            href="/calculator"
            className="p-4 bg-slate-700 hover:bg-slate-600 rounded-lg transition"
          >
            <p className="font-semibold text-indigo-300">🧮 Calculator</p>
            <p className="text-sm text-slate-400 mt-1">Calculate API costs</p>
          </a>
          <a
            href="/comparator"
            className="p-4 bg-slate-700 hover:bg-slate-600 rounded-lg transition"
          >
            <p className="font-semibold text-indigo-300">⚖️ Comparator</p>
            <p className="text-sm text-slate-400 mt-1">Compare models</p>
          </a>
          <a
            href="/predictor"
            className="p-4 bg-slate-700 hover:bg-slate-600 rounded-lg transition"
          >
            <p className="font-semibold text-indigo-300">📈 Predictor</p>
            <p className="text-sm text-slate-400 mt-1">Predict spending</p>
          </a>
          <a
            href="/optimizer"
            className="p-4 bg-slate-700 hover:bg-slate-600 rounded-lg transition"
          >
            <p className="font-semibold text-indigo-300">✨ Optimizer</p>
            <p className="text-sm text-slate-400 mt-1">Get recommendations</p>
          </a>
        </div>
      </div>
    </PageLayout>
  );
}
