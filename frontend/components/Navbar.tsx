import Link from "next/link";
import { ScanEye } from "lucide-react";

import { ThemeToggle } from "@/components/ThemeToggle";

export function Navbar() {
  return (
    <header className="sticky top-0 z-50 w-full border-b border-[var(--border-glass)] bg-[var(--surface-glass)] backdrop-blur-xl">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link href="/" className="flex items-center gap-2 font-semibold text-lg">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-[var(--color-primary)] to-[var(--color-accent)] text-white">
            <ScanEye size={18} />
          </span>
          <span>AI Art Detector</span>
        </Link>
        <nav className="hidden items-center gap-8 text-sm text-[var(--foreground)]/70 sm:flex">
          <Link href="/#features" className="hover:text-[var(--foreground)]">
            Features
          </Link>
          <Link href="/batch" className="hover:text-[var(--foreground)]">
            Batch
          </Link>
          <Link href="/history" className="hover:text-[var(--foreground)]">
            History
          </Link>
          <Link href="/#faq" className="hover:text-[var(--foreground)]">
            FAQ
          </Link>
        </nav>
        <ThemeToggle />
      </div>
    </header>
  );
}
