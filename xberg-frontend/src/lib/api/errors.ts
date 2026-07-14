/**
 * Normalised API error shape shared by the browser client and server fetch.
 *
 * The Xberg backend renders two envelopes; we parse both:
 *  1. Domain errors  → { error: { code, message, details } }
 *  2. Request 422    → { error: { code: "request_validation_error",
 *                                 message, details: { errors: [...pydantic] } } }
 * We also tolerate FastAPI's raw `{ detail }` shape as a fallback.
 */
export interface ApiErrorShape {
  status: number;
  message: string;
  /** Machine-readable backend code, e.g. "unauthenticated", "conflict". */
  code?: string;
  /** Raw details bag from the backend envelope. */
  details?: unknown;
  /** Field-level validation errors, keyed by field name, when derivable. */
  fieldErrors?: Record<string, string>;
}

export class ApiError extends Error implements ApiErrorShape {
  status: number;
  code?: string;
  details?: unknown;
  fieldErrors?: Record<string, string>;

  constructor(shape: ApiErrorShape) {
    super(shape.message);
    this.name = "ApiError";
    this.status = shape.status;
    this.code = shape.code;
    this.details = shape.details;
    this.fieldErrors = shape.fieldErrors;
  }
}

interface PydanticErrorItem {
  loc?: (string | number)[];
  msg?: string;
}

/** Turn a list of pydantic validation items into `{ field: message }`. */
function extractFieldErrors(
  errors: unknown,
): Record<string, string> | undefined {
  if (!Array.isArray(errors)) return undefined;
  const out: Record<string, string> = {};
  for (const item of errors as PydanticErrorItem[]) {
    const loc = item.loc ?? [];
    // Skip the leading "body"/"query" segment; take the field name.
    const field = loc[loc.length - 1];
    if (typeof field === "string" && field !== "body" && item.msg) {
      out[field] = item.msg;
    }
  }
  return Object.keys(out).length ? out : undefined;
}

/** Pull a human message + field errors out of any recognised error body. */
export function normalizeApiError(status: number, body: unknown): ApiError {
  let message = "Something went wrong. Please try again.";
  let code: string | undefined;
  let details: unknown;
  let fieldErrors: Record<string, string> | undefined;

  if (body && typeof body === "object") {
    // Preferred: Xberg envelope { error: { code, message, details } }.
    if ("error" in body && body.error && typeof body.error === "object") {
      const err = body.error as {
        code?: string;
        message?: string;
        details?: unknown;
      };
      code = err.code;
      details = err.details;
      if (err.message) message = err.message;
      if (details && typeof details === "object" && "errors" in details) {
        fieldErrors = extractFieldErrors(
          (details as { errors: unknown }).errors,
        );
      }
    } else if ("detail" in body) {
      // Fallback: raw FastAPI { detail }.
      const detail = (body as { detail: unknown }).detail;
      if (typeof detail === "string") {
        message = detail;
      } else if (Array.isArray(detail)) {
        fieldErrors = extractFieldErrors(detail);
      }
      details = detail;
    }
  } else if (typeof body === "string" && body.trim()) {
    message = body;
  }

  // Friendly overrides for common statuses when the backend message is generic.
  if (fieldErrors && message === "Request validation failed.") {
    message = "Please check the highlighted fields.";
  }
  if (status === 403 && !code) message = "You don't have access to this resource.";
  if (status >= 500) message = "The server had a problem. Please try again shortly.";

  return new ApiError({ status, message, code, details, fieldErrors });
}
