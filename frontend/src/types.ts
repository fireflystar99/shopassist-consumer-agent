export type Specialist = "order" | "product" | "after_sales" | "clarify";

export interface OrderCard {
  id: string;
  product_name: string;
  status: string;
  delivered_on?: string;
  eligibility?: string;
}

export interface ChatEvent {
  type: "route" | "tool_result" | "answer" | "done";
  data: Record<string, unknown>;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  status?: string;
}
