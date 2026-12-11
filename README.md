# Payroll-Intelligence-HRIS-Prototype
Canadian Payroll Intelligence and HRIS Analytics Prototype using MySQL, Python and Power BI


Payroll Intelligence & HRIS Compliance Prototype

An end-to-end Canadian Payroll Analytics & Compliance Audit Suite built in Python (pandas, openpyxl, Streamlit). This repository translates complex payroll operations—statutory garnishments, taxable benefit calculations, off-cycle Year-to-Date (YTD) adjustments, and pre-T4 reconciliations—into reproducible audit notebooks, live-formula Excel workbooks, and an interactive web application.

Live Interactive Prototype

Launch the Automated Pre-T4 & Off-Cycle Payroll Audit Gate
• Cross-System Reconciliation: Performs a two-way outer join between separate HRIS Payroll Register exports (Workday/Dayforce YTD accumulators & TD1 profiles) and Finance General Ledger (GL) CRA remittance ledgers.
• Built-In Synthetic Testing: Download sample HRIS and GL CSV files directly from the app sidebar to test real-time exception detection and export two-tab Excel audit sign-off reports.

Case Studies & Repository Architecture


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
