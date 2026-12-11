import io
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Payroll YTD & T4 Audit Gate", layout="wide")

st.title("Automated Pre-T4 & Off-Cycle Payroll Audit Gate")
st.markdown(
    "Reconcile your **HRIS Payroll Register** against your **Finance GL / CRA Remittance Ledger** "
    "to detect duplicate remittances, T4 box misalignments, and carried-over tax credits."
)

# --- Generate Two Realistic Synthetic Datasets (HRIS vs. Finance GL) ---
def generate_synthetic_files():
    hris_df = pd.DataFrame({
        'Employee_ID': ['EMP001', 'EMP002', 'EMP003', 'EMP004', 'EMP005', 'EMP006', 'EMP007'],
        'Employee_Name': ['A. Patel', 'M. Chen', 'S. Tremblay', 'D. Okafor', 'L. Roy', 'K. Sharma', 'J. Gagnon'],
        'YTD_Tax_Register': [12500.00, 8400.00, 15200.00, 9100.00, 10800.00, 14200.00, 6300.00],
        'Box14_Gross': [65000.00, 48000.00, 72000.00, 50000.00, 58000.00, 70000.00, 39000.00],
        'Box26_CPP_Pensionable': [65000.00, 48000.00, 74500.00, 50000.00, 58000.00, 70000.00, 39000.00],
        'Box24_EI_Insurable': [63200.00, 48000.00, 63200.00, 50000.00, 58000.00, 63200.00, 39000.00],
        'Master_TD1_Claim': [15705.00, 15705.00, 15705.00, 15705.00, 15705.00, 18000.00, 15705.00],
        'Applied_TD1_Last_Run': [15705.00, 15705.00, 15705.00, 31410.00, 15705.00, 36000.00, 15705.00],
        'Last_Run_Paid_Status': ['Paid', 'Paid', 'Paid', 'Pending_EFT', 'Paid', 'Paid', 'Paid']
    })

    gl_df = pd.DataFrame({
        'Employee_ID': ['EMP001', 'EMP002', 'EMP003', 'EMP004', 'EMP005', 'EMP006', 'EMP007'],
        'GL_Account': ['2140-CRA-TAX'] * 7,
        'CRA_Remitted_Total': [12500.00, 11200.00, 15200.00, 9100.00, 10800.00, 14200.00, 7500.00]
    })
    return hris_df, gl_df

sample_hris, sample_gl = generate_synthetic_files()

# --- Sidebar: Data Mode & Synthetic File Downloads ---
st.sidebar.header("1. Select Audit Mode")
data_mode = st.sidebar.radio(
    "Choose Data Source:",
    ["Run Built-In Case 3 Demo", "Upload 2 Separate Exports (HRIS + GL)"]
)

st.sidebar.divider()
st.sidebar.subheader("Need Test Files?")
st.sidebar.caption("Download synthetic HRIS & GL files to test the 2-way reconciliation:")

st.sidebar.download_button(
    "Download Sample HRIS Register (.csv)",
    data=sample_hris.to_csv(index=False),
    file_name="synthetic_hris_payroll_register.csv",
    mime="text/csv"
)
st.sidebar.download_button(
    "Download Sample GL Remittances (.csv)",
    data=sample_gl.to_csv(index=False),
    file_name="synthetic_finance_gl_remittances.csv",
    mime="text/csv"
)

df = None

if data_mode == "Run Built-In Case 3 Demo":
    df = pd.merge(sample_hris, sample_gl, on="Employee_ID", how="left")
else:
    st.sidebar.divider()
    st.sidebar.subheader("2. Upload System Exports")
    hris_file = st.sidebar.file_uploader("Upload HRIS Payroll Register (.csv / .xlsx)", type=["csv", "xlsx"])
    gl_file = st.sidebar.file_uploader("Upload Finance GL Remittances (.csv / .xlsx)", type=["csv", "xlsx"])

    if hris_file and gl_file:
        hris_in = pd.read_csv(hris_file) if hris_file.name.endswith(".csv") else pd.read_excel(hris_file)
        gl_in = pd.read_csv(gl_file) if gl_file.name.endswith(".csv") else pd.read_excel(gl_file)
        df = pd.merge(hris_in, gl_in, on="Employee_ID", how="outer")

