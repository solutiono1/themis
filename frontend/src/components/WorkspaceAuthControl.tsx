"use client";

import { useEffect, useState } from "react";
import { LogIn, LogOut, UserCheck, X, Loader2 } from "lucide-react";
import { getSupabaseClient, isSupabaseAuthConfigured } from "@/lib/supabase";
import { setAuthUserWorkspace } from "@/lib/api";

export function WorkspaceAuthControl() {
  const [userEmail, setUserEmail] = useState<string | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [mode, setMode] = useState<"signin" | "signup">("signin");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const authReady = isSupabaseAuthConfigured();

  useEffect(() => {
    const sb = getSupabaseClient();
    if (!sb) return;
    let active = true;

    sb.auth.getSession().then(({ data }) => {
      if (!active) return;
      const user = data.session?.user ?? null;
      setUserEmail(user?.email ?? null);
      setAuthUserWorkspace(user?.id ?? null);
    });

    const { data: sub } = sb.auth.onAuthStateChange((_event, session) => {
      if (!active) return;
      const user = session?.user ?? null;
      setUserEmail(user?.email ?? null);
      setAuthUserWorkspace(user?.id ?? null);
    });

    return () => {
      active = false;
      sub.subscription.unsubscribe();
    };
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const sb = getSupabaseClient();
    if (!sb) return;
    setBusy(true);
    setError(null);
    setFeedback(null);

    try {
      if (mode === "signin") {
        const { data, error: signInErr } = await sb.auth.signInWithPassword({
          email: email.trim(),
          password,
        });
        if (signInErr) throw signInErr;
        setAuthUserWorkspace(data.user?.id ?? null);
        setModalOpen(false);
        setPassword("");
      } else {
        const { data, error: signUpErr } = await sb.auth.signUp({
          email: email.trim(),
          password,
        });
        if (signUpErr) throw signUpErr;
        if (data.session?.user) {
          setAuthUserWorkspace(data.session.user.id);
          setModalOpen(false);
          setPassword("");
        } else {
          setFeedback("Account created. Check your inbox to confirm your email, then sign in.");
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed.");
    } finally {
      setBusy(false);
    }
  }

  async function handleSignOut() {
    const sb = getSupabaseClient();
    if (!sb) return;
    await sb.auth.signOut();
    setAuthUserWorkspace(null);
    setUserEmail(null);
  }

  return (
    <>
      <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-2.5 space-y-2">
        {userEmail ? (
          <>
            <div className="flex items-center gap-2 min-w-0">
              <UserCheck className="h-3.5 w-3.5 text-[#16A34A] shrink-0" />
              <div className="min-w-0">
                <div className="font-mono text-[10px] uppercase tracking-wider text-[#16A34A]">
                  Synced Account
                </div>
                <div className="text-[11px] text-[#141413] truncate" title={userEmail}>
                  {userEmail}
                </div>
              </div>
            </div>
            <button
              type="button"
              onClick={handleSignOut}
              className="w-full inline-flex items-center justify-center gap-1.5 py-1.5 px-2.5 rounded-md border border-[#E5E3DD] bg-white text-[11px] font-medium text-[#3D3B37] hover:border-[#141413] hover:text-[#141413] transition-colors"
            >
              <LogOut className="h-3 w-3" />
              <span>Sign Out</span>
            </button>
          </>
        ) : (
          <>
            <div className="flex items-center justify-between">
              <span className="font-mono text-[10px] uppercase tracking-wider text-[#66645E]">
                Guest Workspace
              </span>
              <span className="h-1.5 w-1.5 rounded-full bg-[#C67B28]" />
            </div>
            <p className="text-[11px] text-[#66645E] leading-snug">
              Private to this browser. Sign in to sync across devices.
            </p>
            {authReady && (
              <button
                type="button"
                onClick={() => {
                  setError(null);
                  setFeedback(null);
                  setModalOpen(true);
                }}
                className="w-full inline-flex items-center justify-center gap-1.5 py-1.5 px-2.5 rounded-md bg-[#141413] text-white text-[11px] font-medium hover:bg-[#2B2A28] transition-colors"
              >
                <LogIn className="h-3 w-3" />
                <span>Sign In / Sync</span>
              </button>
            )}
          </>
        )}
      </div>

      {modalOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-xs p-4"
          role="dialog"
          aria-modal="true"
          aria-label="Sync workspace account"
        >
          <div className="w-full max-w-sm rounded-2xl bg-white border border-[#E5E3DD] shadow-[0_24px_60px_rgba(20,20,19,0.2)] p-6 space-y-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
                  Optional Supabase Sync
                </p>
                <h2 className="font-editorial text-2xl text-[#141413] mt-0.5">
                  {mode === "signin" ? "Sign in to Themis" : "Create synced account"}
                </h2>
              </div>
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                aria-label="Close sign in dialog"
                className="h-8 w-8 rounded-md border border-[#E5E3DD] inline-flex items-center justify-center text-[#66645E] hover:text-[#141413]"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <p className="text-xs text-[#66645E] leading-relaxed">
              Your guest workspace already isolates your data on this device. Sign in to sync your
              sealed Case Ledger across laptop and mobile.
            </p>

            <form onSubmit={handleSubmit} className="space-y-3">
              <label className="block space-y-1">
                <span className="text-xs font-medium text-[#3D3B37]">Work Email</span>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="adjuster@company.com"
                  className="w-full rounded-md bg-white border border-[#D8D5CD] px-3 py-2 text-sm text-[#141413] focus:border-[#141413] focus:outline-none"
                />
              </label>

              <label className="block space-y-1">
                <span className="text-xs font-medium text-[#3D3B37]">Password</span>
                <input
                  type="password"
                  required
                  minLength={6}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="At least 6 characters"
                  className="w-full rounded-md bg-white border border-[#D8D5CD] px-3 py-2 text-sm text-[#141413] focus:border-[#141413] focus:outline-none"
                />
              </label>

              {error && (
                <div className="rounded-lg bg-[#FEF2F2] border border-[#FECACA] px-3 py-2 text-xs text-[#991B1B]">
                  {error}
                </div>
              )}

              {feedback && (
                <div className="rounded-lg bg-[#ECFDF3] border border-[#BBF7D0] px-3 py-2 text-xs text-[#166534]">
                  {feedback}
                </div>
              )}

              <button
                type="submit"
                disabled={busy}
                className="btn-primary w-full justify-center disabled:opacity-50"
              >
                {busy ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    <span>Working...</span>
                  </>
                ) : (
                  <span>{mode === "signin" ? "Sign In" : "Create Account"}</span>
                )}
              </button>
            </form>

            <div className="pt-2 border-t border-[#E5E3DD] text-center text-xs text-[#66645E]">
              {mode === "signin" ? (
                <button
                  type="button"
                  onClick={() => {
                    setMode("signup");
                    setError(null);
                    setFeedback(null);
                  }}
                  className="hover:text-[#141413] underline"
                >
                  Need an account? Create one
                </button>
              ) : (
                <button
                  type="button"
                  onClick={() => {
                    setMode("signin");
                    setError(null);
                    setFeedback(null);
                  }}
                  className="hover:text-[#141413] underline"
                >
                  Already have an account? Sign in
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
