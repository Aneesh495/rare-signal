/** Reactive state store with URL hash routing and local draft persistence. */

import type { ActiveTab, AdjudicationRole, ObjectiveMode, PolicyResponseDTO } from "../types/domain";
import type { ConstraintMatrixRowDTO } from "../charts/constraintMatrixSvg";
import type { EntityRecordDTO } from "../components/entityInspectorModal";
import type { ObjectiveCompareResponseDTO } from "../components/objectiveComparatorPanel";
import type { TournamentStandingDTO } from "../components/tournamentPanel";
import type { DisambiguationResponseDTO } from "../components/aliasCollisionPanel";
import type { RouteTelemetryRowDTO } from "../charts/telemetryLatencySvg";
import type {
  AdjudicationEventDTO,
  AutocompleteItemDTO,
  DatasetCheckResponseDTO,
  DatasetPromptRowDTO,
  EvalSummaryResponseDTO,
  ExternalObservationDTO,
  GameRoundDTO,
  OverviewResponseDTO,
} from "../types/api";

export interface ToastMessage {
  kind: "info" | "error";
  text: string;
}

export interface AppState {
  activeTab: ActiveTab;
  helpOpen: boolean;
  overview: OverviewResponseDTO | null;
  toast: ToastMessage | null;

  // Timed Rarity Challenge state
  activeRound: GameRoundDTO | null;
  roundPromptIdx: number;
  roundBlindMode: boolean;
  roundCategory: string;
  roundAnswerDraft: string;
  roundElapsedSeconds: number;
  autocompleteItems: AutocompleteItemDTO[];
  challengeBusy: boolean;

  // Prompt Lab / Ranked Suggestion View state
  labPrompt: string;
  labObjective: ObjectiveMode;
  labModel: string;
  labRiskAversion: number;
  labMinPAccepted: number;
  labTimeBudgetMs: number;
  labUseCache: boolean;
  labLoading: boolean;
  labResponse: PolicyResponseDTO | null;
  labCompareData: ObjectiveCompareResponseDTO | null;
  labMatrixRows: ConstraintMatrixRowDTO[];
  inspectedEntity: EntityRecordDTO | null;

  // Dataset Checker & Editor state
  datasetCategory: string;
  datasetSplit: string;
  datasetSearch: string;
  datasetRows: DatasetPromptRowDTO[];
  checkerPrompt: string;
  checkerCandidate: string;
  checkerResult: DatasetCheckResponseDTO | null;
  disambiguateQuery: string;
  disambiguateResult: DisambiguationResponseDTO | null;

  // Reversible Adjudication & Observations state
  adjudicationEvents: AdjudicationEventDTO[];
  adjPromptId: string;
  adjCanonicalId: string;
  adjRole: AdjudicationRole;
  externalObservations: ExternalObservationDTO[];

  // Model & Study Inspector state
  evalSummary: EvalSummaryResponseDTO | null;
  evalLoading: boolean;
  tournamentStandings: TournamentStandingDTO[];
  tournamentLoading: boolean;
  telemetryRoutes: RouteTelemetryRowDTO[];
}

const VALID_TABS: ActiveTab[] = ["challenge", "prompt_lab", "dataset", "adjudication", "study"];

function readInitialTab(): ActiveTab {
  const hash = window.location.hash.replace("#", "") as ActiveTab;
  return VALID_TABS.includes(hash) ? hash : "challenge";
}

function readDraft(key: string, fallback: string): string {
  try {
    return window.localStorage.getItem(`rare_signal_${key}`) ?? fallback;
  } catch {
    return fallback;
  }
}

export class StateStore {
  private state: AppState;
  private listeners = new Set<(state: AppState) => void>();

  constructor() {
    this.state = {
      activeTab: readInitialTab(),
      helpOpen: false,
      overview: null,
      toast: null,

      activeRound: null,
      roundPromptIdx: 0,
      roundBlindMode: true,
      roundCategory: "All",
      roundAnswerDraft: "",
      roundElapsedSeconds: 0,
      autocompleteItems: [],
      challengeBusy: false,

      labPrompt: readDraft("labPrompt", "Name a landlocked country in Africa ending in i"),
      labObjective: "top_tier",
      labModel: "calibrated_joint",
      labRiskAversion: 0.25,
      labMinPAccepted: 0.35,
      labTimeBudgetMs: 180,
      labUseCache: true,
      labLoading: false,
      labResponse: null,
      labCompareData: null,
      labMatrixRows: [],
      inspectedEntity: null,

      datasetCategory: "All",
      datasetSplit: "All",
      datasetSearch: "",
      datasetRows: [],
      checkerPrompt: readDraft("checkerPrompt", "Name a country in Asia"),
      checkerCandidate: readDraft("checkerCandidate", "Ceylon"),
      checkerResult: null,
      disambiguateQuery: "Quetzal",
      disambiguateResult: null,

      adjudicationEvents: [],
      adjPromptId: "",
      adjCanonicalId: "",
      adjRole: "curator",
      externalObservations: [],

      evalSummary: null,
      evalLoading: false,
      tournamentStandings: [],
      tournamentLoading: false,
      telemetryRoutes: [],
    };
  }

  get(): AppState {
    return this.state;
  }

  subscribe(fn: (s: AppState) => void): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  set(patch: Partial<AppState>): void {
    this.state = { ...this.state, ...patch };
    if (patch.activeTab) {
      window.location.hash = patch.activeTab;
    }
    if (patch.labPrompt !== undefined) {
      try {
        window.localStorage.setItem("rare_signal_labPrompt", patch.labPrompt);
      } catch {
        // Ignore storage quota errors cleanly
      }
    }
    if (patch.checkerPrompt !== undefined) {
      try {
        window.localStorage.setItem("rare_signal_checkerPrompt", patch.checkerPrompt);
      } catch {
        // Ignore
      }
    }
    if (patch.checkerCandidate !== undefined) {
      try {
        window.localStorage.setItem("rare_signal_checkerCandidate", patch.checkerCandidate);
      } catch {
        // Ignore
      }
    }
    this.listeners.forEach((fn) => fn(this.state));
  }
}
