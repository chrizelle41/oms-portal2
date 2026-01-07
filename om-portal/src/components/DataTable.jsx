import React from "react";

export default function DataTable({ files, loading, onRowClick }) {
  if (loading) {
    return (
      <div className="p-20 text-center text-slate-500 animate-pulse font-bold tracking-widest">
        LOADING DATABASE...
      </div>
    );
  }

  if (files.length === 0) {
    return (
      <div className="p-20 text-center">
        <p className="text-slate-500 font-medium">
          No files found matching your criteria.
        </p>
      </div>
    );
  }

  return (
    <div className="w-full">
      <table className="w-full text-left border-separate border-spacing-0 table-auto">
        <thead>
          <tr className="sticky top-0 z-20 bg-[#0B0F1A]/80 backdrop-blur-md">
            <th className="px-6 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] border-b border-white/10 min-w-[250px]">
              Filename
            </th>
            <th className="px-6 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] border-b border-white/10 min-w-[120px]">
              System
            </th>
            <th className="px-6 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] border-b border-white/10 min-w-[150px]">
              Asset Hint
            </th>
            <th className="px-6 py-5 text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] border-b border-white/10 min-w-[120px]">
              Building
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-white/5">
          {files.map((file, index) => (
            <tr
              key={file.document_id || index}
              onClick={() => onRowClick && onRowClick(file)}
              ß
              className="hover:bg-white/[0.04] transition-all duration-200 group cursor-pointer"
            >
              <td className="px-6 py-5 text-sm font-bold text-blue-400/90 group-hover:text-blue-300 break-words">
                {file.filename}
              </td>
              <td className="px-6 py-5 text-sm">
                <span
                  className={`px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-wider border ${getSystemStyles(
                    file.system
                  )}`}
                >
                  {file.system || "General"}
                </span>
              </td>
              <td className="px-6 py-5 text-sm font-mono text-slate-500 italic">
                {file.asset_hint || "—"}
              </td>
              <td className="px-6 py-5 text-sm text-slate-400 font-medium">
                {file.building || "Main Block"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function getSystemStyles(system) {
  switch (system?.toUpperCase()) {
    case "HVAC":
      return "bg-orange-500/10 text-orange-400 border-orange-500/20";
    case "ELECTRICAL":
      return "bg-yellow-500/10 text-yellow-400 border-yellow-500/20";
    case "FIRE":
      return "bg-red-500/10 text-red-400 border-red-500/20";
    case "PLUMBING":
      return "bg-blue-500/10 text-blue-400 border-blue-500/20";
    default:
      return "bg-slate-500/10 text-slate-400 border-slate-500/20";
  }
}
