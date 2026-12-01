from __future__ import annotations

import html
import re
import shutil
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "Documentation_Evidence"
PACKAGE = ROOT / "Submission_Package"
OUT_DOCS = PACKAGE
SCREENSHOTS = EVIDENCE / "screenshots"
DIAGRAMS = EVIDENCE / "diagrams"
PDF_PATH = OUT_DOCS / "Submission_Documentation.pdf"
DOCX_PATH = OUT_DOCS / "Submission_Documentation.docx"
BLUE = "#17324D"
ACCENT = "#2F6F9F"
LIGHT = "#EAF3FB"


def p(text: str) -> dict:
    return {"kind": "p", "text": text}


def h1(text: str) -> dict:
    return {"kind": "h1", "text": text}


def h2(text: str) -> dict:
    return {"kind": "h2", "text": text}


def bullet(text: str) -> dict:
    return {"kind": "bullet", "text": text}


def table(headers: list[str], rows: list[list[str]], widths: list[float] | None = None) -> dict:
    return {"kind": "table", "headers": headers, "rows": rows, "widths": widths}


def code(text: str) -> dict:
    return {"kind": "code", "text": text}


def page() -> dict:
    return {"kind": "page"}


def image(path: str, caption: str, explanation: str, module: str) -> dict:
    return {"kind": "image", "path": str(path), "caption": caption, "explanation": explanation, "module": module}


