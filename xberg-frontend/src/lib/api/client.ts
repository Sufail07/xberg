/**
 * Browser HTTP client. Same-origin only: every request targets `/api/*`,
 * which Next route handlers (the BFF) proxy to FastAPI while attaching the
 * httpOnly access-token cookie. There is NO token in JS and NO CORS.
 *
 * On a 401 the BFF attempts a single-flight refresh internally and replays the
 * request, so the browser rarely sees 401. If one still bubbles up, we surface
 * a normalised ApiError and let the app route to /login.
 */
"use client";

import axios, {
  type AxiosInstance,
  type AxiosError,
  type InternalAxiosRequestConfig,
} from "axios";
import { env } from "@/config";
import { ApiError, normalizeApiError } from "./errors";

export const apiClient: AxiosInstance = axios.create({
  baseURL: env.apiBasePath, // "/api" — same origin
  withCredentials: true, // send httpOnly cookies on same-origin calls
  headers: { "Content-Type": "application/json" },
  timeout: 30_000,
});

// Reject non-2xx into a normalised ApiError so callers get a stable shape.
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response) {
      return Promise.reject(
        normalizeApiError(error.response.status, error.response.data),
      );
    }
    // Network / timeout / aborted.
    return Promise.reject(
      new ApiError({
        status: 0,
        message:
          error.code === "ECONNABORTED"
            ? "The request timed out. Please try again."
            : "Network error. Check your connection and try again.",
      }),
    );
  },
);

/** Thin typed helpers over the axios instance for feature `api` modules. */
export const http = {
  get: <T>(url: string, config?: InternalAxiosRequestConfig) =>
    apiClient.get<T>(url, config).then((r) => r.data),
  post: <T>(url: string, body?: unknown, config?: InternalAxiosRequestConfig) =>
    apiClient.post<T>(url, body, config).then((r) => r.data),
  put: <T>(url: string, body?: unknown, config?: InternalAxiosRequestConfig) =>
    apiClient.put<T>(url, body, config).then((r) => r.data),
  patch: <T>(url: string, body?: unknown, config?: InternalAxiosRequestConfig) =>
    apiClient.patch<T>(url, body, config).then((r) => r.data),
  delete: <T>(url: string, config?: InternalAxiosRequestConfig) =>
    apiClient.delete<T>(url, config).then((r) => r.data),
};
