# ApplyTrack — Job Application Tracker

A responsive front-end app for organizing job applications. Built with HTML5, CSS3 and vanilla JavaScript.

## Features
- Create, edit and delete application records
- Track Applied, Assessment, Interview, Offer and Rejected statuses
- Search by company or role; filter by status
- Dashboard summary cards
- Export records to CSV
- Load fictional demo records
- Persist records in browser local storage
- Responsive layout; no account or server needed

## Run locally
No dependencies or build step are required. Open index.html in a modern browser. Alternatively, run a local server from this folder:

    python -m http.server 8000

Then visit http://localhost:8000.

## Data and privacy
Records stay in the current browser's local storage and are not sent to a server. Clearing browser storage removes them. Use Export CSV to keep a backup. Demo records are fictional.

## Structure
    web-job-application-tracker/
    ├── index.html
    ├── styles.css
    ├── app.js
    ├── README.md
    └── .gitignore

## Manual test checklist
- Add a record and verify required-field validation
- Search and filter records
- Edit and delete a record
- Refresh and confirm local data persists
- Load demo records and export CSV
- Check the layout on desktop and mobile

## Limitations and next steps
This is a portfolio learning project, not a multi-user production system. It has no authentication, cloud sync or server-side backup. Future improvements could add a REST API, database, reminders and automated browser tests.

## Commit message
Build responsive job application tracker with local storage and CSV export