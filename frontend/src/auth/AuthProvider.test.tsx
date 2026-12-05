import { QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { STORAGE_KEYS } from "@/config";

import { AppearanceProvider } from "@/theme/AppearanceProvider";
import { currentUser } from "@/test/handlers";
import { makeQueryClient } from "@/test/render";
import { server } from "@/test/server";
import { AuthProvider, useAuth, usePermission } from "./AuthProvider";

function Probe() {
  const auth = useAuth();
  const mayAdminister = usePermission("admin.access");
  const mayDelete = usePermission("records.delete");
  return (
    <div>
      <span>{auth.profile?.user.full_name ?? "loading"}</span>
      <span>{auth.profile?.organization?.name}</span>
      <span>{mayAdminister ? "admin-yes" : "admin-no"}</span>
      <span>{mayDelete ? "delete-yes" : "delete-no"}</span>
    </div>
  );
}

describe("authenticated profile state", () => {
  it("loads /api/me and answers permission checks from its live response", async () => {
    render(
      <QueryClientProvider client={makeQueryClient()}>
        <AppearanceProvider>
          <AuthProvider>
            <Probe />
          </AuthProvider>
        </AppearanceProvider>
      </QueryClientProvider>,
    );

    expect(await screen.findByText("Ada Administrator")).toBeInTheDocument();
    expect(screen.getByText("Northwind Partners")).toBeInTheDocument();
    expect(screen.getByText("admin-yes")).toBeInTheDocument();
    expect(screen.getByText("delete-no")).toBeInTheDocument();
  });

  it("holds a first visit until the profile says how dense to paint, then remembers it", async () => {
    // A browser that has never shown the app: painting the default density and
    // rescaling once the account's arrived moved the whole shell.
    window.localStorage.clear();
    render(
      <QueryClientProvider client={makeQueryClient()}>
        <AppearanceProvider>
          <AuthProvider>
            <Probe />
          </AuthProvider>
        </AppearanceProvider>
      </QueryClientProvider>,
    );

    expect(screen.getByRole("status")).toHaveTextContent("Signing you in");
    expect(screen.queryByText("loading")).not.toBeInTheDocument();

    expect(await screen.findByText("Ada Administrator")).toBeInTheDocument();
    expect(document.documentElement.dataset["density"]).toBeTruthy();
    expect(window.localStorage.getItem(STORAGE_KEYS.density)).not.toBeNull();
  });

  it("paints a returning browser at once, from the density it remembers", () => {
    window.localStorage.setItem(STORAGE_KEYS.density, "compact");
    render(
      <QueryClientProvider client={makeQueryClient()}>
        <AppearanceProvider>
          <AuthProvider>
            <Probe />
          </AuthProvider>
        </AppearanceProvider>
      </QueryClientProvider>,
    );

    expect(screen.getByText("loading")).toBeInTheDocument();
    expect(document.documentElement.dataset["density"]).toBe("compact");
  });

  it("opens in the light or dark the sign-in page showed, and saves it as the account's", async () => {
    // The account says light; the reader signed in on a dark sign-in page.
    document.cookie = "nu_theme=dark; path=/";
    const saved: unknown[] = [];
    server.use(
      http.get("/platform/api/me", () =>
        HttpResponse.json({
          ...currentUser,
          preferences: { ...currentUser.preferences, appearance: { ...currentUser.preferences.appearance, theme: "light" } },
        }),
      ),
      http.put("/platform/api/me", async ({ request }) => {
        const body = await request.json();
        saved.push(body);
        return HttpResponse.json({ ...currentUser, preferences: { ...currentUser.preferences, ...(body as object) } });
      }),
    );
    render(
      <QueryClientProvider client={makeQueryClient()}>
        <AppearanceProvider>
          <AuthProvider>
            <Probe />
          </AuthProvider>
        </AppearanceProvider>
      </QueryClientProvider>,
    );

    expect(await screen.findByText("Ada Administrator")).toBeInTheDocument();
    expect(document.documentElement.dataset["theme"]).toBe("dark");
    await waitFor(() =>
      expect(saved).toContainEqual(expect.objectContaining({ preferences: expect.objectContaining({ appearance: expect.objectContaining({ theme: "dark" }) }) })),
    );
  });

  it("without a sign-in choice, the account's saved theme wins", async () => {
    server.use(
      http.get("/platform/api/me", () =>
        HttpResponse.json({
          ...currentUser,
          preferences: { ...currentUser.preferences, appearance: { ...currentUser.preferences.appearance, theme: "dark" } },
        }),
      ),
    );
    render(
      <QueryClientProvider client={makeQueryClient()}>
        <AppearanceProvider>
          <AuthProvider>
            <Probe />
          </AuthProvider>
        </AppearanceProvider>
      </QueryClientProvider>,
    );
    expect(await screen.findByText("Ada Administrator")).toBeInTheDocument();
    await waitFor(() => expect(document.documentElement.dataset["theme"]).toBe("dark"));
  });
});
