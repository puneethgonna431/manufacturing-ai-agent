'use client';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { RagStatus } from '@/types/api';
import { Database, FileText, Layers, Hash, CheckCircle2 } from 'lucide-react';

export default function KnowledgePage() {
  const [status, setStatus] = useState<RagStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.rag.getStatus()
      .then(setStatus)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading knowledge base data...</div>;
  if (error) return <div className="text-red-400">Error: {error}</div>;
  if (!status) return null;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Knowledge Base (RAG)</h1>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-slate-400">Status</h3>
            <Database className="h-5 w-5 text-slate-500" />
          </div>
          <div className="mt-4 flex items-center gap-2">
            <CheckCircle2 className="h-6 w-6 text-green-500" />
            <span className="text-2xl font-bold text-white capitalize">{status.status}</span>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-slate-400">Documents Indexed</h3>
            <FileText className="h-5 w-5 text-slate-500" />
          </div>
          <p className="mt-4 text-3xl font-bold text-white">{status.documents}</p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-slate-400">Vector Chunks</h3>
            <Layers className="h-5 w-5 text-slate-500" />
          </div>
          <p className="mt-4 text-3xl font-bold text-white">{status.chunks}</p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-slate-400">Embedding Model</h3>
            <Hash className="h-5 w-5 text-slate-500" />
          </div>
          <p className="mt-4 truncate text-sm font-medium text-slate-300" title={status.embedding_model}>
            {status.embedding_model}
          </p>
        </div>
      </div>
    </div>
  );
}
