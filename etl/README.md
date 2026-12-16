# ETL harian dashboard SEG
Layout kerja: /home/claude/work/{index.html, etl/, new/, chk.js}
Jalankan: `etl/run_daily.sh <SEG_Cash_Management_Report.xlsx> <PO_Credit_data.csv>`
Sumber Drive: SEG Cash Management Report (xlsx export, id 1WYTG7Xw8Oa-ru2hdad37P-MY1lLI9rwqvTBfJavAV9g),
PO Credit Source Data Dashboard (tab data, csv export, id 17ApCaBAk1SfonH9jFVQgwrMSJ-PJUucuZwYyi_C5eXE).
Piutang (AR) dan SO Related tidak ikut run harian (upload manual -> build_ar/inject_ar, build_so/inject_so).
