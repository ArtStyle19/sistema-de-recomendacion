import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sistema de Recomendacion Colaborativa",
  description: "Dashboard Next.js + FastAPI para recomendaciones MovieLens basadas en memoria y modelo."
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="es" className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body className="bg-[#0a0820] bg-noise min-h-screen overflow-x-hidden">{children}</body>
    </html>
  );
}
