'use client';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { Server, Cpu, Database, Network } from 'lucide-react';

export default function SystemPage() {
  const [apiConnected, setApiConnected] = useState<boolean | null>(null);

  useEffect(() => {
    // A simple test to see if the backend responds
    api.rag.getStatus()
      .then(() => setApiConnected(true))
      .catch(() => setApiConnected(false));
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">System Status</h1>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-900/30 text-blue-400">
              <Network className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-lg font-medium text-white">Backend API</h3>
              <div className="flex items-center gap-2 text-sm">
                {apiConnected === null ? (
                  <span className="text-slate-500">Checking...</span>
                ) : apiConnected ? (
                  <span className="flex items-center gap-1 text-green-400"><div className="h-2 w-2 rounded-full bg-green-400"></div> Connected</span>
                ) : (
                  <span className="flex items-center gap-1 text-red-400"><div className="h-2 w-2 rounded-full bg-red-400"></div> Disconnected</span>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-purple-900/30 text-purple-400">
              <Cpu className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-lg font-medium text-white">AI Model</h3>
              <p className="text-sm text-slate-400">llama3.1:8b (Local Ollama)</p>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-900/30 text-emerald-400">
              <Database className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-lg font-medium text-white">Vector Database</h3>
              <p className="text-sm text-slate-400">ChromaDB</p>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-amber-900/30 text-amber-400">
              <Server className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-lg font-medium text-white">Tool Protocol</h3>
              <p className="text-sm text-slate-400">Model Context Protocol (MCP)</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
