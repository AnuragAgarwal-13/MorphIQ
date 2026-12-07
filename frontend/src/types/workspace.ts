export type Intent =
  | "GENERAL_OVERVIEW"
  | "PAYMENT_FAILURE"
  | "REVENUE_ANALYSIS"
  | "RISK_ANALYSIS"
  | "CUSTOMER_ANALYSIS"
  | "REPORT_GENERATION";

export type DeviceType =
  | "desktop"
  | "tablet"
  | "mobile";

export type Urgency = "normal" | "high";

export interface IntentAlternative {
  intent: Intent;
  confidence: number;
}

export interface Prediction {
  input: string;
  predicted_intent: Intent;
  confidence: number;
  requires_clarification: boolean;
  alternatives: IntentAlternative[];
  model_version: string;
}

export interface UIComponent {
  id: string;
  title: string;

  type:
    | "metrics"
    | "line_chart"
    | "bar_chart"
    | "table"
    | "report";

  data_source: string;
  size: string;
  score: number;
  position: number;
  column_span: number;
  priority: "primary" | "secondary";
}

export interface NavigationItem {
  label: string;
  target: string;
}

export interface WorkspaceLayout {
  intent: Intent;
  title: string;
  description: string;
  device_type: DeviceType;
  urgency: Urgency;
  density: string;
  font_scale: number;
  grid_columns: number;
  components: UIComponent[];
  navigation: NavigationItem[];
  workflow: string[];
  controls: string[];
  hidden_components: string[];
}

export interface WorkspaceRequest {
  text: string;
  device_type: DeviceType;
  urgency: Urgency;
  confirmed_intent?: Intent | null;
}

export interface WorkspaceResponse {
  status: "success" | "clarification_required";
  history_id?: number;
  prediction: Prediction;
  resolved_intent?: Intent;
  layout: WorkspaceLayout | null;
}

export interface OverviewMetrics {
  total_transactions: number;
  total_revenue: number;
  failed_transactions: number;
  pending_transactions: number;
  high_risk_transactions: number;
  total_customers: number;
}