# Payroll-Intelligence-HRIS-Prototype
Canadian Payroll Intelligence and HRIS Analytics Prototype using MySQL, Python and Power BI


Payroll Intelligence & HRIS Compliance Prototype

An end-to-end Canadian Payroll Analytics & Compliance Audit Suite built in Python (pandas, openpyxl, Streamlit). This repository translates complex payroll operations—statutory garnishments, taxable benefit calculations, off-cycle Year-to-Date (YTD) adjustments, and pre-T4 reconciliations—into reproducible audit notebooks, live-formula Excel workbooks, and an interactive web application.

Live Interactive Prototype

Launch the Automated Pre-T4 & Off-Cycle Payroll Audit Gate
• Cross-System Reconciliation: Performs a two-way outer join between separate HRIS Payroll Register exports (Workday/Dayforce YTD accumulators & TD1 profiles) and Finance General Ledger (GL) CRA remittance ledgers.
• Built-In Synthetic Testing: Download sample HRIS and GL CSV files directly from the app sidebar to test real-time exception detection and export two-tab Excel audit sign-off reports.

Case Studies & Repository Architecture
EXPLAIN THE CASES:
In Case 1, when an employee has both an Ontario FRO family support order and a CRA Requirement to Pay, provincial family support takes legal priority over the CRA—and both share a single 50% statutory net-pay ceiling under Ontario's Wages Act, calculated after mandatory tax, CPP, and EI only. On a $2,500 bi-weekly run, that creates a $949.25 garnishable pool: we fund the $800 FRO order in full first, allocate the remaining $149.25 to CRA, and defer $250.75. Operationally, the key is setting up FRO within 14 days, remitting on time, and immediately notifying the CRA Collections Officer with a copy of the FRO notice—plus sending FRO their Employer Notice within 10 days if pay ever drops below the 50% cap
In Case 2, the core compliance distinction under CRA Guide T4130 is separating accountable business expenses—like a basic, fixed-cost business cell phone plan with zero personal overages—from taxable allowances and personal benefits. Flat allowances, personal phone or internet shares, personal car allowances, and gym memberships are 100% taxable cash benefits subject to tax, CPP, EI, and vacation pay under Box 14 and Code 40, while employer-leased cars and direct-to-vendor internet are non-cash benefits—EI-exempt, reported under Code 34 or Code 40. To prevent debit failures and compliance misses in an automated SaaS platform, I paired an immediate Same-Day EFT/Wire containment plan with pre-payroll guardrails that block Auto-Approval whenever a client creates an unverified custom code or net funding jumps more than 10%.
"In Case 3, comparing the payroll register against our CRA remittance ledger caught three classic off-cycle pitfalls before T4 filing: duplicate CRA remittances where Auto-Remit was left on, a Box 14/26 mismatch that would trigger a PIER review, and a one-time TD1 override that carried into a regular run. The golden rule across all fixes is separating cash movement from T4 reporting—using GL credits when extra cash already went to CRA, voiding pending EFTs before transmission, and keeping EFT and Auto-Remit turned OFF whenever we do a YTD-only adjustment."


Case Study	Notebook / Deliverable	Compliance Focus & Technical Implementation
Case 1: Statutory Garnishments
	case1_garnishment.ipynb	Automates disposable earnings calculations, statutory exemption thresholds, and priority ordering across concurrent wage garnishments (family support vs. CRA Requirements to Pay vs. commercial writs).
Case 2: Taxable Benefits
	case2_taxable_benefits.ipynb	Models non-cash and cash taxable benefit valuations (e.g., employer-paid premiums, automobile standby/operating charges), mapping pensionable (CPP), insurable (EI), and income tax withholding treatments for T4 reporting.
Case 3: Off-Cycle & Pre-T4 Audit
	case3_payroll_ytd_t4_audit.ipynb
app.py
case3_payroll_audit_explained.xlsx	Q1 (Zero-Cash Off-Cycle Controls): Detects duplicate CRA remittances (-$4,000.00 variance) and T4 Box 14 vs. Box 26/24 misalignments (preventing CRA PIER assessments), routing fixes to GL credit offsets or EFT=OFF / Auto-Remit=OFF batches.
Q2 (TD1 Carry-Over Remediation): Flags recurring TD1 master profile overrides on subsequent regular runs and branches fixes between pre-transmission batch rollbacks (Pending_EFT) and post-pay tax true-ups.
