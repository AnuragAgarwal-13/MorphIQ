import { useEffect, useState } from "react";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

import { getAnalytics } from "../services/api";

import type { UIComponent } from "../types/workspace";


type DataRow = Record<string, unknown>;

interface Props {
  component: UIComponent;
  refreshKey?: number;
}

interface AnalyticsResult {
  key: string;
  data: DataRow | DataRow[] | null;
  error: string;
}


// Format data values

function formatValue(value: unknown): string {

  if (value === null || value === undefined) {
    return "—";
  }

  if (typeof value === "number") {
    return value.toLocaleString("en-IN", {
      maximumFractionDigits: 2,
    });
  }

  return String(value);
}


// Format column labels

function formatLabel(value: string): string {

  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}


// Dynamic component renderer

export default function ComponentRenderer({
  component,
  refreshKey = 0,
}: Props) {

  const requestKey =
    `${component.data_source}:${refreshKey}`;

  const [result, setResult] =
    useState<AnalyticsResult | null>(null);


  // Derive loading, data and error states

  const loading = result?.key !== requestKey;

  const data = loading ? null : result?.data;

  const error = loading
    ? ""
    : result?.error ?? "";


  // Fetch analytics from FastAPI

  useEffect(() => {

    let active = true;

    getAnalytics<DataRow | DataRow[]>(
      component.data_source
    )

      .then((response) => {

        if (active) {

          setResult({
            key: requestKey,
            data: response,
            error: "",
          });

        }
      })

      .catch(() => {

        if (active) {

          setResult({
            key: requestKey,
            data: null,
            error: "Unable to load component data.",
          });

        }
      });


    return () => {
      active = false;
    };

  }, [component.data_source, requestKey]);


  // Loading state

  if (loading) {
    return (
      <p className="component-loading">
        Loading analytics...
      </p>
    );
  }


  // Error state

  if (error) {
    return (
      <p className="component-error">
        {error}
      </p>
    );
  }


  // Empty state

  if (!data) {
    return <p>No data available.</p>;
  }


  // ==============================
  // KPI METRICS
  // ==============================

  if (
    component.type === "metrics" &&
    !Array.isArray(data)
  ) {

    return (

      <div className="metrics-grid">

        {Object.entries(data).map(([key, value]) => (

          <div className="metric-card" key={key}>

            <span>
              {formatLabel(key)}
            </span>

            <strong>

              {key === "total_revenue"
                ? `₹${Number(value).toLocaleString(
                    "en-IN",
                    {
                      maximumFractionDigits: 2,
                    }
                  )}`
                : formatValue(value)}

            </strong>

          </div>

        ))}

      </div>

    );
  }


  const rows = Array.isArray(data) ? data : [];


  // Handle empty analytics datasets

  if (!rows.length) {
    return <p>No records found.</p>;
  }


  // ==============================
  // REVENUE LINE CHART
  // ==============================

  if (component.type === "line_chart") {

    return (

      <ResponsiveContainer
        width="100%"
        height={300}
      >

        <LineChart data={rows}>

          <CartesianGrid
            strokeDasharray="3 3"
            stroke="#263449"
          />

          <XAxis
            dataKey="date"
            stroke="#94a3b8"
            tick={{ fontSize: 11 }}
          />

          <YAxis stroke="#94a3b8" />

          <Tooltip
            contentStyle={{
              background: "#111827",
              border: "1px solid #334155",
              borderRadius: 8,
              color: "#ffffff",
            }}
          />

          <Line
            type="monotone"
            dataKey="revenue"
            stroke="#818cf8"
            strokeWidth={3}
            dot={false}
          />

        </LineChart>

      </ResponsiveContainer>

    );
  }


  // ==============================
  // BAR CHARTS
  // ==============================

  if (component.type === "bar_chart") {

    const isCustomerChart =
      component.data_source === "customers";

    return (

      <ResponsiveContainer
        width="100%"
        height={300}
      >

        <BarChart data={rows}>

          <CartesianGrid
            strokeDasharray="3 3"
            stroke="#263449"
          />

          <XAxis

            dataKey={
              isCustomerChart
                ? "customer_name"
                : "error_code"
            }

            stroke="#94a3b8"
            tick={{ fontSize: 10 }}
            interval={0}
            angle={-25}
            textAnchor="end"
            height={90}
          />

          <YAxis stroke="#94a3b8" />

          <Tooltip
            contentStyle={{
              background: "#111827",
              border: "1px solid #334155",
              borderRadius: 8,
              color: "#ffffff",
            }}
          />

          <Bar

            dataKey={
              isCustomerChart
                ? "total_spending"
                : "failure_count"
            }

            fill="#818cf8"
            radius={[6, 6, 0, 0]}
          />

        </BarChart>

      </ResponsiveContainer>

    );
  }


  // ==============================
  // REPORT GENERATION
  // ==============================

  if (component.type === "report") {

    function exportCSV() {

      if (!rows.length) return;

      const headers = Object.keys(rows[0]);


      // Escape CSV values safely

      const escapeCell = (value: unknown) => {

        let cell = String(value ?? "");

        // Prevent spreadsheet formula injection

        if (/^[=+\-@\t\r\n]/.test(cell)) {
          cell = "'" + cell;
        }

        return `"${cell.replaceAll('"', '""')}"`;
      };


      const csv = [

        headers
          .map(escapeCell)
          .join(","),

        ...rows.map((row) =>
          headers
            .map((header) =>
              escapeCell(row[header])
            )
            .join(",")
        ),

      ].join("\n");


      const blob = new Blob([csv], {
        type: "text/csv;charset=utf-8;",
      });

      const url = URL.createObjectURL(blob);

      const link = document.createElement("a");

      link.href = url;

      link.download = "morphiq-report.csv";

      document.body.appendChild(link);

      link.click();

      link.remove();

      setTimeout(() => {
        URL.revokeObjectURL(url);
      }, 1000);

    }


    return (

      <div className="report-panel">

        <h3>Financial Report</h3>

        <p>
          {rows.length} available records ready
          for export.
        </p>

        <button
          onClick={exportCSV}
          disabled={!rows.length}
          className="primary-button"
        >
          Download CSV
        </button>

      </div>

    );
  }


  // ==============================
  // DYNAMIC DATA TABLES
  // ==============================

  const columns = Object.keys(rows[0]);


  return (

    <div className="table-container">

      <table className="analytics-table">

        <thead>

          <tr>

            {columns.map((column) => (

              <th key={column}>
                {formatLabel(column)}
              </th>

            ))}

          </tr>

        </thead>

        <tbody>

          {rows.slice(0, 15).map((row, index) => (

            <tr key={String(row.id ?? index)}>

              {columns.map((column) => (

                <td key={column}>
                  {formatValue(row[column])}
                </td>

              ))}

            </tr>

          ))}

        </tbody>

      </table>

      <p className="table-footer">

        Showing {Math.min(rows.length, 15)} of{" "}
        {rows.length} available records

      </p>

    </div>

  );
}