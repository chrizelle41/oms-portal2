import React, { useState } from "react";
import {
  X,
  User,
  Calendar,
  Database,
  FileText,
  CheckCircle,
  Info,
} from "lucide-react";

export default function DocumentPreviewDrawer({
  document,
  onClose,
  isDarkMode,
}) {
  const [activeTab, setActiveTab] = useState("details");

  if (!document) return null;

  const previewUrl = document.isLocal
    ? document.localUrl
    : `http://localhost:8000/preview/${document.id}`;

  return (
    <>
      <div
        className="fixed inset-0 bg-black/40 backdrop-blur-sm z-[200] animate-in fade-in duration-300"
        onClick={onClose}
      />

      <div
        className={`fixed top-0 right-0 h-full w-[85%] max-w-6xl shadow-2xl z-[201] flex animate-in slide-in-from-right duration-500 ease-out ${
          isDarkMode ? "bg-[#0B0F1A] text-white" : "bg-white text-slate-900"
        }`}
      >
        <div className="flex-1 flex flex-col border-r border-inherit">
          <div className="p-6 border-b border-inherit flex justify-between items-center">
            <div className="flex items-center gap-4">
              <button
                onClick={onClose}
                className="p-2 hover:bg-slate-500/10 rounded-full transition-colors"
              >
                <X size={24} />
              </button>
              <h2 className="text-xl font-bold truncate max-w-md">
                {document.name}
              </h2>
            </div>
            <div className="flex gap-2">
              <span className="px-3 py-1 rounded-full bg-[#4F6EF7]/10 text-[#4F6EF7] text-xs font-black uppercase tracking-widest">
                {document.cat}
              </span>
            </div>
          </div>

          <div
            className={`flex-1 overflow-hidden p-8 flex justify-center ${
              isDarkMode ? "bg-black/20" : "bg-slate-50"
            }`}
          >
            <div className="w-full max-w-5xl shadow-2xl bg-white rounded-xl overflow-hidden border border-slate-200">
              <iframe
                key={document.id}
                src={previewUrl}
                title="Document Preview"
                className="w-full h-full border-none"
              />
            </div>
          </div>

          <div className="p-4 border-t border-inherit flex justify-center gap-4 text-sm font-bold text-slate-500">
            <p className="uppercase tracking-tighter text-[10px]">
              Browser Preview Mode
            </p>
          </div>
        </div>

        {/* Right Side: Metadata Sidebar */}
        <div
          className={`w-80 shrink-0 flex flex-col ${
            isDarkMode ? "bg-[#111827]" : "bg-slate-50/50"
          }`}
        >
          <div className="flex p-2 gap-1 border-b border-inherit">
            <button
              onClick={() => setActiveTab("details")}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition-all ${
                activeTab === "details"
                  ? "bg-[#4F6EF7] text-white shadow-md"
                  : "text-slate-400 hover:text-slate-600"
              }`}
            >
              Details
            </button>
            <button
              onClick={() => setActiveTab("metadata")}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition-all ${
                activeTab === "metadata"
                  ? "bg-[#4F6EF7] text-white shadow-md"
                  : "text-slate-400 hover:text-slate-600"
              }`}
            >
              Metadata
            </button>
          </div>

          <div className="p-8 space-y-8 overflow-y-auto no-scrollbar">
            {activeTab === "details" ? (
              <>
                {/* 1. File Information */}
                <div>
                  <p className="text-[10px] font-black uppercase tracking-widest text-slate-500 mb-4">
                    File Information
                  </p>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center text-xs">
                      <div className="flex items-center gap-2 text-slate-400">
                        <Database size={14} /> <span>Size</span>
                      </div>
                      <span className="font-black">
                        {document.size || "Unknown"}
                      </span>
                    </div>
                    <div className="flex justify-between items-center text-xs">
                      <div className="flex items-center gap-2 text-slate-400">
                        <User size={14} /> <span>Uploader</span>
                      </div>
                      <span className="font-black">{document.user}</span>
                    </div>
                    <div className="flex justify-between items-center text-xs">
                      <div className="flex items-center gap-2 text-slate-400">
                        <Calendar size={14} /> <span>Date</span>
                      </div>
                      <span className="font-black">{document.date}</span>
                    </div>
                  </div>
                </div>

                {/* 2. AI Analysis Section */}
                <div
                  className={`p-5 rounded-2xl border ${
                    isDarkMode
                      ? "bg-blue-500/5 border-blue-500/20"
                      : "bg-blue-50 border-blue-100"
                  }`}
                >
                  <div className="flex items-center gap-2 text-[#4F6EF7] mb-3 font-bold text-xs uppercase tracking-tighter">
                    <Info size={14} /> AI Analysis
                  </div>
                  <p className="text-[11px] leading-relaxed text-slate-500 font-medium italic">
                    "This {document.doc_type || "document"} is categorized under
                    the {document.cat} system.
                    {document.asset_hint
                      ? ` It specifically references ${document.asset_hint}.`
                      : ""}
                    Verification complete based on O&M standards."
                  </p>
                </div>
              </>
            ) : (
              /* 3. Metadata View */
              <div>
                <p className="text-[10px] font-black uppercase tracking-widest text-slate-500 mb-4">
                  AI Metadata
                </p>
                <div className="space-y-4">
                  <div className="flex justify-between items-center text-xs">
                    <div className="flex items-center gap-2 text-slate-400">
                      <FileText size={14} /> <span>Type</span>
                    </div>
                    <span className="font-black text-[#4F6EF7]">
                      {document.doc_type || "N/A"}
                    </span>
                  </div>
                  <div className="flex justify-between items-center text-xs">
                    <div className="flex items-center gap-2 text-slate-400">
                      <CheckCircle size={14} /> <span>System</span>
                    </div>
                    <span className="font-black">{document.cat}</span>
                  </div>
                  <div className="flex justify-between items-center text-xs">
                    <div className="flex items-center gap-2 text-slate-400">
                      <Info size={14} /> <span>Asset Hint</span>
                    </div>
                    <span className="font-black px-2 py-0.5 bg-slate-500/10 rounded italic">
                      {document.asset_hint || "None"}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
