import { beforeEach, describe, expect, it, vi } from "vitest";

import { postAssistantChat, postAssistantIngest } from "../api/assistant";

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
          data: {
            reply: "Hello",
            model: "gpt-4o-mini",
            provider: "openai",
            citations: [],
            conversationId: "11111111-1111-4111-8111-111111111111",
          },
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const result = await postAssistantChat("Hi", {});
    expect(result.reply).toBe("Hello");
    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining("/assistant/chat"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("posts ingest for admin RAG sync", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          success: true,
          data: { documents: 10, chunks: 24 },
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    const result = await postAssistantIngest();
    expect(result.chunks).toBe(24);
    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining("/assistant/ingest"),
      expect.objectContaining({ method: "POST" }),
    );
  });
});
