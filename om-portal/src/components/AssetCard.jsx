import React from "react";
import { FileText, Star, Archive, RefreshCcw } from "lucide-react";

export default function AssetCard({
  asset,
  onFavorite,
  onArchive,
  onUnarchive,
}) {
  return (
    <div className="group bg-white dark:bg-[#161B22]/40 border border-slate-200 dark:border-white/10 rounded-[2rem] overflow-hidden flex flex-col relative transition-all duration-300 hover:scale-[1.03] active:scale-95 hover:shadow-2xl cursor-pointer">
      <div className="h-44 relative overflow-hidden">
        <img
          src={asset.img}
          className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110"
          alt={asset.name}
        />

        <div className="absolute top-4 right-4 flex flex-col gap-2">
          <button
            onClick={(e) => {
              e.stopPropagation();
              onFavorite(asset.id);
            }}
            className={`p-2.5 rounded-xl transition-all active:scale-90 shadow-lg backdrop-blur-md ${
              asset.isFavorite
                ? "bg-yellow-500 text-white"
                : "bg-white/80 dark:bg-black/40 text-slate-400 hover:text-yellow-500"
            }`}
          >
            <Star size={16} fill={asset.isFavorite ? "currentColor" : "none"} />
          </button>

          {asset.status === "archived" ? (
            <button
              onClick={(e) => {
                e.stopPropagation();
                onUnarchive(asset.id);
              }}
              className="p-2.5 rounded-xl transition-all active:scale-90 shadow-lg bg-white/80 dark:bg-black/40 text-slate-400 hover:bg-[#4F6EF7] hover:text-white backdrop-blur-md"
            >
              <RefreshCcw size={16} />
            </button>
          ) : (
            <button
              onClick={(e) => {
                e.stopPropagation();
                onArchive(asset);
              }}
              className="p-2.5 rounded-xl transition-all active:scale-90 shadow-lg bg-white/80 dark:bg-black/40 text-slate-400 hover:bg-red-500 hover:text-white backdrop-blur-md"
            >
              <Archive size={16} />
            </button>
          )}
        </div>
      </div>

      <div className="p-6 flex-1 flex flex-col">
        <h3 className="font-bold text-slate-900 dark:text-white text-lg truncate mb-4">
          {asset.name}
        </h3>

        <div className="flex items-center gap-4 mt-auto">
          <div className="flex items-center gap-1 text-slate-500 text-[10px] font-bold uppercase tracking-wider">
            <FileText size={12} /> {asset.docs || 0} documents
          </div>
        </div>
      </div>
    </div>
  );
}
