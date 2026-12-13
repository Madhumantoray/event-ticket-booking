import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "./api";

beforeEach(() => {
  localStorage.clear();
  vi.restoreAllMocks();
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("shared API client", () => {
  it("attaches the stored JWT as a Bearer token", async () => {
    localStorage.setItem("evently_token", "signed-token");
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: true, status: 200, text: async () => JSON.stringify([{ id: 1 }]),
    }));

    await expect(api("/events")).resolves.toEqual([{ id: 1 }]);
    expect(fetch).toHaveBeenCalledWith("/api/events", expect.objectContaining({
      headers: expect.objectContaining({ Authorization: "Bearer signed-token" }),
    }));
  });

  it("turns API validation details into a readable error", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: false, status: 422,
      text: async () => JSON.stringify({ detail: [{ msg: "Field required" }] }),
    }));

    await expect(api("/events")).rejects.toMatchObject({
      message: "Field required",
      status: 422,
    });
  });

  it("clears an expired session and broadcasts an unauthorized event", async () => {
    localStorage.setItem("evently_token", "expired-token");
    localStorage.setItem("evently_user", JSON.stringify({ id: 1 }));
    const unauthorized = vi.fn();
    window.addEventListener("evently:unauthorized", unauthorized);
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: false, status: 401, text: async () => JSON.stringify({ detail: "Not authenticated" }),
    }));

    await expect(api("/bookings/me")).rejects.toMatchObject({ status: 401 });
    expect(localStorage.getItem("evently_token")).toBeNull();
    expect(localStorage.getItem("evently_user")).toBeNull();
    expect(unauthorized).toHaveBeenCalledOnce();
    window.removeEventListener("evently:unauthorized", unauthorized);
  });

  it("returns null for successful no-content responses", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: true, status: 204 }));
    await expect(api("/events/1", { method: "DELETE" })).resolves.toBeNull();
  });

  it("returns a useful message when the API cannot be reached", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("offline")));
    await expect(api("/events")).rejects.toThrow(/Unable to reach the server/);
  });
});
