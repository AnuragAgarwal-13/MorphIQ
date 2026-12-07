import { useEffect, useState } from "react";

import {
  Layers3,
  Sparkles,
  LayoutDashboard,
  CreditCard,
  TrendingUp,
  ShieldAlert,
  Users,
  FileText,
  Monitor,
  Tablet,
  Smartphone,
  RefreshCw,
  ArrowRight,
  LoaderCircle,
  CheckCircle2,
  AlertCircle,
  Zap,
} from "lucide-react";

import { useWorkspaceStore } from "./stores/workspaceStore";

import ComponentRenderer from "./engine/ComponentRenderer";

import type {
  Intent,
  DeviceType,
  Urgency,
} from "./types/workspace";

import "./App.css";


const WORKSPACES = [
  {
    label: "Overview",
    intent: "GENERAL_OVERVIEW",
    query: "Show my dashboard",
    icon: LayoutDashboard,
  },
  {
    label: "Payments",
    intent: "PAYMENT_FAILURE",
    query: "Investigate failed transactions",
    icon: CreditCard,
  },
  {
    label: "Revenue",
    intent: "REVENUE_ANALYSIS",
    query: "Show monthly revenue growth",
    icon: TrendingUp,
  },
  {
    label: "Risk",
    intent: "RISK_ANALYSIS",
    query: "Find suspicious transactions",
    icon: ShieldAlert,
  },
  {
    label: "Customers",
    intent: "CUSTOMER_ANALYSIS",
    query: "Show our top customers",
    icon: Users,
  },
  {
    label: "Reports",
    intent: "REPORT_GENERATION",
    query: "Generate a financial report",
    icon: FileText,
  },
] as const;


const DEVICES = [
  { value: "desktop", icon: Monitor },
  { value: "tablet", icon: Tablet },
  { value: "mobile", icon: Smartphone },
] as const;


