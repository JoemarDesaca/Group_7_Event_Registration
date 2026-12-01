# Group 7 Event Registration

Laravel event registration application developed as a University of Southern Mindanao Object-Oriented Programming final project.

## Requirements

- PHP 8.3 or newer within the project's `^8.3` constraint and the Laravel-required PHP extensions.
- Composer.
- Node.js and npm for Vite frontend assets.
- SQLite or a supported MySQL development database.

Installed versions observed while preparing this package: PHP 8.3.30, Laravel 13.43.0, Pest 4.7.8, Node 24.14.0.

## Install

1. Install PHP dependencies:

   ```sh
   composer install
   ```

2. Create a local environment file and application key:

   ```sh
   cp .env.example .env
   php artisan key:generate
   ```

   On Windows PowerShell, use `Copy-Item .env.example .env`. Keep `.env` local and do not share its secrets.

3. Configure a development database. The supplied `.env.example` uses SQLite; create an empty `database/database.sqlite` file if it is not present. For MySQL, create a local database and set its connection values in `.env` only.

4. Apply migrations and the committed seed data:

   ```sh
   php artisan migrate --seed
   ```

   The seeder creates a generic attendee only. It does not create demo events or an admin account. An administrator must be provisioned by a trusted existing administrator or, for a local development install, with `php artisan events:make-admin existing-user@example.test`.

5. Install frontend dependencies and compile assets:

   ```sh
   npm ci
   npm run build
   ```

6. Start the development server:

   ```sh
   php artisan serve
   ```

   Open the local URL printed by Artisan, normally `http://127.0.0.1:8000`.

## Tests

```sh
php artisan test
```

The committed `phpunit.xml` uses an in-memory SQLite test database.

## Main modules

- Public welcome page, attendee registration, and sign-in.
- Attendee event discovery, registration details, and profile.
- Administrator dashboard, event/ticket/add-on/discount management, ticketing search, attendance check-in, and user management.

Positive-total registrations remain pending payment; a payment gateway is not included.
