# Event Registration Diagrams

## Start here

The class diagram is a simplified map of the main flow. Read it from top to bottom:

1. A `User` organizes an `Event`.
2. An event offers `TicketType`s and optional `AddOn`s.
3. The attendee submits a `Registration` through `RegistrationController`.
4. `RegistrationService` saves the registration and its items, then issues tickets.
5. An administrator checks in an `IssuedTicket` through `AdminOperationsController`.

The ERD is the detailed database reference. Its first ten tables are the event system; the remaining seven are Laravel support tables. Start with `users`, `events`, and `registrations`, then follow the ticket and add-on rows.

## Files

- `class-diagram.mmd` — simplified main application flow, with key classes and relationships.
- `erd.mmd` — all 17 migration-defined tables and their columns, keys, and relationships.
- SVG exports are not present because Mermaid CLI is not installed. No dependencies were added.

## How the application works

`EventManagementController` creates events and configures ticket types, add-ons, and discount codes. `RegistrationController` lists available events and sends a request to `RegistrationService`. The service checks availability, calculates totals, stores registration line snapshots, issues one ticket per ticket quantity, and records discount redemption. `AdminOperationsController` lists registrations and tickets and records check-in on the issued ticket.

## Reading the diagrams

In the ERD, `PK` is a primary key, `FK` is a database-enforced foreign key, and `UK` is a unique key. A circle means a relationship is optional; a bar means one; a crow's foot means many. For example, one event can have many ticket types. `sessions.user_id` is indexed but is not an FK. The ERD distinguishes enforced foreign keys from Eloquent relationships.

In the class diagram, persisted fields are shown without visibility marks because Eloquent resolves them dynamically instead of declaring PHP properties. Method visibility uses UML notation: `+` public, `-` private, and `#` protected.

## OOP evidence in the code

| Principle | Actual class and method | File | What the code demonstrates |
|---|---|---|---|
| Encapsulation | `RegistrationService`: public `quote()` and `register()`; private calculation and inventory helpers | `app/Services/RegistrationService.php` | Callers use two public operations while selection, validation, pricing, and transaction steps stay private. Models also limit mass assignment and cast stored attributes. |
| Abstraction | `RegistrationService`: `quote()`, `register()` | `app/Services/RegistrationService.php` | Controllers request a quote or registration without implementing the underlying workflow. This is service-level abstraction; there is no application interface. |
| Inheritance | `EventManagementController`, `RegistrationController`, `AdminOperationsController`, and `UserManagementController` extend `Controller` | `app/Http/Controllers/Controller.php` and the named controllers | Application-defined inheritance exists, but the abstract base class is empty, so meaningful shared behavior is not demonstrated. Laravel's `Authenticatable` parent is framework code and is not counted as application-specific evidence. |
| Polymorphism | **Not verified** | — | The inspected application has no application interface or parent type with multiple implementations and no verified overriding/substitutability example. A union type alone is not polymorphism. |

The source supports encapsulation and service-level abstraction. Inheritance is structurally present but shallow. Polymorphism is a gap against the project's stated OOP requirement.

## Database notes

- Framework version: Laravel 13.43.0; required PHP version: `^8.3`.
- Configured database connection: MySQL. The local MySQL server refused connections, so the live schema and applied migrations could not be checked. The ERD therefore reflects migrations only.
- Migrations define nine event-specific tables plus `users` and seven Laravel support tables, for 17 tables. No category, audit-log, standalone attendance, or payment table appears. Attendance is stored on `issued_tickets` using `status` and `checked_in_at`.
- `registration_items.ticket_type_id`, `registration_add_ons.add_on_id`, `discount_codes.event_id`, and `registrations.discount_code_id` are nullable. Catalog line names and prices are retained as snapshots.
- The migration adding `users.role` also adds an index. A separate `add_role_to_users_table` migration is empty.
- `DiscountCode` does not declare inverse `event()` or `registrations()` methods; `DiscountRedemption` declares no relationship methods. The migrations still define the corresponding foreign keys.
- The application marks positive-total registrations `pending_payment` and zero-total registrations `confirmed`; no payment-processing integration was found.

## View or render

Open `.mmd` files in a Mermaid-enabled Markdown viewer or Mermaid Live Editor. The sources were reviewed but not parser-validated because no local Mermaid renderer is installed. If Mermaid CLI is available later, run from this directory:

```sh
mmdc -i class-diagram.mmd -o class-diagram.svg -b white -t base
mmdc -i erd.mmd -o erd.svg -b white -t base
```
