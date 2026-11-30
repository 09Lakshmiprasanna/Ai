# Complete Defect Register

## P1 - High
1. ISSUE-001: Frontend has no automated tests
2. ISSUE-002: No live deployment
3. ISSUE-003: No GitHub remote repository
4. ISSUE-004: ML accuracy on binarized target (remediated - now regression)
5. ISSUE-005: No auth enforcement on some endpoints

## P2 - Medium
6. ISSUE-006: Models loaded from disk on every request (remediated - lifespan registry)
7. ISSUE-007: No .gitignore (remediated - created)
8. ISSUE-008: Limited test coverage (11 tests)
9. ISSUE-009: Documentation has repetitive filler
10. ISSUE-010: No actual screenshots in docs/presentation
11. ISSUE-011: SQLite not suitable for production
12. ISSUE-012: No rate limiting (remediated - slowapi)
13. ISSUE-013: No error boundary in frontend

## P3 - Low
14. ISSUE-014: Deprecation warnings in tests
15. ISSUE-015: No architecture diagrams in paper
16. ISSUE-016: Presentation lacks visual design
17. ISSUE-017: CORS could be more restrictive

## P4 - Polish
18. ISSUE-018: Minor spacing inconsistencies in frontend
19. ISSUE-019: No slide transitions in presentation

## Fixed Issues
- ISSUE-004: ML converted to regression ✓
- ISSUE-006: Model registry implemented ✓
- ISSUE-007: .gitignore created ✓
- ISSUE-012: Rate limiting added ✓