export function Footer() {
  return (
    <footer className="border-t border-[var(--border-glass)] py-10 text-sm text-[var(--foreground)]/60">
      <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-6 sm:flex-row">
        <p>&copy; {new Date().getFullYear()} AI Art Detector. All rights reserved.</p>
        <p>Built for research and creative-integrity workflows.</p>
      </div>
    </footer>
  );
}
