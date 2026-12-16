/**
 * Lakio's public web address, used by every page, code sample, contact address,
 * and AI-assistant file.
 *
 * PLACEHOLDER until the domain is chosen: `.example` is a reserved name that can
 * never belong to anyone. Changing `SITE_DOMAIN` is the one edit needed.
 *
 * This file must import nothing: the Vite config reads it to build `/llms.txt`.
 */
export const SITE_DOMAIN = 'lakio.example';
export const SITE_ORIGIN = `https://${SITE_DOMAIN}`;
export const API_ORIGIN = `https://api.${SITE_DOMAIN}`;
