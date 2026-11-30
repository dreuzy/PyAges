# PyAges scientific workflow

This diagram separates scientific inputs, repeated forward calculations,
inference methods, and auditable outputs. The inference branches are
alternatives: choosing a deterministic objective does not change the
Metropolis--Hastings likelihood, and convergence diagnostics apply only to
posterior chains. Standalone [SVG](figure1_overview.svg),
[PNG](figure1_overview.png), and [PDF](figure1_overview.pdf) exports are
retained for review workflows that cannot render Mermaid directly.

```{mermaid}
flowchart TB
  %% Increase font size for publication
  %% Mermaid theme variables are supported by mermaid-cli
  %% At the 110 mm manuscript width, 18 px remains above 9 pt.
  %% Use straight connectors so every arrow has an unambiguous source and target
  %%{init: {"theme": "base", "flowchart": {"curve": "linear", "nodeSpacing": 55, "rankSpacing": 65}, "themeVariables": {"fontFamily": "Arial, Helvetica, sans-serif", "fontSize": "18px", "lineColor": "#4b6a8b"}}}%%
  %% Node styles
  classDef main fill:#e9f0f8,stroke:#4b6a8b,stroke-width:1.2,color:#1c2b3a;
  classDef side fill:#f4f6f8,stroke:#8a97a5,stroke-width:1,color:#1c2b3a;
  classDef output fill:#eef6f2,stroke:#5b8b6f,stroke-width:1.2,color:#1c2b3a;

  %% Scientific inputs
  OBS["Observations<br/>value, uncertainty, unit, date"]:::side
  TRACER["Tracer definitions<br/>recharge history, decay, production"]:::side
  LPM["LPM definition<br/>probability law, domains, ranges, prior"]:::side

  %% Shared prepared calculation
  PREP["Validated calibration problem<br/>and target fingerprint"]:::main
  FORWARD["Repeated forward evaluation<br/>K(t, age) convolved with dF"]:::main
  SCORE["Comparison with observations<br/>residuals, objective or likelihood"]:::main

  %% Alternative inference methods
  INV["Deterministic inversion<br/>explicit L1 or squared L2"]:::main
  SF["Simplex / FUQ<br/>search and uncertainty samples"]:::main
  MH["Metropolis-Hastings<br/>single or qualified multi-chain"]:::main

  %% Results and evidence
  POINT["Point estimates and<br/>search samples"]:::output
  CHAINS["Paired posterior chains<br/>and derived quantities"]:::output
  EVIDENCE["Fit diagnostics and evidence<br/>chain convergence where applicable<br/>settings, seeds, checksums, manifest"]:::output

  %% Flow
  OBS --> PREP
  TRACER --> PREP
  LPM --> PREP
  PREP --> FORWARD
  FORWARD --> SCORE
  OBS --> SCORE
  SCORE --> INV
  SCORE --> SF
  SCORE --> MH
  INV --> POINT
  SF --> POINT
  MH --> CHAINS
  POINT --> EVIDENCE
  CHAINS --> EVIDENCE

  %% Keep all connectors visible and consistent in print and HTML exports
  linkStyle default stroke:#4b6a8b,stroke-width:1.8px,fill:none;
```
