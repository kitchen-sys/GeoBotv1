#!/bin/bash
# Quick comparison of before/after cleaning

echo "======================================================================"
echo "                   BEFORE/AFTER COMPARISON"
echo "======================================================================"
echo ""

# Find the latest clean file
CLEAN_FILE=$(ls -t demo/output/students_clean_*.csv 2>/dev/null | head -1)

if [ ! -f "$CLEAN_FILE" ]; then
    echo "❌ No cleaned data found. Run the janitor first:"
    echo "   python -m powerschool_janitor clean --input demo/demo_students_500.csv --type students --output demo/output"
    exit 1
fi

echo "📊 Comparing first 3 students"
echo ""

echo "=============================== RAW DATA ================================"
head -4 demo/demo_students_500.csv
echo ""

echo "============================== CLEAN DATA ==============================="
head -4 "$CLEAN_FILE"
echo ""

echo "============================== CHANGES =================================="
echo ""
echo "✅ Names normalized to Title Case"
echo "✅ Dates normalized to YYYY-MM-DD"
echo "✅ Phones normalized to 10-digit"
echo "✅ Emails lowercased"
echo "✅ States uppercased to 2-letter codes"
echo "✅ Extra whitespace removed"
echo ""

# Count records
RAW_COUNT=$(wc -l < demo/demo_students_500.csv)
CLEAN_COUNT=$(wc -l < "$CLEAN_FILE")
RAW_COUNT=$((RAW_COUNT - 1))  # Subtract header
CLEAN_COUNT=$((CLEAN_COUNT - 1))  # Subtract header

echo "📈 Statistics:"
echo "   Raw records:    $RAW_COUNT"
echo "   Clean records:  $CLEAN_COUNT"
echo "   Failed:         $((RAW_COUNT - CLEAN_COUNT))"
echo "   Success rate:   $(awk "BEGIN {printf \"%.1f\", ($CLEAN_COUNT/$RAW_COUNT)*100}")%"
echo ""

# Show report summary
REPORT_FILE=$(ls -t demo/output/report_students_*.md 2>/dev/null | head -1)
if [ -f "$REPORT_FILE" ]; then
    echo "📄 Report: $REPORT_FILE"
    echo ""
    grep -A 10 "## Summary" "$REPORT_FILE" | head -15
fi
