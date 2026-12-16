# NAIS AI-Assisted Operating Model

**Status:** Proposed operating model; not a claim that autonomous agents are deployed.
**Applies to:** The independent NAIS repository only.

## Purpose

Use specialist AI roles to accelerate research, implementation, review and documentation while preserving a single governed codebase and deterministic acceptance criteria. GitHub Actions provides automated CI; it is not itself an AI-agent runtime.

## Specialist roles

| Role | Responsibility | Required output |
|---|---|---|
| Research & Engineering Supervisor | Own task sequencing, architecture boundaries and acceptance gates | Decision log, milestone report |
| Data Engineering | NSE/broker adapters, raw capture, provenance, parsing and storage | Source contracts, code, tests |
| Quantitative Research | Formalize Quarter Theory and Virgin-level methodology | Explicit rules, edge cases, test vectors |
| VWAP & Volume | Session-aware VWAP and deterministic volume metrics | Calculation spec, fixtures, tests |
| Options Intelligence | Contract master, expiry, OI and options data quality | Mapping rules, validation report |
| Market Intelligence | Regime and news/event context | Source register, timestamped evidence |
| Strategy Validation | Deterministic A/A+ qualification and statistical validation | Rules, backtest protocol, results |
| QA & Security | Regression, data integrity, secrets, dependency and boundary review | Test evidence, risk register |
| Dashboard | Read-only presentation and API integration | UI/API contract, usability checklist |

These are role definitions. They may be performed by ChatGPT-assisted workflows or future separately deployed agents; no persistent agent processes are implied.

## Execution rules

1. Work only in `ajithelectrical/NAIS`; never access or modify NIFTY-OFA.
2. No Order Flow, footprint, cumulative-delta or broker execution functionality.
3. No order placement, funds transfer or trading automation.
4. Do not commit credentials, tokens, personal account data or private raw datasets.
5. Every implementation task must include acceptance criteria and tests.
6. An agent may propose methodology; it cannot silently change approved methodology.
7. A module is frozen only after source-backed specification, tests, review, documentation and explicit acceptance evidence.
8. Preserve raw source artifacts; never silently repair or overwrite source data.
9. Clearly distinguish official source facts, measured results, inference and unverified assumptions.
10. AI confidence scores cannot substitute for deterministic setup qualification or statistical evidence.

## Current autonomous execution capability

- Connected GitHub tools can read and write repository files with authorized permissions.
- GitHub Actions can run tests on pushes, pull requests, manual dispatch and the configured weekday schedule.
- The current environment does not provide a persistent agent daemon, local Windows terminal, or guaranteed between-message execution.
- Broker authentication and local live-feed validation require user-controlled local setup.

## Intervention register

| ID | User intervention | Gate |
|---|---|---|
| I-01 | Confirm authoritative Quarter Theory variant and Pine Script reference | Before Quarter Engine implementation/freeze |
| I-02 | Authorize local FYERS credential configuration | Before FYERS live adapter test |
| I-03 | Authorize local Shahi credential configuration | Before Shahi live adapter test |
| I-04 | Confirm historical data rights and availability | Before large-scale backtesting |
| I-05 | Validate methodology against the approved TradingView reference | Before signal-engine freeze |
| I-06 | Run local Windows installation/connectivity checks | Before local deployment |
| I-07 | Review and approve dashboard behavior | Before dashboard release |
| I-08 | Approve production operating procedures | Before production release |

Credentials must be configured locally or through a secure secret manager; never paste them into chat or commit them.

## Reporting contract

Every milestone report must state:
- exact repository commit;
- files changed;
- tests actually run and their results;
- source evidence and known limitations;
- open defects and risks;
- user intervention needed, if any;
- next gated milestone.

Never report a task as complete solely because code was generated or committed.
