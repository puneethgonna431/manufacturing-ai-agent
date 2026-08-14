// src/types/api.ts
export interface AgentResponse {
  answer: string;
  tools_used: string[];
  sources: Array<{ document: string; chunk_index: int; similarity_score: number }>;
  metadata: {
    iterations: number;
    tool_calls: number;
    execution_time_ms: number;
    status: string;
    total_tokens?: number;
    prompt_tokens?: number;
    completion_tokens?: number;
  };
}

export interface InventoryItem {
  id: number;
  product_code: string;
  product_name: string;
  current_stock: number;
  minimum_stock: number;
  warehouse: string;
  unit: string;
  created_at?: string;
  updated_at?: string;
}

export interface MachineStatus {
  id: number;
  machine_code: string;
  machine_name: string;
  production_line: string;
  temperature: number;
  status: string;
  output_units: number;
  created_at?: string;
  updated_at?: string;
}

export interface QualityRecord {
  id: number;
  batch_code: string;
  product_code: string;
  quality_status: string;
  inspection_result: string | null;
  defect_count: number;
  inspection_date: string | null;
  created_at?: string;
  updated_at?: string;
}

export interface RagStatus {
  documents: number;
  chunks: number;
  embedding_model: string;
  status: string;
}
