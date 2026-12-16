# Changelog

## 2.2.0 - 2026-12-16

- Ask tests that emulate a condition (touch pointer, reduced motion, slow
  network, locale or clock) to show it took effect before trusting a pass.

## 2.1.1 - 2026-11-04

- Point verification-environment and tooling work to `verification-tooling`;
  retain ownership of test methodology and coverage decisions.

## 2.1.0 - 2026-10-07

- Add conditional test-retirement guidance: preserve distinct contracts, inspect
  relevant history and replacement coverage, and verify affected production consumers.
- Confirm scripted mutations reached the tested artifact before interpreting results.

## 2.0.0 - 2026-09-23

- Retain behavioral tests, meaningful red/green evidence, dependency fidelity, and conditional runtime authority probes. Replace blanket mutation/reporting requirements and latency rankings with targeted controls; scope network proof to the claim.

## 1.3.0 - 2026-08-16

- Add "Network Boundaries Need Three Separate Proofs": separate deterministic policy tests, the connected peer observed from the real transport, and a fixed public end-to-end control; a loopback fixture never proves public-destination enforcement. Adds behavioral scenario S5 and a completion-check bullet.

## 1.2.0 - 2026-08-10

- Add 'A Passing Test Is Not Yet Evidence': three shapes of a test passing for the wrong reason, plus mutation-probing corrections and pairing refusal/emptiness assertions with controls.

## 1.1.0 - 2026-07-22

- Add conditional effective authority-boundary testing with two-sided capability
  matrices, isolated real-runtime probes, host-observed evidence, red/green leak
  reproduction, and proof-freshness invalidation.
