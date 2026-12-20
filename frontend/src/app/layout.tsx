import type { Metadata } from "next";
import { Suspense } from "react";
import { Geist, Geist_Mono } from "next/font/google";
import { Navbar } from "@/components/Navbar";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Themis | Post-Quantum Trade & Claim Intelligence on Bittensor",
  description:
    "Pre-shipment customs compliance, cargo claim adjudication, and NIST ML-DSA-65 / ML-KEM-768 verifiable dossiers orchestrated across Bittensor subnets.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full dark antialiased`}
    >
      <body className="min-h-full flex flex-col bg-[#0B0F17] text-slate-100 selection:bg-sky-500/30">
        <Suspense fallback={<div className="h-16 border-b border-slate-800/80 bg-[#0B0F17]" />}>
          <Navbar />
        </Suspense>
        <main className="flex-1 w-full max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </main>
      </body>
    </html>
  );
}
