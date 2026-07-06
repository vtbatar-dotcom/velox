import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import MetricsSidebar from "@/components/MetricsSidebar";

export const metadata: Metadata = {
  title: "Velox — AI Document Workbench on Arm",
  description: "Chat, summarize, classify, transform — local LLMs on Arm CPU. Zero GPU.",
};

const tabs = [
  { href: "/", label: "Chat" },
  { href: "/summarize", label: "Summarize" },
  { href: "/classify", label: "Classify" },
  { href: "/transform", label: "Transform" },
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-zinc-950 text-zinc-100 min-h-screen">
        <div className="flex h-screen">
          <div className="flex-1 flex flex-col min-w-0">
            <nav className="border-b border-zinc-800 px-6 py-3 flex items-center gap-6">
              <span className="font-bold text-lg tracking-tight">
                Velox<span className="text-emerald-400">.</span>
              </span>
              {tabs.map((t) => (
                <Link key={t.href} href={t.href}
                  className="text-sm text-zinc-400 hover:text-white transition-colors">
                  {t.label}
                </Link>
              ))}
            </nav>
            <main className="flex-1 overflow-auto p-6">{children}</main>
          </div>
          <MetricsSidebar />
        </div>
      </body>
    </html>
  );
}
