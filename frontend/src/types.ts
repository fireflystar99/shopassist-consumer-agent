export type Specialist = "order" | "product" | "after_sales" | "clarify";

export type TimelineKind = "route" | "tool_call" | "tool_result" | "fallback" | "error";

export interface OrderCard {
  id: string;
  product_name: string;
  status: string;
  delivered_on?: string;
  eligibility?: string;
}

export type ChatEventType =
  | "route"
  | "tool_call"
  | "tool_result"
  | "answer"
  | "fallback"
  | "error"
  | "done";

export interface ChatEvent {
  type: ChatEventType;
  data: Record<string, unknown>;
}

export interface TimelineEntry {
  kind: TimelineKind;
  label: string;
  detail: string;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  status?: string;
}
