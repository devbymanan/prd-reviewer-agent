# PRD: Smart Expense Split & Group Settlement (v1.2)

Owner: Core Payments PM | Tech Lead: S. Ahmed | Target Release: Q4 2026

## 1. Problem Statement & Business Context

Peer-to-peer (P2P) transfer data from Q2-Q3 2026 shows 38% of multi-recipient transfers occur within 2 hours of a restaurant or ride-share POS transaction, yet users manually calculate splits outside the app. Post-transaction surveys (n=1,240) indicate 61% of users abandon splitting small bills (< PKR 3,000) due to friction in requesting money individually. Business objective: grow P2P transaction frequency, our main driver of wallet retention.

## 2. Target Personas

- **Primary: university students and young professionals (ages 18-30)** splitting dining, fuel and group-trip expenses with 2-8 friends.
- **Secondary: the friends who receive a split request** and need to pay quickly and safely.

## 3. User Stories

- US-1: As a young professional who just paid for a group dinner, I want to split the bill from my transaction history so that I do not have to calculate and request each share by hand.
- US-2: As a student splitting fuel costs unevenly, I want to enter custom amounts or percentages so that each friend pays their real share.
- US-3: As a friend who receives a split request, I want to pay it in one tap so that settling up takes seconds.

## 4. Functional Scope & Acceptance Criteria

- FR-1 (US-1) Split creation from transaction history: Given a settled POS or P2P debit transaction of at least PKR 100, when the user taps "Split Bill", then they can select 1 to 15 contacts from their phonebook or recent transfers.
- FR-2 (US-2) Split calculation and validation: Given a custom or percentage split, when the participant shares do not add up to 100% of the bill (within a PKR 1 rounding tolerance), then the "Send Requests" button stays disabled and shows the exact remaining balance.
- FR-3 (US-3) One-tap settlement: Given a recipient receives a split request notification, when they tap "Pay Now" and authenticate with biometrics or PIN, then the funds move immediately to the creator's wallet and the split item shows "Settled" in real time.

## 5. Out-of-Scope (Non-Goals for v1)

OCR scanning of receipt line items, recurring monthly subscriptions, and multi-currency conversion. All three are deferred to v2.

## 6. Edge Cases & Error Handling

- Non-registered contacts: if an invited number has no account, send a deep-link SMS invite and hold the split slot for 7 days before it expires.
- Insufficient balance or Raast timeout (> 10 s): keep the request "Pending", prevent duplicate debits with idempotency keys, and show a retry prompt.
- Self-share and rounding: the creator's own share is marked "Paid"; any 1-rupee remainder from an odd split is assigned to the creator.

## 7. Success Metrics (KPIs)

- Primary: 22% of active P2P senders (baseline 0%, new feature) create at least one split within 60 days of launch, measured from `split_request_sent` events.
- Secondary: monthly P2P transactions per active user rise from 4.1 to 4.7 (+15%) within 90 days, measured in the payments data warehouse.
- Guardrail: split creation completes in under 25 seconds at p90, with a payment failure rate below 0.5%.

## 8. Non-Functional Requirements

- Performance: split creation API p95 latency under 300 ms; push notifications dispatched within 3 seconds.
- Security & privacy: mask full IBAN and account numbers in group views; idempotency keys on all settlement endpoints; at most 1 reminder per debtor per 24 hours.
- Analytics: log `split_initiated`, `split_mode_selected`, `split_request_sent` and `split_settled` with `group_size` and `total_amount_bucket`.

## 9. Dependencies

- Raast instant-payment API (owned by the Payments Platform team) for settlement.
- Push notification service (Mobile Platform team) for split requests and the 24-hour reminder.
- Contacts permission on iOS and Android for the contact picker.

## 10. Risks & Mitigations

- Raast downtime during peak dinner hours: queue settlements as "Pending" and retry automatically for up to 30 minutes.
- Reminder spam complaints: hard limit of 1 reminder per debtor per 24 hours, and a "mute this group" option.
- Fraud through fake split requests: requests only go to existing contacts or recent transfer partners.

## 11. Rollout Plan

1. Week 1: internal staff beta (about 300 users) behind a feature flag.
2. Weeks 2-3: 10% of active P2P senders in Karachi and Lahore; go ahead only if the payment failure rate stays below 0.5%.
3. Week 4: 100% of users. Rollback: switch off the feature flag; pending splits stay payable from the notification inbox.
