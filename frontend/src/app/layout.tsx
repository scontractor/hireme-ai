import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import Link from "next/link";
import { Toaster } from "sonner";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "ApplyAI",
  description: "AI-powered job application agent",
};

const NAV = [
  { href: "/apply",   label: "Apply" },
  { href: "/cv",      label: "Master CV" },
  { href: "/history", label: "History" },
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} bg-zinc-950 text-zinc-100`}>
        <Toaster theme="dark" position="bottom-right" />
        <nav className="fixed top-0 left-0 right-0 z-50 bg-zinc-950 border-b border-zinc-800">
          <div className="flex items-center px-6 h-12 gap-6">
            <Link href="/apply" className="font-bold text-white tracking-tight">
              ApplyAI
            </Link>
            <div className="flex gap-4 text-sm">
              {NAV.map((n) => (
                <Link
                  key={n.href}
                  href={n.href}
                  className="text-zinc-400 hover:text-white transition-colors"
                >
                  {n.label}
                </Link>
              ))}
            </div>
          </div>
        </nav>
        <div className="pt-12 h-screen overflow-hidden">{children}</div>
      </body>
    </html>
  );
}
