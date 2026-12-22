import type { Metadata } from "next";
import { Suspense } from "react";
import { Instrument_Serif, Inter, JetBrains_Mono } from "next/font/google";
import { AppShell } from "@/components/AppShell";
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
  metadataBase: new URL("https://themis-bice.vercel.app"),
  title: "Themis · Verify every shipment and cargo claim",
  description:
    "Privacy-preserving trade compliance and cargo claim adjudication across Bittensor subnets. Seal dossiers with NIST post-quantum signatures verifiable offline in your browser.",
  openGraph: {
    type: "website",
    url: "https://themis-bice.vercel.app",
    siteName: "Themis",
    title: "Themis · Verify every shipment and cargo claim",
    description:
      "Privacy-preserving trade compliance and cargo claim adjudication across Bittensor subnets. Seal dossiers with NIST post-quantum signatures verifiable offline in your browser.",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "Themis · Verify every shipment and cargo claim",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Themis · Verify every shipment and cargo claim",
    description:
      "Privacy-preserving trade compliance and cargo claim adjudication across Bittensor subnets, sealed with NIST post-quantum signatures verifiable offline.",
    images: ["/og-image.png"],
  },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${instrumentSerif.variable} ${inter.variable} ${jetbrainsMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-[#F5F4F1] text-[#141413] selection:bg-[#C67B28]/20 overflow-x-hidden">
        <Suspense fallback={<div className="min-h-screen bg-[#F5F4F1]" />}>
          <AppShell>{children}</AppShell>
        </Suspense>
        <CookieConsent />
      </body>
    </html>
  );
}
