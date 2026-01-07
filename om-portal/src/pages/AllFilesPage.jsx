import React, { useState, useEffect } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import DataTable from "../components/DataTable";

export default function AllFilesPage({
  files,
  loading,
  isDarkMode,
  onPreview,
  globalSearch,
}) {
  const [activeFilter, setActiveFilter] = useState("All");
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 10;

  useEffect(() => {
    setCurrentPage(1);
  }, [globalSearch, activeFilter]);

  const filteredFiles = files.filter((file) => {
    const matchesFilter =
      activeFilter === "All" || file.system === activeFilter;

    const searchLower = globalSearch.toLowerCase();
    const matchesSearch =
      file.filename.toLowerCase().includes(searchLower) ||
      (file.asset_hint &&
        file.asset_hint.toLowerCase().includes(searchLower)) ||
      (file.system && file.system.toLowerCase().includes(searchLower));

    return matchesFilter && matchesSearch;
  });

  const totalPages = Math.ceil(filteredFiles.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const paginatedFiles = filteredFiles.slice(
    startIndex,
    startIndex + itemsPerPage
  );

  return (
    <div className="flex flex-col h-full animate-in fade-in duration-500 min-w-0">
      {/* Filter Buttons */}
      <div className="flex gap-2 mb-6 overflow-x-auto pb-2 no-scrollbar shrink-0">
        {["All", "HVAC", "Electrical", "Fire", "Plumbing"].map((f) => (
          <button
            key={f}
            onClick={() => setActiveFilter(f)}
            className={`px-6 py-2 rounded-full text-sm font-semibold border whitespace-nowrap transition-all ${
              activeFilter === f
                ? "bg-white text-black border-white shadow-lg"
                : "bg-white/5 border-white/10 text-slate-400 hover:bg-white/10"
            }`}
          >
            {f}
          </button>
        ))}
      </div>

      {/* Table Container */}
      <div
        className={`flex-1 min-h-0 border rounded-[2rem] overflow-hidden shadow-2xl flex flex-col ${
          isDarkMode
            ? "bg-white/[0.02] border-white/10"
            : "bg-white border-slate-200"
        }`}
      >
        <div className="flex-1 overflow-auto custom-scrollbar">
          <DataTable
            files={paginatedFiles}
            loading={loading}
            onRowClick={onPreview}
          />
        </div>

        {/* Pagination Footer */}
        <div
          className={`p-4 border-t flex items-center justify-between shrink-0 ${
            isDarkMode
              ? "border-white/10 bg-white/[0.02]"
              : "border-slate-100 bg-slate-50/50"
          }`}
        >
          <span className="text-xs text-slate-500 font-medium ml-4">
            Showing {filteredFiles.length > 0 ? startIndex + 1 : 0} to{" "}
            {Math.min(startIndex + itemsPerPage, filteredFiles.length)} of{" "}
            {filteredFiles.length}
          </span>

          <div className="flex items-center gap-2 mr-4">
            <button
              disabled={currentPage === 1}
              onClick={() => setCurrentPage((prev) => prev - 1)}
              className={`p-2 rounded-xl border transition-all disabled:opacity-30 ${
                isDarkMode
                  ? "border-white/10 hover:bg-white/5 text-white"
                  : "border-slate-200 hover:bg-slate-100 text-slate-600"
              }`}
            >
              <ChevronLeft size={20} />
            </button>
            <span
              className={`text-sm font-bold px-4 ${
                isDarkMode ? "text-white" : "text-slate-900"
              }`}
            >
              {currentPage}{" "}
              <span className="text-slate-500 font-medium">
                / {totalPages || 1}
              </span>
            </span>
            <button
              disabled={currentPage === totalPages || totalPages === 0}
              onClick={() => setCurrentPage((prev) => prev + 1)}
              className={`p-2 rounded-xl border transition-all disabled:opacity-30 ${
                isDarkMode
                  ? "border-white/10 hover:bg-white/5 text-white"
                  : "border-slate-200 hover:bg-slate-100 text-slate-600"
              }`}
            >
              <ChevronRight size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
