'use client';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { InventoryItem } from '@/types/api';
import { AlertTriangle, CheckCircle2, AlertCircle } from 'lucide-react';

export default function InventoryPage() {
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.inventory.getAll()
      .then(setItems)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading inventory data...</div>;
  if (error) return <div className="text-red-400">Error: {error}</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Inventory Status</h1>
      </div>

      <div className="rounded-lg border border-slate-800 bg-slate-900/50 overflow-hidden">
        <table className="min-w-full divide-y divide-slate-800">
          <thead className="bg-slate-900">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Product</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Code</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Location</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Quantity</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-slate-400">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 bg-slate-900/30">
            {items.map((item) => {
              const isCritical = item.current_stock === 0;
              const isLow = item.current_stock > 0 && item.current_stock <= item.minimum_stock;

              return (
                <tr key={item.id}>
                  <td className="whitespace-nowrap px-6 py-4 text-sm font-medium text-slate-200">{item.product_name}</td>
                  <td className="whitespace-nowrap px-6 py-4 text-sm text-slate-400">{item.product_code}</td>
                  <td className="whitespace-nowrap px-6 py-4 text-sm text-slate-400">{item.warehouse}</td>
                  <td className="whitespace-nowrap px-6 py-4 text-sm text-slate-200">
                    {item.current_stock} {item.unit}
                  </td>
                  <td className="whitespace-nowrap px-6 py-4 text-sm">
                    {isCritical ? (
                      <span className="inline-flex items-center gap-1 rounded-full bg-red-900/30 px-2 py-1 text-xs font-medium text-red-400 border border-red-800/50">
                        <AlertCircle className="h-3 w-3" /> Critical Out of Stock
                      </span>
                    ) : isLow ? (
                      <span className="inline-flex items-center gap-1 rounded-full bg-amber-900/30 px-2 py-1 text-xs font-medium text-amber-400 border border-amber-800/50">
                        <AlertTriangle className="h-3 w-3" /> Low Stock
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 rounded-full bg-green-900/30 px-2 py-1 text-xs font-medium text-green-400 border border-green-800/50">
                        <CheckCircle2 className="h-3 w-3" /> Healthy
                      </span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {items.length === 0 && <div className="p-6 text-center text-slate-500">No inventory items found.</div>}
      </div>
    </div>
  );
}
