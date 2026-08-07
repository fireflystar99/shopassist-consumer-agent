import type { ChatEvent } from "../types";

export function parseSseEvents(source: string): ChatEvent[] {
  return source
    .split("\n\n")
    .filter(Boolean)
    .map((block) => {
      const eventLine = block.split("\n").find((line) => line.startsWith("event: "));
      const dataLine = block.split("\n").find((line) => line.startsWith("data: "));
      if (!eventLine || !dataLine) throw new Error("无效的流式事件");
      return { type: eventLine.slice(7), data: JSON.parse(dataLine.slice(6)) } as ChatEvent;
    });
}

export async function streamChat(message: string, onEvent: (event: ChatEvent) => void, sessionId?: string): Promise<void> {
  const response = await fetch("http://127.0.0.1:9000/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: "u-001", message, session_id: sessionId }),
  });
  if (!response.ok || !response.body) throw new Error("客服服务暂时不可用，请稍后重试。");
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { done, value } = await reader.read();
    buffer += decoder.decode(value ?? new Uint8Array(), { stream: !done });
    const boundary = buffer.lastIndexOf("\n\n");
    if (boundary >= 0) {
      parseSseEvents(buffer.slice(0, boundary + 2)).forEach(onEvent);
      buffer = buffer.slice(boundary + 2);
    }
    if (done) break;
  }
}
