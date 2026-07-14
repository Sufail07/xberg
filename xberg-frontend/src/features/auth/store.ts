/**
 * Tiny UI store for the multi-step auth flow. Holds the just-registered email
 * (so the verify screen can prefill "resend") and, in local/dev only, the
 * verification token echoed by the backend so testing needs no mail server.
 * In-memory by design — cleared on refresh, never persisted.
 */
import { create } from "zustand";

interface AuthFlowState {
  pendingEmail: string | null;
  devVerificationToken: string | null;
  setPending: (email: string, devToken?: string | null) => void;
  clear: () => void;
}

export const useAuthFlow = create<AuthFlowState>((set) => ({
  pendingEmail: null,
  devVerificationToken: null,
  setPending: (email, devToken) =>
    set({ pendingEmail: email, devVerificationToken: devToken ?? null }),
  clear: () => set({ pendingEmail: null, devVerificationToken: null }),
}));
