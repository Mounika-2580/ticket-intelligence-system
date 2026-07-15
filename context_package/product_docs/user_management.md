# Product Documentation — User Management

Area: User Management | Product: CloudDesk Platform

## Features
- Role-based access control: Owner, Admin, Member, Viewer.
- Invite users by email; bulk invite via CSV.
- Team/group organization and per-group permissions.
- Audit log of user and permission changes (Enterprise plan).

## FAQs
- **How do I add a user?** Settings → Users → Invite → enter email and role.
- **How do I change someone's role?** Settings → Users → click the user → change
  role. Only Owners/Admins can promote to Admin.
- **How do I remove a user?** Settings → Users → Remove; their data is reassigned
  to the account Owner.
- **What is the difference between Admin and Owner?** Owner controls billing and
  can delete the account; Admin manages users and settings but not billing.

## Known Issues
- Bulk CSV invite fails if the file has extra columns; use the provided template.
- A removed user may briefly still appear in cached member lists (up to 60s).

## Error Codes
- **USR-403:** Insufficient permission for this action.
- **USR-409:** User already exists / duplicate invite.
- **USR-422:** Invalid role or malformed invite CSV.
- **USR-500:** User service error — retry; if persistent, escalate.
