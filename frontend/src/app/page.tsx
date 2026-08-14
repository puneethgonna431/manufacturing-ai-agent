'use client';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { InventoryItem, MachineStatus, QualityRecord, RagStatus } from '@/types/api';
import { Box, Activity, ShieldCheck, Database, AlertTriangle } from 'lucide-react';

export default function Dashboard() {
  const [inventory, setInventory] = useState<InventoryItem[] | null>(null);
  const [production, setProduction] = useState<MachineStatus[] | null>(null);
  const [quality, setQuality] = useState<QualityRecord[] | null>(null);
  const [rag, setRag] = useState<RagStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      const results = await Promise.allSettled([
        api.inventory.getAll(),
        api.production.getAll(),
        api.quality.getAll(),
        api.rag.getStatus(),
      ]);

      if (results[0].status === 'fulfilled') setInventory(results[0].value);
      if (results[1].status === 'fulfilled') setProduction(results[1].value);
      if (results[2].status === 'fulfilled') setQuality(results[2].value);
      if (results[3].status === 'fulfilled') setRag(results[3].value);

      setLoading(false);
    };
    fetchData();
  }, []);

  if (loading) {
    return <div className="flex h-full items-center justify-center">Loading dashboard data...</div>;
  }

  const lowStockCount = inventory ? inventory.filter(i => i.current_stock <= i.minimum_stock).length : 0;
  const runningMachines = production ? production.filter(m => m.status === 'RUNNING').length : 0;
  const passedQuality = quality ? quality.filter(q => q.quality_status === 'PASSED').length : 0;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Overview Dashboard</h1>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        <DashboardCard
          title="Inventory Alerts"
          value={inventory ? lowStockCount.toString() : 'N/A'}
          subtitle="Items below threshold"
          icon={Box}
          critical={lowStockCount > 0}
        />
        <DashboardCard
          title="Active Production"
          value={production ? `${runningMachines}/${production.length}` : 'N/A'}
          subtitle="Machines running"
          icon={Activity}
        />
        <DashboardCard
          title="Quality Pass Rate"
          value={quality && quality.length > 0 ? `${Math.round((passedQuality / quality.length) * 100)}%` : (quality ? '0%' : 'N/A')}
          subtitle="Recent inspections"
          icon={ShieldCheck}
        />
        <DashboardCard
          title="Knowledge Base"
          value={rag ? rag.documents.toString() : 'N/A'}
          subtitle="Documents indexed"
          icon={Database}
        />
      </div>
    </div>
  );
}

function DashboardCard({ title, value, subtitle, icon: Icon, critical = false }: any) {
  return (
    <div className={`rounded-xl border p-6 shadow-sm ${critical ? 'border-red-800/50 bg-red-950/20' : 'border-slate-800 bg-slate-900/50'}`}>
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-medium text-slate-400">{title}</h3>
        <Icon className={`h-5 w-5 ${critical ? 'text-red-400' : 'text-slate-500'}`} />
      </div>
      <div className="mt-4">
        <p className={`text-3xl font-bold ${critical ? 'text-red-400' : 'text-white'}`}>{value}</p>
        <p className="mt-1 text-xs text-slate-500">{subtitle}</p>
      </div>
    </div>
  );
}
