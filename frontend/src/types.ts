export type Specialist = "order" | "product" | "after_sales" | "clarify";

export type TimelineKind = "memory" | "context" | "plan" | "sources" | "guardrail" | "route" | "tool_call" | "tool_result" | "observation" | "reflection" | "trace" | "fallback" | "error";

export interface OrderCard {
  id: string;
  product_name: string;
  status: string;
  delivered_on?: string;
  eligibility?: string;
}

export type ChatEventType =
  | "route"
  | "memory"
  | "context"
  | "plan"
  | "sources"
  | "guardrail"
  | "tool_call"
  | "tool_result"
  | "observation"
  | "reflection"
  | "trace"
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
