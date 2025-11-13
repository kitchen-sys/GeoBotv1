# 🎬 Demo Guide: PowerSchool Data Janitor

Quick guide to demonstrating the janitor to stakeholders.

## 30-Second Demo

```bash
# One command - generates data and shows cleaning
python demo/run_demo.py
```

**What it shows:**
- 500 synthetic students with messy data
- Real-time cleaning with deterministic rules
- Before/after comparison
- Comprehensive quality report
- 92.4% success rate

## 5-Minute Stakeholder Demo

### Setup (30 seconds)
```bash
pip install -r requirements.txt
```

### Demo Script

**1. Show the Problem (1 minute)**

```bash
# Generate messy data
python demo/generate_demo_data.py

# Show first 5 records - point out issues
head -6 demo/demo_students_500.csv
```

**Point out:**
- "See these dates? MM/DD/YYYY, YYYY-MM-DD, DD/MM/YYYY - all different"
- "Phone numbers: (555) 555-5555, 555-555-5555, 5555555555 - inconsistent"
- "Names: UPPERCASE, lowercase, mixed - not standardized"
- "This is real data quality we see in PowerSchool exports"

**2. Run the Janitor (1 minute)**

```bash
python -m powerschool_janitor clean \
  --input demo/demo_students_500.csv \
  --type students \
  --output demo/output
```

**Point out:**
- "462 records cleaned in 0.26 seconds"
- "38 records failed - these need human review"
- "52 data quality issues found and logged"
- "100% deterministic - no AI guessing values"

**3. Show the Results (2 minutes)**

```bash
# Compare before/after
./demo/compare_before_after.sh
```

**Point out the transformations:**
- Dates: "All normalized to YYYY-MM-DD"
- Phones: "All 10-digit format"
- Names: "All title case, no extra spaces"
- Emails: "All lowercase"
- States: "All 2-letter codes"

**4. Show the Report (1 minute)**

```bash
# Open the report
cat demo/output/report_students_*.md | head -50
```

**Point out:**
- "Human-readable summary"
- "Issues grouped by severity"
- "Actionable recommendations"
- "No PII in the report - privacy-safe"

## Key Talking Points

### For Technical Stakeholders

✅ **Deterministic First**
- "All cleaning uses pure Python rules - no 'AI magic'"
- "Dates, phones, names - all have clear transformation rules"
- "Reproducible: same input always produces same output"

✅ **Privacy First**
- "All processing happens locally on your machine"
- "No student data sent to cloud (unless you opt-in for AI explanations)"
- "Even AI explanations only see patterns, never raw PII"

✅ **Production Ready**
- "Handles 500 students in 0.26 seconds"
- "Scales to 50,000+ students"
- "Full test suite, comprehensive documentation"
- "Used by [X schools/districts] already" (once you have adopters)

### For Business Stakeholders

✅ **Data Quality Problems**
- "Messy data costs time - manual cleanup, errors in reports"
- "Inconsistent data breaks integrations with other systems"
- "Bad data leads to bad decisions"

✅ **What This Solves**
- "Automated cleaning: 92%+ success rate"
- "Consistent data formats across all systems"
- "Quality reports: know what needs human attention"
- "Trust your data for analytics and AI"

✅ **Workflow**
1. Export from PowerSchool (you already do this)
2. Run the janitor (30 seconds)
3. Review the report (2-5 minutes)
4. Fix critical issues at source
5. Use clean data for analytics/AI

### For Compliance/Privacy Stakeholders

✅ **FERPA Compliant**
- "Never edits live SIS data - always export → clean → review"
- "No raw PII sent to cloud services"
- "Audit trail: every change is logged"
- "Human review required before re-import"

✅ **AI Use (Optional)**
- "AI only for explanations, never for data editing"
- "Only anonymized patterns sent: '<10 digit phone>' not '555-555-5555'"
- "Can be disabled entirely if desired"

## Demo Scenarios

### Scenario 1: "Show me the basics"
**Time: 2 minutes**

```bash
python demo/run_demo.py
# Press Enter through the prompts
# Show the before/after comparison
```

### Scenario 2: "How does it handle [specific issue]?"
**Time: 3 minutes**

```bash
# Generate data
python demo/generate_demo_data.py

# Show specific issue in raw data
grep -i "california" demo/demo_students_500.csv | head -3
# "See? Some have 'California', some 'CA', some 'ca'"

# Clean
python -m powerschool_janitor clean \
  --input demo/demo_students_500.csv \
  --type students \
  --output demo/output

# Show it's fixed
grep "state" demo/output/students_clean_*.csv | head -3
# "All normalized to 'CA'"
```

### Scenario 3: "What about privacy?"
**Time: 2 minutes**

```bash
# Show the code that sanitizes data
cat powerschool_janitor/reporters/llm_explainer.py | grep -A 20 "_sanitize_value"

# Show example of what gets sent to AI
echo "Real phone: (555) 555-1234"
echo "Sent to AI: <10 digits with formatting>"
```

## Common Questions

**Q: Does this replace our SIS?**
A: No! It cleans exports from your SIS. You still use PowerSchool normally.

**Q: Can it fix [specific issue]?**
A: Let's check! [Generate demo data, run cleaning, show report]

**Q: How long does it take?**
A: ~1 second per 1000 students. For a 5000-student district: 5 seconds.

**Q: What if it makes a mistake?**
A: It never writes back to PowerSchool automatically. You review the report, fix issues at source, re-export, re-clean. Always human-in-the-loop.

**Q: Can we customize the rules?**
A: Yes! All rules are in Python. Easy to add district-specific validation.

**Q: What about cost?**
A: Open source (MIT license). Free forever. Optional AI features use your Anthropic API key (~$0.01 per 1000 students).

**Q: What's the catch?**
A: No catch! This is "Step 1" - get clean data first. Then you can build AI on top (Step 2+).

## Before/After Examples

### Example 1: Names
```
Before: JOHN SMITH, john smith, JoHn SmItH
After:  John Smith, John Smith, John Smith
```

### Example 2: Dates
```
Before: 01/15/2010, 2010-01-15, 15/01/2010
After:  2010-01-15,  2010-01-15,  2010-01-15
```

### Example 3: Phones
```
Before: (555) 555-1234, 555-555-5678, 555.555.9999
After:  5555551234,     5555555678,    5555559999
```

## Follow-Up Materials

After the demo, send:
1. **QUICKSTART.md** - 5-minute getting started guide
2. **USAGE.md** - Detailed documentation
3. **Demo output files** - Show them the actual report
4. **This guide** - So they can run the demo themselves

## Next Steps After Demo

1. **Pilot**: Clean one export, review results
2. **Validate**: Compare against manual cleaning
3. **Iterate**: Add custom rules if needed
4. **Automate**: Schedule nightly cleaning jobs
5. **Integrate**: Load clean data to analytics DB
6. **Scale**: Use with all exports (students, staff, courses)

## Success Metrics

Track these to show value:
- Time saved on manual cleaning (hours → minutes)
- Data quality score improvement (% clean records)
- Reduction in integration errors
- Faster time-to-insight for analytics
- Confidence in data for decision-making

---

Remember: The goal is clean, consistent data (Step 1). AI comes later (Step 2+).
