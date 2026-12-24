# Aviator Round Tracker
Manual round entry and historical statistics. This does not predict future rounds. No automatic betting or site capture is implemented.

Create the aviator_rounds table by running supabase.sql in the intended Supabase project. Deploy on Render using render.yaml. Set SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY and a long random APP_TOKEN as server environment variables. Never commit secrets. Open the app and enter the token to load or save rounds. Only use over HTTPS in production.
