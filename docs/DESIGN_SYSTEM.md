# FraudGuard UI/UX standards

Mandatory acceptance criteria for all future frontend work.

## Visual system
Default dark enterprise fintech interface. Canvas #0B1220, surface #131F32, accent #14B8A6, information #3B82F6, primary text #F1F5F9, secondary #94A3B8. Risk colors green #22C55E, amber #F59E0B, red #EF4444; always pair with text and icons. Use dark text on bright accent buttons where needed for contrast. Provide a coherent light theme as a future enhancement. English interface initially; keep layouts localization-ready.

## Layout and typography
Use shared CSS tokens, 4/8px spacing scale, consistent 8–14px radii, restrained shadows, system or Inter typography, tabular numerals, clear headings and aligned grids. Responsive at 360, 768, 1024 and 1440px; no page-level horizontal overflow. Tables may scroll within their own container. Avoid unnecessary gradients, animation and oversized controls.

## Interaction
Real navigation, meaningful actions, keyboard focus, accessible labels, loading/empty/error/success states, clear validation, predictable filters and sorting, confirmation for destructive actions. Target WCAG 2.2 AA; verify contrast, keyboard operation, reduced motion and target sizes. Never use color alone to communicate risk.

## Dashboard
Prioritize risk overview, transaction activity, risk distribution, recent transactions and review queue. Charts require accessible labels, units and actual API-backed data. Explicitly label synthetic data and untrained model status. No invented metrics or decorative charts masquerading as data.

## Definition of done
Each new screen must pass frontend build, functional interaction checks, responsive viewport checks, keyboard review and visual review. Record outstanding issues; do not claim accessibility conformance without testing. Preserve API contracts and avoid coupling styling to inference logic.
