"use client";

import { useState } from "react";
import {
  BarChart3,
  BrainCircuit,
  DatabaseZap,
  GitCompareArrows,
  LayoutDashboard,
  Menu,
  Network,
  Search,
  Settings2,
  X
} from "lucide-react";
import { cn } from "@/lib/utils";

export type SectionKey =
  | "hero"
  | "dataset"
  | "control"
  | "memory-user"
  | "memory-item"
  | "model"
  | "similarity"
  | "comparison";

type NavItem = {
  key: SectionKey;
  label: string;
  icon: typeof BarChart3;
};

const navItems: NavItem[] = [
  { key: "hero", label: "Inicio", icon: LayoutDashboard },
  { key: "dataset", label: "Dataset", icon: DatabaseZap },
  { key: "control", label: "Control", icon: Settings2 },
  { key: "memory-user", label: "Usuario-Usuario", icon: Network },
  { key: "memory-item", label: "Item-Item", icon: BarChart3 },
  { key: "model", label: "Modelo SVD", icon: BrainCircuit },
  { key: "similarity", label: "Similitud", icon: Search },
  { key: "comparison", label: "Comparacion", icon: GitCompareArrows }
];

type SidebarProps = {
  activeSection: SectionKey;
  onNavigate: (section: SectionKey) => void;
};

export function Sidebar({ activeSection, onNavigate }: SidebarProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleNav = (section: SectionKey) => {
    onNavigate(section);
    setMobileOpen(false);
  };

  return (
    <>
      {/* Mobile hamburger button */}
      <button
        onClick={() => setMobileOpen(true)}
        className="fixed top-4 left-4 z-50 flex h-9 w-9 items-center justify-center rounded-xl border border-white/10 bg-[#0a0820]/80 backdrop-blur-md lg:hidden"
        aria-label="Abrir menu"
      >
        <Menu className="h-5 w-5 text-slate-300" />
      </button>

      {/* Mobile backdrop */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden" onClick={() => setMobileOpen(false)} />
      )}

      <aside
        className={cn(
          "glass-sidebar fixed inset-y-0 left-0 z-40 flex w-[256px] flex-col transition-transform duration-300",
          mobileOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        )}
      >
        {/* Mobile close button */}
        <div className="flex items-center justify-between px-5 py-5 lg:pt-5">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-500/20 ring-1 ring-violet-500/30">
              <span className="text-sm font-extrabold text-violet-300">SR</span>
            </div>
            <div>
              <div className="text-[13px] font-bold tracking-tight text-slate-100">
                Sist. Recomendacion
              </div>
              <div className="text-[10px] text-slate-500">Colaborativa</div>
            </div>
          </div>
          <button
            onClick={() => setMobileOpen(false)}
            className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 hover:bg-white/5 lg:hidden"
            aria-label="Cerrar menu"
          >
            <X className="h-4 w-4 text-slate-400" />
          </button>
        </div>

        <div className="mx-4 mb-5 border-b border-white/5" />

        {/* Navigation */}
        <nav className="flex-1 space-y-1 overflow-y-auto px-3" aria-label="Navegacion principal">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeSection === item.key;
            return (
              <button
                key={item.key}
                onClick={() => handleNav(item.key)}
                className={cn(
                  "flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200",
                  isActive
                    ? "bg-violet-500/10 text-violet-300 ring-1 ring-violet-500/20"
                    : "text-slate-400 hover:bg-white/5 hover:text-slate-200"
                )}
              >
                <Icon className={cn("h-5 w-5 shrink-0", isActive ? "text-violet-400" : "text-slate-500")} />
                <span className="truncate">{item.label}</span>
                {isActive && (
                  <div className="ml-auto h-1.5 w-1.5 rounded-full bg-violet-400 shadow-[0_0_10px_rgba(139,92,246,0.6)]" />
                )}
              </button>
            );
          })}
        </nav>

        {/* Footer */}
        <div className="mx-4 mt-auto border-t border-white/5 pt-4 pb-5">
          <div className="rounded-xl bg-white/[0.03] p-3 ring-1 ring-white/5">
            <div className="flex items-center gap-2 text-[10px] font-medium uppercase tracking-widest text-slate-500">
              <span className="h-1.5 w-1.5 rounded-full bg-violet-400" />
              Stack
            </div>
            <div className="mt-2 space-y-1.5 text-[11px] text-slate-400">
              <div className="flex items-center gap-2">
                <span className="h-1 w-1 rounded-full bg-amber-400/60" />
                Next.js + shadcn/ui
              </div>
              <div className="flex items-center gap-2">
                <span className="h-1 w-1 rounded-full bg-cyan-400/60" />
                FastAPI + NumPy
              </div>
              <div className="flex items-center gap-2">
                <span className="h-1 w-1 rounded-full bg-emerald-400/60" />
                MovieLens Dataset
              </div>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}
