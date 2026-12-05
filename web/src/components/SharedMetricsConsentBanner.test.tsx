// @vitest-environment jsdom

import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, expect, it, vi } from "vitest";

import { I18nProvider } from "@/i18n";
import { SharedMetricsConsentBanner } from "./SharedMetricsConsentBanner";

vi.mock("@/contexts/useProfileScope", () => ({
  useProfileScope: () => ({ profile: "scout" }),
}));

vi.mock("@/lib/api", () => ({
  api: {
    getSharedMetricsConsent: vi.fn().mockResolvedValue({ decided: false, managed: false }),
  },
}));

afterEach(() => vi.unstubAllGlobals());

it.each(["en", "fr"])("identifies Nous as the recipient in %s", async (locale) => {
  vi.stubGlobal("localStorage", { getItem: (key: string) => (key === "hermes-locale" ? locale : null) });
  vi.stubGlobal("IS_REACT_ACT_ENVIRONMENT", true);
  const container = document.createElement("div");
  const root = createRoot(container);
  try {
    await act(async () => root.render(<I18nProvider><SharedMetricsConsentBanner /></I18nProvider>));
    expect(container.querySelector('[role="region"]')?.getAttribute("aria-label")).toBe("Share usage metrics with Nous?");
    expect(container.textContent).toContain("Share with Nous");
    expect(container.querySelector("a")?.getAttribute("href")).toContain("hermes-agent.nousresearch.com");
  } finally {
    await act(() => root.unmount());
  }
});
