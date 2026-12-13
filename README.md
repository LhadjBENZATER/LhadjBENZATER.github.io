# Hadj Abdelkader Benzater — research portfolio

Open dist/index.html to review the site locally. GitHub Pages publishes only index.html, style.css, app.js, profile.js and publications.js from dist. Earlier generator files are retained for reference. Do not run generate.py on this version.

## Updating content

- Edit dist/profile.js for the biography, research areas, projects and academic activities. Keep the six interests in icon order.
- Edit dist/publications.js for publications. Keep the two JSON assignments in their existing format, separated by a blank line. Use a bare DOI. A missing citation count is null. A verified zero is 0.
- Keep Scholar and Crossref counts separate. The Scholar total comes from the profile. It can differ from the sum of matched records. The initial figures are from the supplied December 2026 snapshot.

## Weekly refresh

GitHub Actions schedules the default branch on Sundays at 07:00 UTC (08:00 Algiers). Runs can be delayed. Choose Actions, then the refresh workflow and Run workflow for an extra check. On a review branch, manual runs test the data without saving or deploying. On main, a manual or scheduled run saves validated data and publishes. A push to main publishes the committed data without a provider request.

The script reads public ORCID works and checks Crossref DOI records. Only supported works with a matching author are imported. Similar titles are flagged in the log. Crossref updates counts independently. A failed request preserves the corresponding records and dates.

To enable Google Scholar updates, set SERPAPI_KEY under Settings, Secrets and variables, Actions, New repository secret. Never put the value in source files. SerpApi requests use public author ID EIegGugAAAAJ and up to 100 articles per page. Monitor provider quotas. The site retains dated figures when the key is missing. Check Actions for warnings or disabled schedules.

## Checks

Run python test_portfolio.py -v and node --check dist/app.js. Run python refresh_portfolio.py only when you want to refresh the local data. Inspect the diff before committing. The Pages source must be GitHub Actions.
