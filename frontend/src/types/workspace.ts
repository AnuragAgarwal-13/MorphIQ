export type Intent =
  | "GENERAL_OVERVIEW"
  | "INCIDENT_ANALYSIS"
  | "INFRASTRUCTURE_MONITORING"
  | "TICKET_ANALYSIS"
  | "SECURITY_ANALYSIS"
  | "SLA_ANALYSIS"
  | "ASSET_MANAGEMENT"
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
  preference_weight: number;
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
  selection_source?: "manual" | "model";
  layout: WorkspaceLayout | null;
}

