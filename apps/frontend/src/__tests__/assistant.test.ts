import { beforeEach, describe, expect, it, vi } from "vitest";

import { postAssistantChat } from "../api/assistant";

describe("assistant api", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
    localStorage.setItem("access_token", "test-token");
  });

  it("posts chat message and returns assistant reply", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          success: true,
          data: { reply: "Hello", model: "gpt-4o-mini", provider: "openai" },
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const result = await postAssistantChat("Hi");
    expect(result.reply).toBe("Hello");
    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining("/assistant/chat"),
      expect.objectContaining({ method: "POST" }),
    );
  });
});
