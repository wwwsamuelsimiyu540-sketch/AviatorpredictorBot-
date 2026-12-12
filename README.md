# SAEM TECH MOBILE

This repository now contains the SAEM TECH MOBILE phone repair and servicing application. The former MyHouseManager rental interface has been replaced.

## Web application
- Supabase email/password login and workshop signup
- Workshop-specific customer and repair records
- Repair intake, job number, phone brand/model, issue, status, technician, due date, quoted/final cost and payment tracking
- Technician service notes
- Firmware metadata catalogue with exact model, region, build and SHA-256 fields
- Device manager, file handling and diagnostics setup guidance
- Responsive layout for desktop and Android browsers

## Backend
Supabase project: https://ncovltxmkllzkwcdjnna.supabase.co

New tables: `repair_customers`, `repair_jobs`, `service_logs`, `firmware_catalog`. They have RLS enabled and workshop membership policies. The original rental tables are retained but are no longer used by this application. Never expose a Supabase service-role or secret key in the browser.

The applied database migration is named `saem_tech_mobile_servicing_schema`. Its SQL is stored in `database/saem-tech-mobile-schema.sql`.

## Run locally
```bash
python -m http.server 8000
```
Open http://localhost:8000.

## GitHub Pages
Configure Settings → Pages → Deploy from a branch → `main` → `/(root)`.
Expected URL: https://wwwsamuelsimiyu540-sketch.github.io/Myhousemanager/

Set the Supabase Auth Site URL and redirect URLs to the published GitHub Pages URL.

## Device servicing
Direct USB communication requires the Windows Python desktop companion and Android SDK Platform Tools (ADB/Fastboot). A browser page cannot execute ADB/Fastboot. Download Platform Tools from https://developer.android.com/tools/releases/platform-tools.

## Safety
No FRP/account/screen-lock bypass, no device identity changes. File transfer is limited to files the owner-authorised device exposes. Generic firmware flashing is not provided; future flashing support must be exact-model and manufacturer-specific.
