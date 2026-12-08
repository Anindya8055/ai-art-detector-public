"use client";

import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Eye, Fingerprint, ScanSearch, ShieldCheck } from "lucide-react";

import { Footer } from "@/components/Footer";
import { Navbar } from "@/components/Navbar";
import { ProgressModal } from "@/components/ProgressModal";
import { UploadDropzone } from "@/components/UploadDropzone";
import { analyzeImage, ApiError } from "@/services/api";
import { useAnalysisStore } from "@/store/analysisStore";

const FEATURES = [
  {
    icon: Fingerprint,
    title: "Metadata Forensics",
    description: "Reads EXIF, software tags, and generator signatures left behind by Midjourney, DALL-E, and more.",
  },
  {
    icon: ScanSearch,
    title: "Frequency Analysis",
    description: "Inspects FFT spectra and noise patterns for GAN and diffusion fingerprints.",
  },
  {
    icon: Eye,
    title: "Vision Model Ensemble",
    description: "A CLIP/ViT-based deep learning classifier trained to tell AI pixels from human ones.",
  },
  {
    icon: ShieldCheck,
    title: "Evidence-Based Reports",
    description: "Every verdict comes with the specific artifacts detected — never a guess dressed up as fact.",
  },
];

const FAQS = [
  {
    q: "What image formats are supported?",
    a: "PNG, JPEG, WEBP, BMP, TIFF, and AVIF, up to 25MB per file.",
  },
  {
    q: "Which AI generators can it recognize?",
    a: "Midjourney, DALL-E, Stable Diffusion, FLUX, Ideogram, Adobe Firefly, Google Imagen, Recraft, Leonardo AI, Playground AI, DreamStudio, Microsoft Designer, Bing Image Creator, Gemini, and ChatGPT image generation.",
  },
  {
    q: "Is my image stored?",
    a: "Images are processed in memory for analysis and not permanently retained on the server.",
  },
];

export default function Home() {
  const router = useRouter();
  const { setFile, setResult, setAnalyzing, setError, isAnalyzing } = useAnalysisStore();

  async function handleFile(file: File) {
    setFile(file);
    setAnalyzing(true);
    try {
      const result = await analyzeImage(file);
      setResult(result);
      router.push("/result");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong analyzing this image.");
    } finally {
      setAnalyzing(false);
    }
  }

  return (
    <>
      <Navbar />
      <main className="flex-1">
        <section className="relative overflow-hidden px-6 pb-24 pt-20 sm:pt-28">
          <div className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(circle_at_20%_20%,rgba(99,102,241,0.15),transparent_50%),radial-gradient(circle_at_80%_0%,rgba(139,92,246,0.15),transparent_50%)]" />
          <div className="mx-auto max-w-3xl text-center">
            <motion.h1
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-4xl font-bold tracking-tight sm:text-6xl"
            >
              Detect <span className="gradient-text">AI Generated Art</span> in Seconds
            </motion.h1>
            <motion.p
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="mx-auto mt-5 max-w-xl text-lg text-[var(--foreground)]/70"
            >
              Upload an image and our detection engine combines metadata forensics, frequency analysis, and deep
              learning to tell you whether it was AI generated, AI edited, or human made.
            </motion.p>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="mx-auto mt-12 max-w-2xl"
          >
            <UploadDropzone onFileAccepted={handleFile} />
          </motion.div>
        </section>

        <section id="features" className="mx-auto max-w-6xl px-6 py-16">
          <h2 className="text-center text-3xl font-bold">A layered detection engine</h2>
          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {FEATURES.map((feature, i) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.08 }}
                whileHover={{ y: -4 }}
                className="glass-panel rounded-2xl p-6"
              >
                <feature.icon className="text-[var(--color-primary)]" size={26} />
                <h3 className="mt-4 font-semibold">{feature.title}</h3>
                <p className="mt-2 text-sm text-[var(--foreground)]/65">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </section>

        <section id="faq" className="mx-auto max-w-3xl px-6 py-16">
          <h2 className="text-center text-3xl font-bold">FAQ</h2>
          <div className="mt-8 space-y-4">
            {FAQS.map((faq) => (
              <details key={faq.q} className="glass-panel rounded-2xl p-5">
                <summary className="cursor-pointer font-medium">{faq.q}</summary>
                <p className="mt-2 text-sm text-[var(--foreground)]/70">{faq.a}</p>
              </details>
            ))}
          </div>
        </section>
      </main>
      <Footer />
      <ProgressModal open={isAnalyzing} />
    </>
  );
}
