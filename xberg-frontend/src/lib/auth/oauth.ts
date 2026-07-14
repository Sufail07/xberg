/** Cookie carrying the CSRF `state` (and optional post-login `next`) across the
 * Google OAuth round-trip. Owned by the frontend BFF, same-origin, httpOnly. */
export const OAUTH_STATE_COOKIE = "xb_oauth_state";
