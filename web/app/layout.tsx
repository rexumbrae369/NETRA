import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "NETRA — National Evidence, Trends & Reasoning Atlas",
  description: "Verification-first AI-harm accountability observatory for India.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-obsidian text-slate-100 antialiased">
        <header className="sticky top-0 z-20 border-b border-slate-800/80 bg-obsidian/85 backdrop-blur">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
            <Link href="/" className="flex items-center gap-2.5">
              <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-500/20 font-mono text-sm font-bold text-emerald-400 ring-1 ring-emerald-500/40">
                N
              </span>
              <div>
                <div className="text-sm font-bold tracking-tight text-white">NETRA</div>
                <div className="text-[10px] uppercase tracking-widest text-slate-400">
                  Evidence Observatory
                </div>
              </div>
            </Link>
            <nav className="flex items-center gap-6 text-sm text-slate-300">
              <Link href="/explore" className="transition hover:text-emerald-300">
                Explore Graph
              </Link>
              <Link href="/incident/NETRA-IN-2024-001" className="transition hover:text-emerald-300">
                Evidence Chain
              </Link>
              <Link href="/pricing" className="transition hover:text-emerald-300">
                Pricing
              </Link>
            </nav>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-6 py-10">{children}</main>
        <footer className="border-t border-slate-900 py-8 text-center text-xs text-slate-500">
          NETRA v1.0 · MIT + CC-BY-4.0 · Five-gate verification powered by Rust (<code className="font-mono">netra-verify</code>)
        </footer>
      </body>
    </html>
  );
}
