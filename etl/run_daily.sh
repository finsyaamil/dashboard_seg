#!/bin/bash
# Usage: run_daily.sh <SEG_Cash_Management_Report.xlsx> <PO_Credit_data.csv>
# Layout wajib: /home/claude/work/{index.html,etl/,new/,chk.js}. Hasil: /home/claude/work/index.html
set -e
XLSX="$1"; PO="$2"
W=/home/claude/work; cd $W/etl; mkdir -p $W/new
TODAY=$(TZ=Asia/Jakarta date +%F); Y=${TODAY:0:4}; M=$((10#${TODAY:5:2})); D=$((10#${TODAY:8:2}))
sed -i "s#^F='.*'#F='$PO'#; s#^TODAY=datetime.date(.*)#TODAY=datetime.date($Y,$M,$D)#" ap.py
sed -i "s#^todayStr = '.*'#todayStr = '$TODAY'#" build_sched.py
python3 -I export_xlsx.py "$XLSX"
for s in build_dm inject_dm build_sched inject_sched build_pnl inject_pnl build_lpk inject_lpk ap; do python3 -I $s.py > /tmp/etl_$s.log 2>&1 || { echo "GAGAL: $s"; tail -5 /tmp/etl_$s.log; exit 1; }; done
python3 -I sync.py | tail -5
python3 -I stamp.py
node $W/chk.js $W/index.html