# --- Audit Engine ---
if df is not None:
    df['CRA_Remitted_Total'] = df['CRA_Remitted_Total'].fillna(0)
    df['Remit_Variance'] = df['YTD_Tax_Register'] - df['CRA_Remitted_Total']
    df['T4_Box_Error'] = (df['Box14_Gross'] < df['Box26_CPP_Pensionable']) | (df['Box14_Gross'] < df['Box24_EI_Insurable'])
    df['TD1_Carryover_Error'] = df['Applied_TD1_Last_Run'] != df['Master_TD1_Claim']

    def classify_issue(row):
        if row['Remit_Variance'] < 0:
            return "Q1: Duplicate CRA Remittance"
        elif row['T4_Box_Error']:
            return "Q1: T4 Box 14/26 Misalignment"
        elif row['TD1_Carryover_Error']:
            return "Q2: Carried-Over TD1 Tax Credit"
        return "Clean - Ready for T4"

    def recommend_action(row):
        if row['Remit_Variance'] < 0:
            return f"Apply ${abs(row['Remit_Variance']):,.2f} credit to next CRA remittance; reconcile GL only."
        elif row['T4_Box_Error']:
            return "Run Off-Cycle YTD Adjustment (EFT=OFF, Auto-Remit=OFF) to align Box 14 & Box 26."
        elif row['TD1_Carryover_Error']:
            if row['Last_Run_Paid_Status'] == 'Pending_EFT':
                return "Reset Master TD1 -> Void/Rollback batch -> Re-run regular pay cleanly."
            return "Reset Master TD1 -> Post zero-cash off-cycle tax true-up."
        return "No action required."

    df['Audit_Finding'] = df.apply(classify_issue, axis=1)
    df['Remediation_Workflow'] = df.apply(recommend_action, axis=1)

    exceptions = df[df['Audit_Finding'] != "Clean - Ready for T4"]

    # Executive KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Employees Audited", len(df))
    col2.metric("Anomalies Detected", len(exceptions), delta=f"-{len(exceptions)} Issues", delta_color="inverse")
    col3.metric("Over-Remitted CRA Cash", f"${abs(df[df['Remit_Variance'] < 0]['Remit_Variance'].sum()):,.2f}")
    col4.metric("Pending EFT Rollbacks", len(df[(df['TD1_Carryover_Error']) & (df['Last_Run_Paid_Status'] == 'Pending_EFT')]))

    st.divider()

    # Interactive Filter & Exception Table
    show_only_errors = st.checkbox("Show Exceptions Only", value=False)
    display_df = exceptions if show_only_errors else df

    summary_cols = [
        'Employee_ID', 'Employee_Name', 'Remit_Variance', 'T4_Box_Error',
        'TD1_Carryover_Error', 'Last_Run_Paid_Status', 'Audit_Finding', 'Remediation_Workflow'
    ]
    st.subheader("Cross-System Audit Findings & Remediation Queue")
    st.dataframe(display_df[summary_cols], width='stretch', hide_index=True)

    # One-Click Excel Export
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        exceptions[summary_cols].to_excel(writer, sheet_name='Action_Required', index=False)
        df.to_excel(writer, sheet_name='Full_Reconciled_Ledger', index=False)

    st.download_button(
        label="Download Formatted Excel Audit Report (.xlsx)",
        data=buffer.getvalue(),
        file_name="cross_system_payroll_audit.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
else:
    st.info("Open the sidebar (`>>` top-left) to run the built-in demo or upload both HRIS and GL files.")
