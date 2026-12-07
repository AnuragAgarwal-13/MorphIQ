import { create } from "zustand";

import { generateWorkspace } from "../services/api";

import type {
  DeviceType,
  Intent,
  Urgency,
  Prediction,
  WorkspaceLayout,
} from "../types/workspace";


interface WorkspaceState {

  query: string;
  layout: WorkspaceLayout | null;
  prediction: Prediction | null;
  historyId: number | null;

  deviceType: DeviceType;
  urgency: Urgency;

  loading: boolean;
  error: string | null;
  requiresClarification: boolean;

  setQuery: (query: string) => void;
  setDeviceType: (device: DeviceType) => void;
  setUrgency: (urgency: Urgency) => void;

  adaptWorkspace: (
    text: string,
    confirmedIntent?: Intent
  ) => Promise<void>;

  resetWorkspace: () => Promise<void>;
}


export const useWorkspaceStore =
  create<WorkspaceState>((set, get) => ({

    query: "",
    layout: null,
    prediction: null,
    historyId: null,

    deviceType: "desktop",
    urgency: "normal",

    loading: false,
    error: null,
    requiresClarification: false,


    setQuery: (query) => set({ query }),

    setDeviceType: (deviceType) =>
      set({ deviceType }),

    setUrgency: (urgency) =>
      set({ urgency }),


    adaptWorkspace: async (
      text,
      confirmedIntent
    ) => {

      if (get().loading) return;

      if (text.trim().length < 3) {

        set({
          error: "Please enter a valid objective.",
        });

        return;
      }

      set({
        loading: true,
        error: null,
        query: text,
        requiresClarification: false,
      });

      try {

        const response = await generateWorkspace({

          text: text.trim(),

          device_type: get().deviceType,

          urgency: get().urgency,

          confirmed_intent:
            confirmedIntent ?? null,

        });


        if (
          response.status ===
          "clarification_required"
        ) {

          set({
            prediction: response.prediction,
            requiresClarification: true,
            loading: false,
          });

          return;
        }


        set({

          layout: response.layout,

          prediction: response.prediction,

          historyId:
            response.history_id ?? null,

          requiresClarification: false,

          loading: false,

        });


      } catch (error) {

        set({

          error:
            error instanceof Error
              ? error.message
              : "Unable to generate workspace.",

          loading: false,

        });
      }
    },


    resetWorkspace: async () => {

      await get().adaptWorkspace(
        "Show my dashboard",
        "GENERAL_OVERVIEW"
      );
    },

  }));