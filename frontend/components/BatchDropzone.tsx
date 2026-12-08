"use client";

import { useCallback, useState } from "react";
import { useDropzone, type FileRejection } from "react-dropzone";
import { Layers } from "lucide-react";

const ACCEPTED_TYPES = {
  "image/png": [".png"],
  "image/jpeg": [".jpg", ".jpeg"],
  "image/webp": [".webp"],
  "image/bmp": [".bmp"],
  "image/tiff": [".tiff", ".tif"],
};

const MAX_SIZE_BYTES = 25 * 1024 * 1024;
const MAX_FILES = 100;

interface BatchDropzoneProps {
  onFilesAccepted: (files: File[]) => void;
}

export function BatchDropzone({ onFilesAccepted }: BatchDropzoneProps) {
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(
    (accepted: File[], rejections: FileRejection[]) => {
      if (rejections.length > 0) {
        setError(`${rejections.length} file(s) were rejected (unsupported type or too large)`);
      } else {
        setError(null);
      }
      if (accepted.length > 0) {
        onFilesAccepted(accepted.slice(0, MAX_FILES));
      }
    },
    [onFilesAccepted],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxSize: MAX_SIZE_BYTES,
    maxFiles: MAX_FILES,
    multiple: true,
  });

  return (
    <div>
      <div
        {...getRootProps()}
        className="glass-panel relative flex cursor-pointer flex-col items-center justify-center gap-4 overflow-hidden rounded-3xl px-8 py-16 text-center transition-transform hover:scale-[1.01]"
        style={{
          borderStyle: "dashed",
          borderWidth: 2,
          borderColor: isDragActive ? "var(--color-primary)" : "var(--border-glass)",
        }}
      >
        <input {...getInputProps()} aria-label="Upload images for batch analysis" />
        <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-[var(--color-primary)] to-[var(--color-accent)] text-white glow-primary">
          <Layers size={28} />
        </div>
        <div>
          <p className="text-lg font-medium">
            {isDragActive ? "Drop your images here" : "Drag & drop up to 100 images, or click to browse"}
          </p>
          <p className="mt-1 text-sm text-[var(--foreground)]/60">
            PNG, JPEG, WEBP, BMP, TIFF, AVIF &middot; up to 25MB each
          </p>
        </div>
      </div>
      {error && <p className="mt-3 text-sm text-[var(--color-error)]">{error}</p>}
    </div>
  );
}