def build_blocks() -> list[dict]:
    blocks: list[dict] = [
        {"kind": "cover"},
        h1("Introduction"),
        p("Group 7 Event Registration is a Laravel web application for organizing events and recording attendee registrations. Its user interface is branded “Gather events.” Attendees can discover events that are accepting registrations, choose ticket types and optional add-ons, apply discount codes, and view their saved registration and issued ticket. Administrators manage event settings and ticket options, review registrations, search ticket records, manage user accounts, and check in eligible tickets."),
        p("The system brings event details, inventory, registration totals, ticket references, and attendance status into one application backed by a relational database."),
        h1("Problem Statement"),
        p("The implemented workflows address the practical work of publishing events, checking that ticket inventory remains available during registration, keeping attendee selections and totals together, applying limited discount codes consistently, and finding a ticket record at check-in. These are system goals evidenced by the implemented routes, service logic, migrations, and tests; no independent study of an organization’s prior process was included in the project files."),
        h1("Objectives"),
        h2("General objective"),
        p("Provide a web system that lets attendees register for open events and lets administrators manage event options, registration records, tickets, and attendance."),
        h2("Specific objectives"),
        bullet("Support attendee account registration, sign-in, sign-out, and profile updates."),
        bullet("Let attendees browse published events that have available active ticket inventory."),
        bullet("Let administrators create and update events and configure ticket types, add-ons, and discount codes."),
        bullet("Validate attendee details, quantities, inventory, event availability, and discount eligibility."),
        bullet("Calculate order totals and retain registration line-item name and price snapshots."),
        bullet("Issue an individual ticket record for each ticket quantity and let administrators search records and check in eligible tickets."),
        h1("Scope and Limitations"),
        h2("Implemented scope"),
        p("The application includes public welcome and authentication pages; attendee event discovery, dashboard, registration details, and profile; administrator dashboard, event and ticket configuration, add-on and discount configuration, ticketing search, attendance check-in, and user management. Registration creation, discount preview, role checks, ticket issuance, and check-in are implemented in server-side routes and controllers."),
        h2("Limitations and unfinished work found in source"),
        bullet("There is no payment gateway or payment-confirmation workflow. A registration with a positive total is saved as pending_payment and its tickets are pending_payment; a zero-total registration is confirmed."),
        bullet("No QR/barcode scanning workflow, refund process, external event integration, or native mobile application was found."),
        bullet("The committed DatabaseSeeder creates one generic attendee account only. It does not seed administrator accounts, events, tickets, or demo registrations."),
        bullet("The supplied project README contains unresolved merge-conflict markers. Installation guidance in this submission is based on composer.json, .env.example, phpunit.xml, and the Laravel configuration instead."),
        h1("User Roles and Permissions"),
        table(["Role", "Verified access"], [
            ["Attendee", "Register/sign in; browse eligible events; submit a registration; view only their own registration details; update profile."],
            ["Administrator", "Access admin dashboard; manage events, ticket types, add-ons and discounts; search ticketing records; check in eligible tickets; manage users."],
        ], [1.25 * inch, 5.65 * inch]),
        p("Role checks are implemented by User::isAdmin() and the admin middleware. Legacy organizer role values are also treated as administrator by isAdmin(); a migration maps organizer values to admin."),
        h1("Functional Requirements"),
        table(["ID", "Requirement", "Description"], [
            ["FR-01", "Account access", "Register an attendee, sign in/out, and edit profile details."],
            ["FR-02", "Event discovery", "List published future events with an active ticket type and available inventory."],
            ["FR-03", "Event configuration", "Administrators create and update event details, dates, status, and cover image."],
            ["FR-04", "Ticket and add-on configuration", "Administrators define price, capacity, per-order quantity, and active status where supported."],
            ["FR-05", "Discount management", "Administrators create discount codes and activate or deactivate them."],
            ["FR-06", "Registration", "Attendees submit attendee details and ticket/add-on quantities for an open event."],
            ["FR-07", "Pricing and discount", "Preview totals and apply eligible fixed or percentage discounts, minimum orders, and redemption limits."],
            ["FR-08", "Registration records", "Save a reference, total, status, line snapshots, discount redemption, and individual issued tickets."],
            ["FR-09", "Ticketing search", "Administrators search and filter registrations by reference, attendee, event, or status."],
            ["FR-10", "Attendance", "Administrators search tickets and check in a confirmed, valid ticket once."],
            ["FR-11", "User management", "Administrators create, edit, and delete eligible user accounts with role and last-admin safeguards."],
        ], [0.55 * inch, 1.35 * inch, 5.0 * inch]),
        h1("Non-Functional Requirements"),
        table(["Quality", "Implemented evidence and limit"], [
            ["Security", "Laravel authentication, hashed password casting, CSRF-protected form patterns, admin middleware, and owner checks protect key flows. This review is not a penetration test or security certification."],
            ["Usability", "Blade pages provide distinct public, attendee, and admin navigation with event, registration, ticketing, and profile forms. Browser evidence is included below."],
            ["Performance", "No benchmark or load test was present or run; no response-time claim is made."],
            ["Reliability", "Registration and check-in operations use database transactions; registration uses row locks and retries. Behavior still depends on the selected database engine and deployment setup."],
            ["Maintainability", "Laravel routes, controllers, request validation, Eloquent models, migrations, and a RegistrationService separate presentation from key registration calculations."],
            ["Compatibility", "composer.json requires PHP ^8.3 and Laravel ^13.17; installed versions observed were PHP 8.3.30 and Laravel 13.43.0. Browser compatibility was not tested across multiple browsers."],
            ["Data integrity", "Migrations define foreign keys, unique references, quantities, and indexes; service rules enforce inventory and discount constraints. Automated tests cover important rejection paths."],
        ], [1.2 * inch, 5.7 * inch]),
        h1("Application Architecture and Data"),
        p("The web routes delegate to controllers. RegistrationController validates attendee requests and delegates pricing and registration creation to RegistrationService. The service validates selections, calculates integer-cent totals, locks records, saves a registration and item snapshots, updates sold counts, issues ticket rows, and records discount redemptions within a transaction. AdminOperationsController searches tickets and records check-in in a transaction."),
        p("The migration-defined schema has 17 tables: users, events, ticket_types, add_ons, discount_codes, registrations, registration_items, registration_add_ons, issued_tickets, discount_redemptions, password_reset_tokens, sessions, cache, cache_locks, jobs, job_batches, and failed_jobs. The supplied ERD shows keys and nullable relationships. Attendance is stored on issued_tickets through status and checked_in_at; there is no standalone attendance table."),
        bullet("A user can organize many events and make many registrations; an event offers ticket types and add-ons and receives registrations."),
        bullet("A registration contains ticket and add-on line snapshots, may use a discount code, and issues one ticket record per ticket quantity."),
        bullet("Positive-total registration payment is not processed by this system; the record remains pending_payment until an unimplemented payment workflow changes it."),
        h1("UML Diagrams and ERD"),
        p("The two supplied project diagram sources in docs/diagrams are included unchanged in the source package. The illustrations below were rendered from those Mermaid sources for insertion; their classes, entities, attributes, and links were not edited. The class diagram is a simplified application flow map. The ERD is migration-derived and includes Laravel support tables as well as event-registration data."),
        page(),
        image(DIAGRAMS / "class-diagram.png", "Figure 1. Supplied class diagram", "Shows the main application classes, registration service delegation, and core model relationships.", "Diagram"),
        image(DIAGRAMS / "erd.png", "Figure 2. Supplied entity relationship diagram", "Shows migration-defined tables, key fields, foreign-key relationships, and Laravel support tables.", "Diagram"),
        h1("Four OOP Principles in the Source Code"),
        h2("1. Encapsulation"),
        p("Definition: Encapsulation keeps internal state and implementation details behind a smaller public interface."),
        p("Verified implementation: RegistrationService exposes quote() and register() while keeping selection checks, inventory checks, discount validation, and cent conversion private. Its private helpers are not directly callable by controllers."),
        code("File: app/Services/RegistrationService.php\nClass: App\\Services\\RegistrationService\nMethods: public quote(), public register(), private selectedRows(), private assertLimits()\n\npublic function quote(Event $event, array $ticketQuantities, array $addOnQuantities, ?string $code): array\nprivate function selectedRows(Collection $rows, array $quantities, string $label): Collection"),
        h2("2. Inheritance"),
        p("Definition: Inheritance lets a class extend behavior from a parent class."),
        p("Verified implementation: App\\Models\\User extends Laravel's Authenticatable base class. The application uses Laravel's inherited authentication behavior and adds role checks, Eloquent relationships, fillable/hidden attributes, and password/email casts. The application's shared Controller base is empty, so it is not cited as a meaningful shared-behavior example."),
        code("File: app/Models/User.php\nClass: App\\Models\\User\nParent: Illuminate\\Foundation\\Auth\\User as Authenticatable\n\nclass User extends Authenticatable\n{\n    #[Fillable(['name', 'email', 'password', 'role'])]\n    #[Hidden(['password', 'remember_token'])]\n    ...\n}"),
        h2("3. Abstraction"),
        p("Definition: Abstraction gives callers a simple operation while hiding the detailed steps needed to perform it."),
        p("Verified implementation: RegistrationController::store() calls RegistrationService::register() with validated values. The controller does not implement pricing, locking, inventory adjustment, line snapshots, or ticket issuance itself; those details stay in the service."),
        code("File: app/Http/Controllers/RegistrationController.php\nClass and method: RegistrationController::store(StoreRegistrationRequest $request, RegistrationService $service): RedirectResponse\nDelegation: $service->register($request->user(), $event, ...);\nService workflow: app/Services/RegistrationService.php::register()"),
        h2("4. Polymorphism"),
        p("Definition: Polymorphism allows different concrete types to be used through a shared parent type or interface, with each type providing its own behavior."),
        p("Verified implementation: No application-level example with multiple implementations of a shared application interface/parent type or an overridden application method was found in the inspected app/ code. The project does use framework inheritance, but that alone is not evidence of application polymorphism. This principle is therefore recorded as a current implementation gap rather than attributed to an unrelated feature."),
        h1("System Module Screenshots"),
        p("The following are actual full-page screenshots captured from the running application at a 1440-pixel browser width. The pages were reached through the public site and real login form using existing local accounts. No password was captured. The attendee account address supplied in the task had a missing @; the browser session used the corresponding database account visible in existing registration records. No application or database records were changed to prepare these screenshots."),
        page(),
    ]

    screenshot_data = [
        ("public_welcome.png", "Public welcome page", "Introduces event discovery and links to sign in or get started."),
        ("public_login.png", "Public sign-in page", "Lets an existing account sign in; the screenshot contains empty credential fields."),
        ("attendee_dashboard.png", "Attendee dashboard", "Shows the signed-in attendee's recent registration and a route to browse events."),
        ("attendee_event_listing.png", "Attendee event discovery and registration form", "Lists eligible events and presents the ticket/add-on selection and order interface."),
        ("attendee_registration.png", "Attendee registration details", "Shows an existing confirmed registration reference, event, issued ticket status, and total."),
        ("attendee_profile.png", "Attendee profile", "Allows the account holder to edit profile information and password."),
        ("admin_dashboard.png", "Administrator dashboard", "Summarizes event, registration, ticket, and check-in records and recent registrations."),
        ("admin_event_management.png", "Administrator event management", "Lists event status and provides the event creation form."),
        ("admin_ticket_management.png", "Administrator ticket-type management", "Expands the existing event's ticket configuration and shows event ticket setup controls."),
        ("admin_add_on_management.png", "Administrator add-on management", "Shows the add-on configuration area for the selected event."),
        ("admin_discount_management.png", "Administrator discount management", "Shows the discount-code configuration area for the selected event."),
        ("admin_ticketing.png", "Administrator ticketing search", "Lists registration and issued-ticket data with search and status filters."),
        ("admin_attendance_checkin.png", "Administrator attendance check-in", "Lists ticket status and search controls used to find and check in eligible tickets."),
        ("admin_user_management.png", "Administrator user management", "Lists user accounts and provides create/edit/delete actions subject to safeguards."),
        ("admin_user_create.png", "Administrator create-user form", "Lets an administrator provision an attendee or administrator account."),
        ("admin_profile.png", "Administrator profile", "Shows profile and password management for the signed-in administrator."),
    ]
    for filename, title, explanation in screenshot_data:
        blocks.append(image(SCREENSHOTS / filename, title, explanation, "Screenshot"))

    blocks.extend([
        h1("Test Plan"),
        h2("Testing objectives"),
        p("Verify authentication, role separation, event discovery, registration pricing and persistence, inventory and discount rules, user safeguards, ticket issuance, and attendance check-in."),
        h2("Scope and approach"),
        p("Existing Pest unit and feature tests were run with php artisan test --compact. Feature tests use SQLite in memory per phpunit.xml, so the test run does not use or reset the configured local MySQL records. The test suite exercises HTTP responses, redirects, validation errors, database persistence, and model state."),
        h2("Environment and tools"),
        bullet("PHP 8.3.30; Laravel Framework 13.43.0; Pest 4.7.8 with pest-plugin-laravel 4.1.0."),
        bullet("Windows local development environment; test database: SQLite in memory as configured in phpunit.xml."),
        bullet("Browser smoke review: Google Chrome via Playwright against Laravel's local development server at 127.0.0.1:8000."),
        h2("Test cases and observed results"),
        table(["Test ID", "Scenario", "Steps / coverage", "Expected result", "Actual result", "Status"], [
            ["TC-01", "Login and role dashboard", "Authenticate admin and attendee; request dashboard.", "Each role reaches its permitted dashboard.", "Suite assertions passed.", "PASS"],
            ["TC-02", "Access control", "Request admin routes as attendee and private registration as another user.", "Forbidden response; private record stays private.", "Suite assertions passed.", "PASS"],
            ["TC-03", "Public registration role", "Submit signup with a supplied admin role field.", "New public signup remains attendee.", "Suite assertions passed.", "PASS"],
            ["TC-04", "Eligible event discovery", "Create open, draft, closed, and past events; browse events.", "Only eligible published events display.", "Suite assertions passed.", "PASS"],
            ["TC-05", "Ticket/add-on totals", "Register multiple ticket types and an add-on with client price tampering.", "Server prices determine exact total; individual tickets and sold counts persist.", "Suite assertions passed.", "PASS"],
            ["TC-06", "Inventory and quantity limits", "Submit sold-out, inactive, cross-event, and excessive quantities.", "Validation errors; inventory and registrations remain unchanged.", "Suite assertions passed.", "PASS"],
            ["TC-07", "Discount eligibility", "Preview and apply code; try expired and exhausted code.", "Eligible discount calculates correctly; invalid or exhausted code is rejected.", "Suite assertions passed.", "PASS"],
            ["TC-08", "Free registration", "Register a zero-priced ticket.", "Registration is confirmed and ticket is valid.", "Suite assertions passed.", "PASS"],
            ["TC-09", "Admin-to-attendee workflow", "Publish an event, register, inspect ticketing, check in once.", "Records connect across modules; repeat check-in is rejected.", "Suite assertions passed.", "PASS"],
            ["TC-10", "Invalid attendance", "Try check-in for unpaid or cancelled-event ticket.", "Ticket remains unchanged and check-in is rejected.", "Suite assertions passed.", "PASS"],
            ["TC-11", "Profile and authentication support", "Run existing profile, logout, password update/reset/confirmation, and email-verification tests.", "Valid operations succeed; invalid credentials/hashes fail as expected.", "Suite assertions passed.", "PASS"],
            ["TC-12", "Automated suite summary", "Run php artisan test --compact.", "No test failures.", "38 passed; 190 assertions; 0 failures.", "PASS"],
        ], [0.5 * inch, 1.0 * inch, 1.6 * inch, 1.65 * inch, 1.25 * inch, 0.55 * inch]),
        p("The recorded run completed in approximately 9.4 seconds. Raw output is preserved in Documentation_Evidence/test-results/pest-run.txt. The environment did not expose a terminal-window capture facility; no terminal screenshot is claimed or substituted."),
        h1("Installation Instructions"),
        p("Requirements observed in project files: PHP ^8.3 with required Laravel extensions, Composer, Node.js/npm for Vite assets, and a database supported by Laravel. The committed .env.example defaults to SQLite; the current local environment was configured for MySQL. Never copy the local .env or its credentials into a submission."),
        bullet("Clone the repository and open a terminal in its root directory."),
        code("composer install\ncopy .env.example .env"),
        bullet("Choose a local database. For SQLite, create database/database.sqlite and keep DB_CONNECTION=sqlite in .env. For MySQL, create a local development database and set DB_CONNECTION, DB_HOST, DB_PORT, DB_DATABASE, DB_USERNAME, and DB_PASSWORD in the local .env only."),
        code("php artisan key:generate\nphp artisan migrate --seed"),
        bullet("Install JavaScript packages from the lock file and build frontend assets."),
        code("npm ci\nnpm run build"),
        bullet("Start the local server and open the displayed local URL."),
        code("php artisan serve"),
        p("DatabaseSeeder creates a generic Test User attendee, not sample events or an administrator. Administrators can be provisioned through the admin interface after a trusted admin account exists, or via the project's PromoteUserToAdmin command. Do not run destructive reset commands against a database containing records."),
        h1("User Manual"),
        h2("Attendee workflow"),
        bullet("Open the public welcome page and choose Sign In or Get Started."),
        bullet("After signing in, choose Browse Events. Select an event that is open and has available ticket inventory."),
        bullet("Enter attendee details, choose ticket and optional add-on quantities, and apply a discount code if eligible. Review the shown total before submitting."),
        bullet("Use the registration details page to view the reference, status, event, ticket, and total. A positive total is pending payment because payment processing is not implemented."),
        bullet("Use Profile to update account details or password."),
        h2("Administrator workflow"),
        bullet("Sign in with an administrator account. The administrator dashboard summarizes events, registrations, issued tickets, and check-ins."),
        bullet("Open Event Management to create an event and its first ticket type. Expand an event to edit its details and manage ticket types, add-ons, and discount codes."),
        bullet("Open Ticketing to search/filter registration and ticket details."),
        bullet("Open Attendance to find a valid ticket and check it in. The system rejects duplicate check-in, unpaid registrations, and cancelled-event tickets."),
        bullet("Open User Management to create, edit, or delete accounts. The system blocks self-deletion, deleting the last administrator, and deleting accounts with event/registration records."),
        p("The screenshots in the previous section show the corresponding live interfaces."),
        h1("GitHub Repository"),
        p("Verified from the configured Git remote: https://github.com/JoemarDesaca/Group_7_Event_Registration"),
        h1("Individual Contribution Log"),
        p("No verified member names or individual contribution assignments were found in source files. Complete this editable table with group-confirmed information."),
        table(["Group Member", "Assigned Role", "Contributions / Tasks", "Remarks"], [
            ["________________", "________________", "____________________________", "________________"],
            ["________________", "________________", "____________________________", "________________"],
            ["________________", "________________", "____________________________", "________________"],
            ["________________", "________________", "____________________________", "________________"],
        ], [1.35 * inch, 1.15 * inch, 2.55 * inch, 1.3 * inch]),
    ])
    return blocks


