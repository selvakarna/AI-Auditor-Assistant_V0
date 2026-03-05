import streamlit as st
import pdfplumber
import pandas as pd
import re

st.set_page_config(page_title="AI Auditor Assistant", layout="wide")

# -----------------------------
# Extract text from PDF
# -----------------------------
def extract_pdf_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


# -----------------------------
# Bank Statement Interest Extraction
# -----------------------------
def extract_bank_interest(text):

    pattern = r"Interest\s+([\d,]+\.\d+)"

    matches = re.findall(pattern, text)

    total_interest = 0

    for m in matches:
        value = float(m.replace(",", ""))
        total_interest += value

    return total_interest


# -----------------------------
# Form-16 Extraction
# -----------------------------
def extract_form16(text):

    salary_pattern = r"Gross Salary\s+([\d,]+\.\d+)"
    tds_pattern = r"TDS\s+([\d,]+\.\d+)"

    salary_match = re.search(salary_pattern, text)
    tds_match = re.search(tds_pattern, text)

    salary = 0
    tds = 0

    if salary_match:
        salary = float(salary_match.group(1).replace(",", ""))

    if tds_match:
        tds = float(tds_match.group(1).replace(",", ""))

    return salary, tds


# -----------------------------
# Invoice Extraction
# -----------------------------
def extract_invoice_total(text):

    pattern = r"Total\s+([\d,]+\.\d+)"

    matches = re.findall(pattern, text)

    total = 0

    for m in matches:
        value = float(m.replace(",", ""))
        total += value

    return total


# -----------------------------
# UI
# -----------------------------
st.title("AI Auditor Assistant")

st.write("Upload financial documents and generate tax summary automatically.")

col1, col2, col3 = st.columns(3)

with col1:
    bank_file = st.file_uploader("Upload Bank Statement PDF", type=["pdf"])

with col2:
    form16_file = st.file_uploader("Upload Form-16 PDF", type=["pdf"])

with col3:
    invoice_files = st.file_uploader(
        "Upload Invoice PDFs", type=["pdf"], accept_multiple_files=True
    )


if st.button("Generate Tax Summary"):

    interest_income = 0
    salary = 0
    tds = 0
    expenses = 0

    # Bank Statement
    if bank_file:
        bank_text = extract_pdf_text(bank_file)
        interest_income = extract_bank_interest(bank_text)

    # Form16
    if form16_file:
        form_text = extract_pdf_text(form16_file)
        salary, tds = extract_form16(form_text)

    # Invoices
    if invoice_files:
        for inv in invoice_files:
            inv_text = extract_pdf_text(inv)
            expenses += extract_invoice_total(inv_text)

    taxable_income = salary + interest_income - expenses

    data = {
        "Category": [
            "Salary Income",
            "Interest Income",
            "Business Expenses",
            "Taxable Income",
            "TDS Deducted",
        ],
        "Amount": [
            salary,
            interest_income,
            expenses,
            taxable_income,
            tds,
        ],
    }

    df = pd.DataFrame(data)

    st.subheader("Tax Summary")
    st.dataframe(df, use_container_width=True)

    # Download CSV
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Tax Summary CSV",
        data=csv,
        file_name="tax_summary.csv",
        mime="text/csv",
    )
