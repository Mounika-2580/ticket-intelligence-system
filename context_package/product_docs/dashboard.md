# Product Documentation — Dashboard

Area: Dashboard | Product: CloudDesk Platform

## Features
- Customizable widget dashboard (drag-and-drop tiles).
- Real-time KPIs: open tickets, SLA breaches, active users.
- Light/dark themes; per-user layout saved automatically.

## FAQs
- **Why won't my dashboard load?** Try a hard refresh (Ctrl+F5) and clear cache;
  a slow network can leave widgets stuck on "Loading".
- **How do I add a widget?** Dashboard → Edit → Add Widget → pick a data source.
- **Can I share a dashboard?** Yes — Share → generate a read-only link (respects
  the viewer's permissions).

## Known Issues
- Widgets may show stale numbers for up to 60 seconds due to caching.
- Very large dashboards (>25 widgets) can be slow on older browsers.

## Error Codes
- **DSH-204:** No data for the selected widget/time range.
- **DSH-408:** Widget data request timed out — refresh the tile.
- **DSH-500:** Dashboard service error — reload; if persistent, escalate.
