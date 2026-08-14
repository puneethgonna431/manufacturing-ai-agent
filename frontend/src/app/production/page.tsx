'use client';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { MachineStatus } from '@/types/api';
import { Activity, Power, Wrench, AlertOctagon } from 'lucide-react';

export default function ProductionPage() {
  const [machines, setMachines] = useState<MachineStatus[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.production.getAll()
      .then(setMachines)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading production data...</div>;
  if (error) return <div className="text-red-400">Error: {error}</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Production Status</h1>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {machines.map((machine) => {
          const isRunning = machine.status === 'RUNNING';
          const isMaintenance = machine.status === 'MAINTENANCE';
          const isIdle = machine.status === 'STOPPED';
          const isOffline = machine.status === 'WARNING';

          return (
            <div key={machine.id} className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 shadow-sm">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-bold text-slate-200">{machine.machine_name} ({machine.machine_code})</h3>

                {isRunning && <span className="flex items-center gap-1 rounded-md bg-green-900/30 px-2 py-1 text-xs font-medium text-green-400 border border-green-800/50"><Activity className="h-3 w-3"/> Running</span>}
                {isMaintenance && <span className="flex items-center gap-1 rounded-md bg-amber-900/30 px-2 py-1 text-xs font-medium text-amber-400 border border-amber-800/50"><Wrench className="h-3 w-3"/> Maintenance</span>}
                {isIdle && <span className="flex items-center gap-1 rounded-md bg-blue-900/30 px-2 py-1 text-xs font-medium text-blue-400 border border-blue-800/50"><Power className="h-3 w-3"/> Stopped</span>}
                {isOffline && <span className="flex items-center gap-1 rounded-md bg-red-900/30 px-2 py-1 text-xs font-medium text-red-400 border border-red-800/50"><AlertOctagon className="h-3 w-3"/> Warning</span>}
              </div>

              <div className="mt-4 grid grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-slate-500">Temperature</p>
                  <p className={`text-lg font-medium ${machine.temperature > 80 ? 'text-red-400' : 'text-slate-300'}`}>{machine.temperature}°C</p>
                </div>
                <div>
                  <p className="text-xs text-slate-500">Output Units</p>
                  <p className="text-lg font-medium text-slate-300">{machine.output_units}</p>
                </div>
                <div className="col-span-2">
                  <p className="text-xs text-slate-500">Production Line</p>
                  <p className="text-sm text-slate-300">{machine.production_line}</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
      {machines.length === 0 && <div className="text-slate-500">No machines found.</div>}
    </div>
  );
}
