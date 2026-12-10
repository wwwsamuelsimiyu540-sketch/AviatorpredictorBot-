# MyHouseManager — Rental Management System

A standalone, mobile-friendly rental management application. It is independent of the My School System Manager project and uses its own Supabase project.

## Current MVP
- Supabase email/password sign-up and sign-in
- Separate Developer Portal with platform dashboard and landlord account controls
- Developer-only access provisioned in the database; public sign-up cannot grant developer access
- Developer can suspend/reactivate landlord portfolios
- Suspended portfolios are blocked from rental record changes by database triggers
- Automatic creation of a private rental portfolio when an owner signs up
- Portfolio isolation using Row Level Security (RLS)
- Properties and rental units
- Tenant directory
- Lease register
- Rent payment records
- Expense register
- Maintenance register
- Overview dashboard with portfolio counts and monthly recorded collections/costs
- Add, edit and delete records

## Developer login
The developer role is assigned to the platform operator's existing Supabase Auth account. Sign in through the normal login form using that account's email and password; the app routes authorized developers to the Developer Portal automatically. Do not create a public developer sign-up form or expose service-role credentials in the browser.

The Developer Portal currently provides portfolio counts, a landlord account list, and suspend/reactivate controls. It does not expose tenant or payment records to the developer dashboard.

## Backend
- Supabase URL: `https://ncovltxmkllzkwcdjnna.supabase.co`
- Frontend uses the Supabase publishable key in `index.html`.
- Do not add a Supabase secret or service-role key to this repository.
- Database schema and RLS policies are installed in the linked Supabase project.

## Run locally
Open `index.html` through a local static web server. The app imports Supabase JS from the official package CDN and requires an internet connection for authentication and data.

## Publish with GitHub Pages
1. Open the repository's **Settings → Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select branch `main` and folder `/ (root)`, then save.
4. Wait for the Pages deployment to complete. The expected URL is:
   `https://wwwsamuelsimiyu540-sketch.github.io/Myhousemanager/`

If Pages is configured to deploy from GitHub Actions instead, change it to **Deploy from a branch** for this simple static build.

## Important setup
In Supabase Authentication settings, configure the Site URL and allowed redirect URLs to include the GitHub Pages URL above. Keep email confirmation enabled for production use.

## Next development stages
- Automated rent invoices, balances and arrears
- Printable receipts and statements
- Tenant portal
- Staff invitations and role-based permissions
- Property photos and document storage
- Reports, CSV/Excel import and export
- M-Pesa integration (requires a secure server-side integration and credentials)
- PWA installation and offline shell

This is an initial working foundation, not a claim that every planned feature has been completed or end-to-end tested on the live GitHub Pages URL.
