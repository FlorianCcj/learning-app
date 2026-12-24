import { defineConfig } from "@playwright/test";

// Lancé par `make test-e2e`, qui démarre une stack jetable et donne son adresse.
const baseURL = process.env.E2E_BASE_URL;
if (!baseURL) throw new Error("E2E_BASE_URL is missing: run `make test-e2e`.");

const desktop = { viewport: { width: 1280, height: 800 } };
const phone = { viewport: { width: 375, height: 812 }, hasTouch: true, isMobile: true };
const restart = /restart\.spec\.ts/;

export default defineConfig({
  testDir: "tests",
  fullyParallel: true,
  forbidOnly: true,
  retries: 0, // un test instable se corrige, il ne se relance pas
  reporter: process.env.CI ? [["list"], ["github"]] : "list",
  use: { baseURL, locale: "fr-FR", trace: "retain-on-failure", browserName: "chromium" },
  projects: [
    { name: "desktop", use: desktop, testIgnore: restart },
    { name: "phone", use: phone, testIgnore: restart },
    // Arrête la stack : seulement quand tous les autres ont fini.
    { name: "restart", use: desktop, testMatch: restart, dependencies: ["desktop", "phone"] },
  ],
});
