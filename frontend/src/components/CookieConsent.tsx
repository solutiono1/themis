"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

const STORAGE_KEY = "themis_cookie_consent_v1";

export function CookieConsent() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    Promise.resolve().then(() => {
      if (!localStorage.getItem(STORAGE_KEY)) {
        setVisible(true);
      }
    });
  }, []);

  if (!visible) return null;

  function choose(value: "essential" | "accepted") {
    localStorage.setItem(STORAGE_KEY, value);
    setVisible(false);
  }

  return (
    <div
      role="dialog"
      aria-label="Cookie and local storage preferences"
      className="fixed bottom-4 right-4 left-4 sm:left-auto sm:max-w-md z-50 rounded-xl bg-white border border-[#D8D5CD] shadow-[0_18px_40px_rgba(20,20,19,0.12)] p-4 space-y-3"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="font-mono text-[10px] uppercase tracking-[0.1em] text-[#8C8980]">
            Storage & Privacy Notice
          </p>
          <p className="text-xs text-[#3D3B37] mt-1 leading-relaxed">
            Themis uses strictly essential browser storage only, with zero ad trackers or
            third-party analytics SDKs. Read our{" "}
            <Link href="/cookies" className="underline text-[#141413]">
              Cookie Policy
            </Link>{" "}
            and{" "}
            <Link href="/privacy" className="underline text-[#141413]">
              Privacy Policy
            </Link>
            .
          </p>
        </div>
      </div>
      <div className="flex items-center justify-end gap-2">
        <button
          type="button"
          onClick={() => choose("essential")}
          className="btn-secondary !py-1.5 !px-3 !text-xs"
        >
          Essential Only
        </button>
        <button
          type="button"
          onClick={() => choose("accepted")}
          className="btn-primary !py-1.5 !px-3 !text-xs"
        >
          Acknowledge
        </button>
      </div>
    </div>
  );
}
