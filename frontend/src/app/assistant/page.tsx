'use client';
import { useState, useRef, useEffect } from 'react';
import { api } from '@/lib/api';
import { AgentResponse } from '@/types/api';
import { Send, Loader2, Wrench, FileText, Clock, RefreshCcw } from 'lucide-react';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  metadata?: AgentResponse;
}

const SUGGESTED_PROMPTS = [
  "What is the stock status of RM-101?",
  "What is the status of machine M-101?",
  "What should happen if machine temperature exceeds the safety threshold?"
];

export default function AssistantPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSubmit = async (text: string) => {
    if (!text.trim() || isLoading) return;

    const userMessage: Message = { id: Date.now().toString(), role: 'user', content: text.trim() };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await api.agent.query(text.trim());
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.answer,
        metadata: response
      };
      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `Error: ${error instanceof Error ? error.message : String(error)}`
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex h-full flex-col">
      <div className="flex-1 overflow-y-auto rounded-lg border border-slate-800 bg-slate-900/30 p-4">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center space-y-6 text-slate-500">
            <div className="text-center">
              <h2 className="text-xl font-semibold text-slate-300">Manufacturing AI Assistant</h2>
              <p className="mt-2 text-sm">Ask me about inventory, production status, or operating procedures.</p>
            </div>
            <div className="flex flex-col gap-2">
              {SUGGESTED_PROMPTS.map((prompt, i) => (
                <button
                  key={i}
                  onClick={() => handleSubmit(prompt)}
                  className="rounded-full border border-slate-700 bg-slate-800/50 px-4 py-2 text-sm text-slate-300 transition-colors hover:bg-slate-700 hover:text-white"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-6 pb-4">
            {messages.map((msg) => (
              <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[80%] rounded-xl px-4 py-3 ${msg.role === 'user' ? 'bg-blue-600 text-white' : 'bg-slate-800 text-slate-200'}`}>
                  <div className="whitespace-pre-wrap">{msg.content}</div>

                  {msg.metadata && (
                    <div className="mt-4 space-y-2 border-t border-slate-700 pt-3 text-sm">
                      {msg.metadata.tools_used.length > 0 && (
                        <details className="group">
                          <summary className="flex cursor-pointer items-center text-slate-400 hover:text-slate-300">
                            <Wrench className="mr-2 h-4 w-4" /> Tools Used ({msg.metadata.tools_used.length})
                          </summary>
                          <ul className="mt-2 list-inside list-disc text-xs text-slate-500">
                            {msg.metadata.tools_used.map((tool, idx) => (
                              <li key={idx}>{tool}</li>
                            ))}
                          </ul>
                        </details>
                      )}

                      {msg.metadata.sources.length > 0 && (
                        <details className="group">
                          <summary className="flex cursor-pointer items-center text-slate-400 hover:text-slate-300">
                            <FileText className="mr-2 h-4 w-4" /> Sources ({msg.metadata.sources.length})
                          </summary>
                          <ul className="mt-2 list-inside list-disc text-xs text-slate-500">
                            {msg.metadata.sources.map((src, idx) => (
                              <li key={idx}>{src.document} (score: {src.similarity_score.toFixed(2)})</li>
                            ))}
                          </ul>
                        </details>
                      )}

                      <details className="group">
                        <summary className="flex cursor-pointer items-center text-slate-400 hover:text-slate-300">
                          <Clock className="mr-2 h-4 w-4" /> Execution Details
                        </summary>
                        <div className="mt-2 grid grid-cols-2 gap-2 text-xs text-slate-500">
                          <div>Iterations: <span className="text-slate-300">{msg.metadata.metadata.iterations}</span></div>
                          <div>Time: <span className="text-slate-300">{msg.metadata.metadata.execution_time_ms}ms</span></div>
                          <div>Status: <span className="text-slate-300">{msg.metadata.metadata.status}</span></div>
                        </div>
                      </details>
                    </div>
                  )}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="flex items-center rounded-xl bg-slate-800 px-4 py-3 text-slate-400">
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Processing...
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      <div className="mt-4 flex items-end gap-2">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSubmit(input);
            }
          }}
          placeholder="Ask a question... (Shift+Enter for new line)"
          className="min-h-[50px] w-full resize-none rounded-lg border border-slate-700 bg-slate-800 p-3 text-sm text-slate-200 placeholder-slate-500 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          disabled={isLoading}
        />
        <button
          onClick={() => handleSubmit(input)}
          disabled={isLoading || !input.trim()}
          className="flex h-[50px] w-[50px] items-center justify-center rounded-lg bg-blue-600 text-white transition-colors hover:bg-blue-700 disabled:opacity-50"
        >
          <Send className="h-5 w-5" />
        </button>
      </div>
    </div>
  );
}
