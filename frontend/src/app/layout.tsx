import type { Metadata } from "next";
import { Suspense } from "react";
import { Instrument_Serif, Inter, JetBrains_Mono } from "next/font/google";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { CookieConsent } from "@/components/CookieConsent";
import "./globals.css";

const instrumentSerif = Instrument_Serif({
  variable: "--font-instrument-serif",
  subsets: ["latin"],
  weight: "400",
  style: ["normal", "italic"],
});

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

const jetbrainsMono = JetBrains_Mono({
  variable: "--font-jetbrains-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Themis | Verifiable Trade & Cargo Claim Intelligence",
  description:
    "Pre-shipment customs compliance, cargo claim adjudication, and NIST ML-DSA-65 / ML-KEM-768 verifiable dossiers orchestrated across Bittensor subnets.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${instrumentSerif.variable} ${inter.variable} ${jetbrainsMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-[#F5F4F1] text-[#141413] selection:bg-[#C67B28]/20">
        <Suspense fallback={<div className="h-16 border-b border-[#E5E3DD] bg-[#F5F4F1]" />}>
          <Navbar />
        </Suspense>
        <main className="flex-1 w-full">{children}</main>
        <Footer />
        <CookieConsent />
      </body>
    </html>
  );
}
