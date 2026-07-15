# Product Documentation — Authentication

Area: Authentication | Product: CloudDesk Platform

## Features
- Email/password login and Single Sign-On (SSO) via SAML and Google Workspace.
- Two-factor authentication (2FA) via authenticator app or SMS.
- Session timeout after 30 minutes of inactivity (configurable by admins).

## FAQs
- **How do I reset my password?** Click "Forgot password" on the login page; a
  secure reset link is emailed and expires in 30 minutes. Support never sees or
  sets your password.
- **How do I enable 2FA?** Settings → Security → Two-Factor Authentication →
  scan the QR code with your authenticator app.
- **Why am I logged out often?** Sessions expire after 30 min idle; an admin can
  extend this in Security settings.

## Known Issues
- SSO login can loop if the browser blocks third-party cookies — enable cookies
  for the CloudDesk domain.
- 2FA SMS codes may be delayed on some carriers; authenticator app is preferred.

## Error Codes
- **AUTH-401:** Invalid credentials — email or password incorrect.
- **AUTH-403:** Account locked after 5 failed attempts; unlocks in 15 minutes.
- **AUTH-419:** Session expired — log in again.
- **AUTH-500:** SSO provider unreachable — retry or use email login.