def paragraph_text(text: str) -> str:
    return html.escape(text).replace("\n", "<br/>")


def reportlab_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="DocTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=26, leading=32, textColor=colors.HexColor(BLUE), alignment=TA_CENTER, spaceAfter=14))
    styles.add(ParagraphStyle(name="DocSubtitle", parent=styles["Normal"], fontName="Helvetica", fontSize=15, leading=20, textColor=colors.HexColor(ACCENT), alignment=TA_CENTER, spaceAfter=8))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=17, leading=22, textColor=colors.HexColor(BLUE), spaceBefore=13, spaceAfter=8, keepWithNext=True))
    styles.add(ParagraphStyle(name="Subsection", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=colors.HexColor(ACCENT), spaceBefore=8, spaceAfter=4, keepWithNext=True))
    styles.add(ParagraphStyle(name="BodyCustom", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.4, leading=13.3, alignment=TA_LEFT, spaceAfter=7))
    styles.add(ParagraphStyle(name="BulletCustom", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=12.8, leftIndent=16, firstLineIndent=-9, spaceAfter=4))
    styles.add(ParagraphStyle(name="Cell", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.2, leading=9.2, spaceAfter=0))
    styles.add(ParagraphStyle(name="CellHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.3, leading=9.2, textColor=colors.white, spaceAfter=0))
    styles.add(ParagraphStyle(name="CodeCustom", parent=styles["Code"], fontName="Courier", fontSize=7.7, leading=10, backColor=colors.HexColor("#F2F5F8"), borderColor=colors.HexColor("#D7E0E8"), borderWidth=0.5, borderPadding=7, spaceBefore=3, spaceAfter=9))
    styles.add(ParagraphStyle(name="Caption", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=10, leading=13, textColor=colors.HexColor(BLUE), spaceAfter=3))
    return styles


def build_pdf(blocks: list[dict]) -> None:
    styles = reportlab_styles()
    doc = SimpleDocTemplate(str(PDF_PATH), pagesize=A4, rightMargin=0.72 * inch, leftMargin=0.72 * inch, topMargin=0.68 * inch, bottomMargin=0.65 * inch, title="Group 7 Event Registration - Submission Documentation", author="Group 7")
    story = []
    usable_w = A4[0] - 1.44 * inch
    usable_h = A4[1] - 1.45 * inch
    for block in blocks:
        kind = block["kind"]
        if kind == "cover":
            story.extend([Spacer(1, 1.0 * inch), Paragraph("PROJECT SUBMISSION", styles["DocSubtitle"]), Spacer(1, 0.35 * inch), Paragraph("Group 7 Event Registration System", styles["DocTitle"]), Paragraph("Event registration and ticketing application", styles["DocSubtitle"]), Spacer(1, 0.35 * inch), Paragraph("Department of Computing and Information Science", styles["DocSubtitle"]), Spacer(1, 0.45 * inch)])
            cover_rows = [["Group members and assigned roles", ""], ["1. ______________________________", "______________________________"], ["2. ______________________________", "______________________________"], ["3. ______________________________", "______________________________"], ["4. ______________________________", "______________________________"], ["Subject / course", "Object-Oriented Programming"], ["Instructor", "______________________________"], ["Submission date", "December 1, 2026"], ["Institution", "University of Southern Mindanao"]]
            t = Table([[Paragraph(paragraph_text(v), styles["Cell"]) for v in row] for row in cover_rows], colWidths=[2.8 * inch, 3.4 * inch])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(LIGHT)), ("SPAN", (0, 0), (-1, 0)), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B9C8D5")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
            story.append(t)
            story.extend([Spacer(1, 0.35 * inch), Paragraph("Prepared from the project source, existing tests, configured Git remote, and live local application.", styles["BodyCustom"]), PageBreak()])
        elif kind == "h1":
            story.append(Paragraph(paragraph_text(block["text"]), styles["Section"]))
        elif kind == "h2":
            story.append(Paragraph(paragraph_text(block["text"]), styles["Subsection"]))
        elif kind == "p":
            story.append(Paragraph(paragraph_text(block["text"]), styles["BodyCustom"]))
        elif kind == "bullet":
            story.append(Paragraph("• " + paragraph_text(block["text"]), styles["BulletCustom"]))
        elif kind == "code":
            story.append(Paragraph(paragraph_text(block["text"]), styles["CodeCustom"]))
        elif kind == "table":
            data = [[Paragraph(paragraph_text(v), styles["CellHead"]) for v in block["headers"]]]
            data += [[Paragraph(paragraph_text(v), styles["Cell"]) for v in row] for row in block["rows"]]
            widths = block.get("widths") or [usable_w / len(block["headers"])] * len(block["headers"])
            t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(BLUE)), ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B9C8D5")), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F8FA")]), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            story.append(t)
            story.append(Spacer(1, 8))
        elif kind == "page":
            story.append(PageBreak())
        elif kind == "image":
            path = Path(block["path"])
            if not path.exists():
                raise FileNotFoundError(path)
            with PILImage.open(path) as im:
                iw, ih = im.size
            max_w, max_h = usable_w, usable_h - 0.7 * inch
            scale = min(max_w / iw, max_h / ih)
            pic = Image(str(path), width=iw * scale, height=ih * scale)
            story.append(KeepTogether([Paragraph(paragraph_text(block["caption"]), styles["Caption"]), Paragraph(paragraph_text(block["explanation"]), styles["BodyCustom"]), pic]))
            story.append(PageBreak())
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D7E0E8"))
    canvas.line(0.72 * inch, 0.48 * inch, A4[0] - 0.72 * inch, 0.48 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#5B6B79"))
    canvas.drawString(0.72 * inch, 0.3 * inch, "Group 7 Event Registration | Project documentation")
    canvas.drawRightString(A4[0] - 0.72 * inch, 0.3 * inch, f"Page {document.page}")
    canvas.restoreState()


def w_text(text: str, bold: bool = False, color: str | None = None, size: int | None = None) -> str:
    props = ""
    if bold:
        props += "<w:b/>"
    if color:
        props += f'<w:color w:val="{color.lstrip("#")}"/>'
    if size:
        props += f'<w:sz w:val="{size * 2}"/>'
    rpr = f"<w:rPr>{props}</w:rPr>" if props else ""
    return f"<w:r>{rpr}<w:t xml:space=\"preserve\">{escape(text)}</w:t></w:r>"


def w_paragraph(text: str = "", style: str | None = None, bold: bool = False, size: int | None = None, color: str | None = None, page_break: bool = False) -> str:
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    if page_break:
        return "<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>"
    lines = text.split("\n")
    runs = []
    for i, line in enumerate(lines):
        if i:
            runs.append("<w:r><w:br/></w:r>")
        runs.append(w_text(line, bold=bold, color=color, size=size))
    return f"<w:p>{ppr}{''.join(runs)}</w:p>"


def w_table(headers: list[str], rows: list[list[str]]) -> str:
    all_rows = [headers] + rows
    tr_list = []
    for row_index, row in enumerate(all_rows):
        cells = []
        for value in row:
            shade = '<w:shd w:fill="17324D"/>' if row_index == 0 else ""
            run = w_text(value, bold=row_index == 0, color="FFFFFF" if row_index == 0 else None, size=8)
            cells.append(f'<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/>{shade}</w:tcPr>{w_paragraph(value, bold=row_index == 0, color="FFFFFF" if row_index == 0 else None, size=8)}</w:tc>')
        tr_list.append(f"<w:tr>{''.join(cells)}</w:tr>")
    borders = '<w:tblBorders><w:top w:val="single" w:sz="4" w:color="B9C8D5"/><w:left w:val="single" w:sz="4" w:color="B9C8D5"/><w:bottom w:val="single" w:sz="4" w:color="B9C8D5"/><w:right w:val="single" w:sz="4" w:color="B9C8D5"/><w:insideH w:val="single" w:sz="4" w:color="B9C8D5"/><w:insideV w:val="single" w:sz="4" w:color="B9C8D5"/></w:tblBorders>'
    return f"<w:tbl><w:tblPr><w:tblW w:w=\"5000\" w:type=\"pct\"/>{borders}</w:tblPr><w:tblGrid>{''.join('<w:gridCol w:w=\"1500\"/>' for _ in headers)}</w:tblGrid>{''.join(tr_list)}</w:tbl>"


def w_image(path: Path, rel_id: str, image_id: int) -> str:
    with PILImage.open(path) as im:
        iw, ih = im.size
    max_w, max_h = 6.35 * 914400, 8.3 * 914400
    scale = min(max_w / iw, max_h / ih)
    cx, cy = int(iw * scale), int(ih * scale)
    name = escape(path.name)
    return f'''<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{image_id}" name="{name}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="{image_id}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rel_id}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'''


def build_docx(blocks: list[dict]) -> None:
    images: list[Path] = []
    rels: list[str] = []
    body: list[str] = []
    image_index = 0
    for block in blocks:
        kind = block["kind"]
        if kind == "cover":
            body += [w_paragraph("PROJECT SUBMISSION", "Subtitle", bold=True, color=ACCENT, size=15), w_paragraph("Group 7 Event Registration System", "Title", bold=True, color=BLUE, size=25), w_paragraph("Event registration and ticketing application", "Subtitle", color=ACCENT, size=14), w_paragraph("Department of Computing and Information Science", "Subtitle", size=13), w_paragraph("")]
            body.append(w_table(["Group members", "Assigned roles"], [["____________________________", "____________________________"] for _ in range(4)]))
            body.append(w_table(["Submission information", "Value"], [["Subject / course", "Object-Oriented Programming"], ["Instructor", "____________________________"], ["Submission date", "December 1, 2026"], ["Institution", "University of Southern Mindanao"]]))
            body += [w_paragraph("Prepared from the project source, existing tests, configured Git remote, and live local application."), w_paragraph(page_break=True)]
        elif kind == "h1":
            body.append(w_paragraph(block["text"], "Heading1"))
        elif kind == "h2":
            body.append(w_paragraph(block["text"], "Heading2"))
        elif kind == "p":
            body.append(w_paragraph(block["text"], "Normal"))
        elif kind == "bullet":
            body.append(w_paragraph("• " + block["text"], "Normal"))
        elif kind == "code":
            body.append(w_paragraph(block["text"], "Code"))
        elif kind == "table":
            body.append(w_table(block["headers"], block["rows"]))
        elif kind == "page":
            body.append(w_paragraph(page_break=True))
        elif kind == "image":
            body.append(w_paragraph(block["caption"], "Heading2"))
            body.append(w_paragraph(block["explanation"], "Caption"))
            path = Path(block["path"])
            image_index += 1
            rel_id = f"rId{image_index}"
            target = f"media/image{image_index}.png"
            images.append(path)
            rels.append(f'<Relationship Id="{rel_id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{target}"/>')
            body.append(w_image(path, rel_id, image_index))
            body.append(w_paragraph(page_break=True))
    footer_rel = f"rId{image_index + 1}"
    rels.append(f'<Relationship Id="{footer_rel}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>')
    sect = f'<w:sectPr><w:footerReference w:type="default" r:id="{footer_rel}"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="900" w:right="900" w:bottom="900" w:left="900" w:header="400" w:footer="450" w:gutter="0"/></w:sectPr>'
    root = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><w:body>{''.join(body)}{sect}</w:body></w:document>'''
    styles = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="20"/></w:rPr></w:rPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:pPr><w:spacing w:after="120" w:line="280"/></w:pPr></w:style><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:pPr><w:jc w:val="center"/><w:spacing w:after="220"/></w:pPr></w:style><w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:pPr><w:jc w:val="center"/><w:spacing w:after="140"/></w:pPr></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="260" w:after="120"/></w:pPr><w:rPr><w:b/><w:color w:val="17324D"/><w:sz w:val="32"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="180" w:after="80"/></w:pPr><w:rPr><w:b/><w:color w:val="2F6F9F"/><w:sz w:val="24"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="Caption"/><w:pPr><w:jc w:val="center"/></w:pPr><w:rPr><w:color w:val="5B6B79"/><w:sz w:val="18"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/><w:pPr><w:shd w:fill="F2F5F8"/><w:ind w:left="160" w:right="160"/><w:spacing w:before="80" w:after="160"/></w:pPr><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="16"/></w:rPr></w:style></w:styles>'''
    content_types = ['<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>', '<Default Extension="xml" ContentType="application/xml"/>', '<Default Extension="png" ContentType="image/png"/>', '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>', '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>', '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>']
    footer_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:t>Group 7 Event Registration | Page </w:t></w:r><w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p></w:ftr>'''
    root_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'''
    with zipfile.ZipFile(DOCX_PATH, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">{''.join(content_types)}</Types>''')
        archive.writestr("_rels/.rels", root_rels)
        archive.writestr("word/document.xml", root)
        archive.writestr("word/styles.xml", styles)
        archive.writestr("word/footer1.xml", footer_xml)
        archive.writestr("word/_rels/document.xml.rels", f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{''.join(rels)}</Relationships>''')
        for index, path in enumerate(images, start=1):
            archive.write(path, f"word/media/image{index}.png")


def main() -> None:
    OUT_DOCS.mkdir(parents=True, exist_ok=True)
    blocks = build_blocks()
    build_pdf(blocks)
    build_docx(blocks)
    print(f"Created {PDF_PATH} and {DOCX_PATH}")


if __name__ == "__main__":
    main()
