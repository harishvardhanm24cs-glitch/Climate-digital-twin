import React, { useState } from 'react';

interface MetadataViewerProps {
  metadata: Record<string, unknown>;
}

export const MetadataViewer: React.FC<MetadataViewerProps> = ({ metadata }) => {
  const [copied, setCopied] = useState(false);
  const jsonString = JSON.stringify(metadata, null, 2);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(jsonString);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-3">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Repository Metadata</h3>
          <p className="text-[10px] text-slate-500 mt-0.5">Lineage, version, and source information</p>
        </div>
        <button
          onClick={handleCopy}
          aria-label="Copy metadata JSON to clipboard"
          className="text-[10px] px-3 py-1.5 bg-slate-800 border border-slate-700 rounded-lg text-slate-300 hover:text-slate-100 hover:bg-slate-700 transition-all font-semibold"
        >
          {copied ? '✓ Copied' : '📋 Copy JSON'}
        </button>
      </div>

      <div className="bg-[#06101C] border border-slate-850 rounded-lg overflow-auto max-h-72 p-4">
        <pre className="text-[11px] font-mono text-slate-300 leading-relaxed whitespace-pre-wrap">
          {jsonString}
        </pre>
      </div>
    </div>
  );
};
export default MetadataViewer;
