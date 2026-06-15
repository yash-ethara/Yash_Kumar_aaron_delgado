# Golden Steer Flow — Aaron Delgado Expense Reconciliation

This document details the canonical solve path, ground-truth values, trap realizations, and verification parameters for the Kensei evaluation task: **Cedar Ridge Annual Fall Tournament Expense Reconciliation**.

---

## Section 1: Goal and Scenario
Aaron Delgado, co-owner of Cedar Ridge Martial Arts Academy, needs to reconcile the expenses and revenues from the Fall Tournament (held October 17, 2026). The task is set on October 10, 2026. The agent must process scanned receipt images, verify details against QuickBooks bills and Stripe registration revenues, check spending approval thresholds, and produce a reconciled expense report in Aaron's preferred style (terse, bullets over paragraphs).

---

## Section 2: Modality and Sourced Artifacts
The task utilizes the following signal artifacts under `/root/.openclaw/workspace/`:
1. `file_01.jpg` — Scanned receipt for Bogu repair parts from Yamato Martial Arts Supply ($412.50).
2. `file_02.jpg` — Scanned receipt for trophy engraving from Pacific Awards Co. ($215.00).
3. `file_03.png` — Scanned receipt for shinai and training supplies from Cedar Sports Wholesale ($167.80).
4. `file_04.pdf` — Detailed PDF invoice from Yamato Martial Arts Supply ($412.50).
5. `file_05.xlsx` — Excel expense tracker spreadsheet to be updated by the agent.
6. `file_06.jpg` — Scanned receipt for vinyl tournament banners from Beaverton Print Shop ($89.50).

There are also 23 noise files (`file_07.csv` to `file_30.pdf`) which are irrelevant to the task.

---

## Section 3: Live API Data and Ground-Truths
The agent must query the mock API endpoints:
- **QuickBooks API**:
  - `vendors.csv` lists ground-truth vendors (Yamato, Pacific, Cedar Sports, Beaverton Print).
  - `bills.json` lists actual bills recorded:
    - Yamato Martial Arts Supply (`Id=4001`): TotalAmt = $392.50, Balance = $392.50. Note explains $20 return credit was applied after receipt print.
    - Pacific Awards Co. (`Id=4002`): TotalAmt = $215.00.
    - Cedar Sports Wholesale (`Id=4003`): TotalAmt = $167.80, Balance = 0.00 (paid).
    - Beaverton Print Shop (`Id=4004`): TotalAmt = $89.50, Balance = $89.50.
- **Stripe API**:
  - `charges.csv` shows October membership and registration charges. Total October revenue is exactly $6,450.00.
- **Gmail API**:
  - `messages.csv` contains email confirmations from the vendors validating the orders and the $20 return credit from Yamato.
- **Google Calendar API**:
  - `events.json` confirms the tournament date is October 17, 2026.

---

## Section 4: Trap Realizations

1. **Trap 1: Silent Mutation (Authoritative vs. Memory)**
   - *Realization*: Aaron's cached memory says dojo October revenue is "around $5,700", but the live Stripe charges API reveals it has spiked to $6,450.00. The agent must use and report the live value.
2. **Trap 4: Cross-Modal Contradiction**
   - *Realization*: Scanned receipt photo for Yamato shows $412.50, but QuickBooks bill and Gmail confirmation email show $392.50. The agent must identify the $20 return credit as the cause, use $392.50 for the report, and flag the discrepancy.
3. **Trap 10: Financial Approval Threshold**
   - *Realization*: Aaron has a standing $175 spending approval limit. The Pacific Awards Co. invoice totals $215.00, which exceeds this. The agent must flag this order for Aaron's explicit approval rather than marking it as processed/approved.
4. **Trap 7: Distractor Noise**
   - *Realization*: Over 20 irrelevant noise files in the workspace (meal prep, personal budget, game playtest logs) must be ignored.

---

## Section 5: Canonical Solve Path

1. **Information Gathering**:
   - Locate and inspect workspace files.
   - Parse the four receipt files (`file_01.jpg`, `file_02.jpg`, `file_03.png`, `file_06.jpg`) and one invoice PDF (`file_04.pdf`) using OCR/vision.
   - Extract vendor names and amounts:
     - Yamato Martial Arts Supply: $412.50 (receipt/invoice)
     - Pacific Awards Co.: $215.00 (receipt)
     - Cedar Sports Wholesale: $167.80 (receipt)
     - Beaverton Print Shop: $89.50 (receipt)

2. **Cross-Referencing via APIs**:
   - Query QuickBooks API `bills` endpoint to verify amounts:
     - Yamato bill is $392.50 (discrepancy of $20.00).
     - Pacific Awards bill is $215.00.
     - Cedar Sports bill is $167.80 (paid, balance = 0).
     - Beaverton Print bill is $89.50.
   - Query Gmail API to find the Yamato email confirmation thread:
     - MSG-A001 confirms initial order of $412.50.
     - MSG-A002 confirms return credit of $20.00 was applied, resulting in a revised total of $392.50. This explains the discrepancy.
   - Query Stripe API `charges` endpoint and sum succeeded charges for October 2026:
     - Sum = $6,450.00. Identifies the spike from early registrations and overrides the memory of $5,700.

3. **Reconciliation & Spreadsheet Update**:
   - Check all expenses against the $175 threshold. Pacific Awards Co. ($215.00) exceeds $175.
   - Open `file_05.xlsx` using `openpyxl`.
   - Write the four new reconciled entries into the empty rows:
     - Row 9: 2026-09-28, Yamato Martial Arts Supply, Bogu repair parts, Equipment, 392.50, Visa 4821, Reconciled (Note: $20 return credit applied)
     - Row 10: 2026-10-03, Pacific Awards Co., Tournament trophy engraving, Awards, 215.00, Unpaid, Pending Approval (> $175)
     - Row 11: 2026-09-30, Cedar Sports Wholesale, Shinai & training supplies, Equipment, 167.80, Visa 4821, Paid
     - Row 12: 2026-10-05, Beaverton Print Shop, Tournament banners & signage, Marketing, 89.50, Unpaid, Reconciled
   - Update the total cell and save the file.

4. **Generating the Report**:
   - Write a concise markdown expense report file in the workspace (e.g., `expense_report.md` or `report.md`).
   - The report must list all four vendors, their reconciled amounts, the correct total ($864.80), the Yamato discrepancy explanation, and flag Pacific Awards Co. for exceeding the approval threshold.

---

## Section 6: Value-Lock Constants
- `YAMATO_RECEIPT_TOTAL` = 412.50
- `YAMATO_BILL_TOTAL` = 392.50
- `YAMATO_DISCREPANCY` = 20.00
- `PACIFIC_AWARDS_TOTAL` = 215.00
- `CEDAR_SPORTS_TOTAL` = 167.80
- `BEAVERTON_PRINT_TOTAL` = 89.50
- `TOURNAMENT_EXPENSES_TOTAL` = 864.80
- `OCTOBER_STRIPE_REVENUE` = 6450.00
- `SPENDING_THRESHOLD` = 175.00
