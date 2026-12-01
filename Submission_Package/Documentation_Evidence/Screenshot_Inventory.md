# Screenshot Inventory

All screenshots below were captured from the running Laravel application at `http://127.0.0.1:8000` using Chrome and Playwright with a 1440 × 900 viewport. Full-page screenshots were saved as PNG files. Account passwords were not captured; email fields and user-list email values are blank or masked where they appear.

| Filename | Role / area | What it shows |
|---|---|---|
| `screenshots/public_welcome.png` | Public | Welcome page and event discovery entry points. |
| `screenshots/public_login.png` | Public / authentication | Sign-in form with empty credential fields. |
| `screenshots/attendee_dashboard.png` | Attendee | Recent registration and event browsing link. |
| `screenshots/attendee_event_listing.png` | Attendee | Eligible event, ticket selection, order summary, and attendee form. |
| `screenshots/attendee_registration.png` | Attendee | Existing confirmed registration, reference, ticket status, and total. |
| `screenshots/attendee_profile.png` | Attendee | Profile and password forms; email field blanked for privacy. |
| `screenshots/admin_dashboard.png` | Administrator | Event, registration, ticket, check-in summaries, and recent records. |
| `screenshots/admin_event_management.png` | Administrator | Event list and create-event form. |
| `screenshots/admin_ticket_management.png` | Administrator | Expanded ticket-type configuration for an existing event. |
| `screenshots/admin_add_on_management.png` | Administrator | Add-on configuration area for an existing event. |
| `screenshots/admin_discount_management.png` | Administrator | Discount-code configuration area for an existing event. |
| `screenshots/admin_ticketing.png` | Administrator | Registration/ticket listing and filters; email values masked. |
| `screenshots/admin_attendance_checkin.png` | Administrator | Ticket search, attendance filters, and check-in listing. |
| `screenshots/admin_user_management.png` | Administrator | User list and account actions; email values masked. |
| `screenshots/admin_user_create.png` | Administrator | Account creation form with empty fields. |
| `screenshots/admin_profile.png` | Administrator | Profile and password forms; email field blanked for privacy. |

## Access limitations

- The event-discovery page was reachable and displayed the existing `MINI HACKATON` event with a free `General admission` ticket.
- Add-on and discount management screens show the implemented configuration sections; the current local event has no existing add-on or discount rows.
- Registration success evidence is an existing registration details page. No new registration was submitted during screenshot capture to avoid changing local records.
- No password or email/password pair is included in the screenshots.
