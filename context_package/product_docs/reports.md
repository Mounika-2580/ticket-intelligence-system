# Product Documentation — Reports

Area: Reports | Product: CloudDesk Platform

## Features
- Prebuilt reports: usage, ticket volume, resolution time, satisfaction.
- Custom report builder with filters, grouping, and saved views.
- Export to CSV, XLSX, and PDF; schedule email delivery (daily/weekly/monthly).

## FAQs
- **Why is my report empty?** Check the date range and filters; data older than
  the plan's retention window (Pro: 12 months) is not included.
- **How do I schedule a report?** Reports → open a report → Schedule → set
  frequency and recipients.
- **Can I export to Excel?** Yes — Export → XLSX. Large exports (>100k rows) run
  in the background and are emailed when ready.

## Known Issues
- Scheduled PDF exports can fail silently if a chart uses an unsupported custom
  font; switch to a default font as a workaround.
- Timezone on exported timestamps follows the account default, not the viewer's.

## Error Codes
- **RPT-400:** Invalid filter combination — remove conflicting filters.
- **RPT-413:** Export too large — narrow the range or use background export.
- **RPT-408:** Report generation timed out — retry or reduce the data range.
- **RPT-500:** Reporting service error — retry; if it persists, escalate.
