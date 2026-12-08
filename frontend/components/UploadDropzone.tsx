"use client";

import { useCallback, useState } from "react";
import { useDropzone, type FileRejection } from "react-dropzone";
import { motion } from "framer-motion";
import { ImagePlus, UploadCloud } from "lucide-react";

const ACCEPTED_TYPES = {
  "image/png": [".png"],
  "image/jpeg": [".jpg", ".jpeg"],
  "image/webp": [".webp"],
  "image/bmp": [".bmp"],
  "image/tiff": [".tiff", ".tif"],
};

const MAX_SIZE_BYTES = 25 * 1024 * 1024;

interface UploadDropzoneProps {
  onFileAccepted: (file: File) => void;
}

export function UploadDropzone({ onFileAccepted }: UploadDropzoneProps) {
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(
    (accepted: File[], rejections: FileRejection[]) => {
      if (rejections.length > 0) {
        const reason = rejections[0].errors[0]?.message ?? "File rejected";
        setError(reason);
        return;
      }
      if (accepted[0]) {
        setError(null);
        onFileAccepted(accepted[0]);
      }
    },
    [onFileAccepted],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxSize: MAX_SIZE_BYTES,
    multiple: false,
  });

  return (
    <div>
      <div
        {...getRootProps()}
        className={`glass-panel relative flex cursor-pointer flex-col items-center justify-center gap-4 overflow-hidden rounded-3xl px-8 py-16 text-center transition-transform hover:scale-[1.01] ${
          isDragActive ? "border-[var(--color-primary)]" : ""
        }`}
        style={{
          borderStyle: "dashed",
          borderWidth: 2,
          borderColor: isDragActive ? "var(--color-primary)" : "var(--border-glass)",
        }}
      >
        <input {...getInputProps()} aria-label="Upload image" />
        <motion.div
          animate={{ y: isDragActive ? -6 : 0 }}
          className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-[var(--color-primary)] to-[var(--color-accent)] text-white glow-primary"
        >
          {isDragActive ? <ImagePlus size={28} /> : <UploadCloud size={28} />}
        </motion.div>
        <div>
          <p className="text-lg font-medium">
            {isDragActive ? "Drop your image here" : "Drag & drop an image, or click to browse"}
          </p>
          <p className="mt-1 text-sm text-[var(--foreground)]/60">
            PNG, JPEG, WEBP, BMP, TIFF, AVIF &middot; up to 25MB
          </p>
        </div>
      </div>
      {error && <p className="mt-3 text-sm text-[var(--color-error)]">{error}</p>}
    </div>
  );
}