function App() {

  const {
    query,
    layout,
    prediction,
    deviceType,
    urgency,
    loading,
    error,
    requiresClarification,
    setQuery,
    setDeviceType,
    setUrgency,
    adaptWorkspace,
    resetWorkspace,
  } = useWorkspaceStore();

  const [refreshKey, setRefreshKey] = useState(0);


  useEffect(() => {
    void resetWorkspace();
  }, [resetWorkspace]);


  function openWorkspace(
    intent: Intent,
    text: string
  ) {
    void adaptWorkspace(text, intent);
  }


  function changeDevice(device: DeviceType) {

    setDeviceType(device);

    if (layout) {
      void adaptWorkspace(
        query || "Show my dashboard",
        layout.intent
      );
    }
  }


  function changeUrgency(value: Urgency) {

    setUrgency(value);

    if (layout) {
      void adaptWorkspace(
        query || "Show my dashboard",
        layout.intent
      );
    }
  }


  return (

    <div className="app-shell">

      {/* Sidebar */}

      <aside className="sidebar">

        <div className="brand">

          <div className="brand-icon">
            <Layers3 size={25} />
          </div>

          <div>
            <h2>MorphIQ</h2>
            <span>Adaptive Intelligence</span>
          </div>

        </div>


        <p className="section-label">WORKSPACES</p>

        <nav className="workspace-nav">

          {WORKSPACES.map((item) => {

            const Icon = item.icon;

            return (

              <button
                key={item.intent}
                disabled={loading}
                className={
                  layout?.intent === item.intent
                    ? "nav-button active"
                    : "nav-button"
                }
                onClick={() =>
                  openWorkspace(
                    item.intent,
                    item.query
                  )
                }
              >

                <Icon size={19} />

                <span>{item.label}</span>

              </button>

            );
          })}

        </nav>


        {layout && (

          <>

            <p className="section-label">
              ADAPTIVE NAVIGATION
            </p>

            <nav className="dynamic-nav">

              {layout.navigation.map((item) => (

                <button
                  key={item.target}
                  onClick={() =>
                    document
                      .getElementById(item.target)
                      ?.scrollIntoView({
                        behavior: "smooth",
                        block: "start",
                      })
                  }
                >

                  <ArrowRight size={14} />

                  {item.label}

                </button>

              ))}

            </nav>

          </>

        )}


        <div className="sidebar-footer">

          <span className="status-dot" />

          MorphIQ Demo Workspace

          <small>ML Model V2</small>

        </div>

      </aside>


      {/* Main workspace */}

      <main className="main-content">

        <header className="topbar">

          <div>
            <span className="eyebrow">
              INTELLIGENT ENTERPRISE WORKSPACE
            </span>

            <h1>MorphIQ Dashboard</h1>
          </div>


          <div className="topbar-actions">

            <div className="device-switch">

              {DEVICES.map((device) => {

                const Icon = device.icon;

                return (

                  <button
                    key={device.value}
                    title={device.value}
                    aria-label={device.value}
                    aria-pressed={
                      deviceType === device.value
                    }
                    disabled={loading}
                    className={
                      deviceType === device.value
                        ? "selected"
                        : ""
                    }
                    onClick={() =>
                      changeDevice(device.value)
                    }
                  >
                    <Icon size={18} />
                  </button>

                );
              })}

            </div>

            <button
              className="icon-button"
              title="Refresh analytics"
              aria-label="Refresh analytics"
              onClick={() =>
                setRefreshKey((value) => value + 1)
              }
            >
              <RefreshCw size={18} />
            </button>

          </div>

        </header>


        {/* AI intent input */}

        <section className="intent-panel">

          <div className="intent-heading">

            <div className="ai-icon">
              <Sparkles size={24} />
            </div>

            <div>

              <h2>What would you like to do?</h2>

              <p>
                Describe your objective and MorphIQ
                will adapt your workspace.
              </p>

            </div>

          </div>


          <form
            className="intent-form"
            onSubmit={(event) => {
              event.preventDefault();
              void adaptWorkspace(query);
            }}
          >

            <input
              value={query}
              onChange={(event) =>
                setQuery(event.target.value)
              }
              placeholder="Investigate today's failed transactions..."
              aria-label="Workspace objective"
              maxLength={500}
              disabled={loading}
            />

            <button
              className="primary-button"
              type="submit"
              disabled={loading}
            >

              {loading
                ? <LoaderCircle className="spinner" size={18} />
                : <Sparkles size={18} />}

              {loading
                ? "Adapting..."
                : "Adapt Workspace"}

            </button>

          </form>


          <div className="suggestions">

            {WORKSPACES.slice(1, 5).map((item) => (

              <button
                key={item.intent}
                disabled={loading}
                onClick={() =>
                  void adaptWorkspace(item.query)
                }
              >
                {item.query}
              </button>

            ))}

          </div>


          <div className="context-controls">

            <Zap size={16} />

            <label htmlFor="urgency">
              Task urgency
            </label>

            <select
              id="urgency"
              value={urgency}
              disabled={loading}
              onChange={(event) =>
                changeUrgency(
                  event.target.value as Urgency
                )
              }
            >
              <option value="normal">Normal</option>
              <option value="high">High priority</option>
            </select>

          </div>

        </section>


        {/* Error handling */}

        {error && (

          <div className="error-banner" role="alert">

            <AlertCircle size={20} />

            {error}

          </div>

        )}


        {/* Clarification handling */}

        {requiresClarification && prediction && (

          <section className="clarification-panel">

            <h3>Which workspace did you mean?</h3>

            <p>
              The model is uncertain about your objective.
              Select the intended workspace.
            </p>

            <div className="suggestions">

              {WORKSPACES.map((item) => (

                <button
                  key={item.intent}
                  disabled={loading}
                  onClick={() =>
                    void adaptWorkspace(
                      prediction.input,
                      item.intent
                    )
                  }
                >
                  {item.label}
                </button>

              ))}

            </div>

          </section>

        )}


        {/* AI prediction information */}

        {prediction && !requiresClarification && (

          <section className="prediction-banner">

            <CheckCircle2 size={21} />

            <div>

              <strong>
                {prediction.predicted_intent
                  .replaceAll("_", " ")}
              </strong>

              <span>
                ML prediction
              </span>

            </div>

            <div className="confidence">

              {(prediction.confidence * 100).toFixed(2)}%

              <small>Model confidence</small>

            </div>

          </section>

        )}


        {/* Dynamic workspace */}

        {layout && (

          <section
            className={`workspace ${layout.density}`}
            style={{
              fontSize: `${layout.font_scale}rem`,
            }}
          >

            <div className="workspace-heading">

              <div>
                <span className="eyebrow">
                  GENERATED WORKSPACE
                </span>

                <h2>{layout.title}</h2>

                <p>{layout.description}</p>
              </div>

              <span className="component-count">

                {layout.components.length} active ·{" "}

                {layout.hidden_components.length} hidden

              </span>

            </div>


            {/* Task-specific workflow */}

            <div className="workflow">

              {layout.workflow.map((step, index) => (

                <div
                  key={step}
                  className="workflow-step"
                >

                  <span>{index + 1}</span>

                  {step}

                  {index < layout.workflow.length - 1 && (
                    <ArrowRight size={15} />
                  )}

                </div>

              ))}

            </div>


            {/* Dynamic component rendering */}

            <div
              className={`dashboard-grid device-${layout.device_type}`}
            >

              {layout.components.map((component) => (

                <article
                  key={component.id}
                  id={component.id}
                  className={`dashboard-card ${component.priority}`}
                  style={{
                    gridColumn:
                      `span ${component.column_span}`,
                  }}
                >

                  <div className="card-heading">

                    <h3>{component.title}</h3>

                    <span className="relevance-score">

                      {component.score}% relevance

                    </span>

                  </div>

                  <ComponentRenderer
                    component={component}
                    refreshKey={refreshKey}
                  />

                </article>

              ))}

            </div>

          </section>

        )}

        {!layout && loading && (

          <div className="initial-loading">

            <LoaderCircle
              size={32}
              className="spinner"
            />

            Initializing intelligent workspace...

          </div>

        )}

        <footer className="main-footer">
          MorphIQ · WebMorph Challenge · Synthetic demo data
        </footer>

      </main>

    </div>

  );
}

export default App;