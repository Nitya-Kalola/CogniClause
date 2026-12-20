import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  resolve: {
    dedupe: ["react", "react-dom"]
  },
  build: {
    chunkSizeWarningLimit: 1000,
    rollupOptions: {
      output: {
        manualChunks(id) {
          const normalizedId = id.replaceAll("\\", "/");
          if (!normalizedId.includes("/node_modules/")) return;

          if (/\/(three|@react-three|vanta)\//.test(normalizedId)) return "visualization";
          if (/\/(chart\.js|react-chartjs-2|recharts|d3|d3-[^/]+)\//.test(normalizedId)) return "charts";
          if (/\/(jspdf|html2canvas|docx|file-saver)\//.test(normalizedId)) return "document-export";
          if (/\/@supabase\//.test(normalizedId)) return "supabase";
          if (/\/(react|react-dom|react-router|scheduler)\//.test(normalizedId)) return "react-vendor";
          if (/\/(framer-motion|lucide-react)\//.test(normalizedId)) return "ui-vendor";
        }
      }
    }
  }
});
