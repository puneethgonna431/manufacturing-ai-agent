'use client';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { QualityRecord } from '@/types/api';
import { CheckCircle2, XCircle, Clock } from 'lucide-react';

export default function QualityPage() {
  const [records, setRecords] = useState<QualityRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.quality.getAll()
      .then(setRecords)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading quality data...</div>;
  if (error) return <div className="text-red-400">Error: {error}</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Quality Inspections</h1>

      <div className="rounded-lg border border-slate-800 bg-slate-900/50 overflow-hidden">
        <table className="min-w-full divide-y divide-slate-800">
          <thead className="bg-slate-900">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Batch Number</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Product Code</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Result</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 bg-slate-900/30">
            {records.map((record) => (
              <tr key={record.id}>
                <td className="whitespace-nowrap px-6 py-4 text-sm font-medium text-slate-200">{record.batch_code}</td>
                <td className="whitespace-nowrap px-6 py-4 text-sm text-slate-400">{record.product_code}</td>
                <td className="whitespace-nowrap px-6 py-4 text-sm text-slate-400">{record.defect_count} defects</td>
                <td className="whitespace-nowrap px-6 py-4 text-sm text-slate-400">{record.inspection_date ? new Date(record.inspection_date).toLocaleString() : 'N/A'}</td>
                <td className="whitespace-nowrap px-6 py-4 text-sm">
                  {record.quality_status === 'PASSED' && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-green-900/30 px-2 py-1 text-xs font-medium text-green-400 border border-green-800/50">
                      <CheckCircle2 className="h-3 w-3" /> Passed
                    </span>
                  )}
                  {record.quality_status === 'FAILED' && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-red-900/30 px-2 py-1 text-xs font-medium text-red-400 border border-red-800/50">
                      <XCircle className="h-3 w-3" /> Failed
                    </span>
                  )}
                  {(record.quality_status === 'PENDING' || record.quality_status === 'HOLD') && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-slate-800 px-2 py-1 text-xs font-medium text-slate-400 border border-slate-700">
                      <Clock className="h-3 w-3" /> {record.quality_status}
                    </span>
                  )}
                </td>
                <td className="px-6 py-4 text-sm text-slate-500 max-w-xs truncate" title={record.inspection_result || ''}>
                  {record.inspection_result || '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {records.length === 0 && <div className="p-6 text-center text-slate-500">No quality records found.</div>}
      </div>
    </div>
  );
}
