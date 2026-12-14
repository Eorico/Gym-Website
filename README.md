# GYM PREDATOR · Pixel Edition

A full-stack Django fitness app with a retro **pixel-art** look. It began in 2024 as my first website
(HTML, CSS, vanilla JS, Bootstrap) and was rebuilt in 2026 with a layered architecture, real accounts
and per-user features.

![Original 2024 version](https://eorico.github.io/PersonalPortFolio/images/GYM.png)

## Features

- **Accounts**: sign up, log in with username *or* email, forgot/reset password by email, change password.
- **Sidebar app shell**: the sidebar header shows the user's pixel avatar and name.
- **Free lessons**: 36 exercises in 6 muscle groups (carried over from the 2024 site, all GIFs pixelated).
  Each user has their own progress, favorites and "add to workout" button.
- **Training plans**: weekly splits (goal, level, length, a focus for each weekday).
- **Workout list**: gym sessions with sets, reps, weight and rest; tick exercises off as you go.
- **Food grams planner**: log foods by grams per meal and day. Macros are calculated against your daily targets.
  It comes with a starter food catalogue, and you can add custom foods.
- **Subscription (mock)**: pick a plan. No payment details are collected and nothing is charged.
- **Pixel avatars**: uploads are converted to 32×32 pixel art. Without an upload, a unique sprite is generated.

## Architecture

The project uses MVT plus a layered backend. Each layer has one job:

| Layer | Where | Responsibility |
|---|---|---|
| **Models** (M) | `*/models.py`, `core/models.py` | Data schema. `TimeStampedModel` / `OwnedModel` base classes |
| **Views** (V) | `*/views.py`, `core/views.py` | Thin class-based views. Generic `Owned{List,Detail,Create,Update,Delete}View` |
| **Templates** (T) | `templates/` | Tailwind pixel UI, shared layouts and components |
| **Repositories** | `*/repositories.py`, `core/repositories` | The only ORM access. `OwnedRepository` scopes every query to its owner |
| **Services** | `*/services.py`, `core/services` | Business rules. `OwnedCrudService` gives every feature CRUD with ownership checks |
| **Utils** | `core/utils` | Pixel-art converter, sprite generator, safe image upload, client IP, dates |
| **Cache** | `core/cache` | `CacheManager` (namespaced keys, per-user invalidation), `RateLimiter`, `LoginAttemptTracker` |
| **Middleware** | `core/middleware` | Security headers/CSP, per-IP rate limiting, no-store for private pages |

How the code applies the principles:

- **OOP / SOLID**: services receive their repositories and cache through the constructor
  (dependency inversion, easy to fake in tests). Generic base views and services are extended rather than
  edited (open/closed). Each class does one thing, e.g. `MacroCalculator` only does macro maths.
- **DRY**: shared base models, `PixelFormMixin` for form styling/sanitising, one `{% field %}` tag,
  and one set of generic CRUD views and services used by every feature.

## Security

- Secrets and `DEBUG` come from environment variables (`.env`). The app refuses to start in production without a secret key.
- Strict **Content-Security-Policy** (no inline scripts or styles), `X-Frame-Options: DENY`,
  `Permissions-Policy`, COOP/CORP, and HSTS plus secure cookies when `DEBUG` is off.
- **Brute-force protection**: login lockout per username+IP, plus per-IP rate limits on login, signup,
  password reset and the contact form.
- **No IDOR**: every per-user query goes through `OwnedRepository`, so another user's ID returns 404.
- CSRF on every form. Logout and deletes are POST-only. `next` redirects are validated.
- Password strength validators, and password reset links expire after 1 hour. The reset page never reveals whether an email exists.
- Uploaded images are verified, size-limited, protected against decompression bombs, and re-encoded
  (which strips metadata and embedded payloads). Filenames are random.
- HTML is stripped from free-text input. Signed-in pages are sent with `Cache-Control: no-store`.
- The old payment form that stored GCash numbers was removed.

## Pixel-art pipeline

Original images live in `assets/source/` (not served). This command:

```bash
python manage.py pixelate_assets          # add --force to rebuild everything
```

shrinks each image onto a coarse grid, reduces it to a **32-colour palette** with no dithering, and scales it back up
with nearest-neighbour into `static/pixel/`. Animated GIF/WebP files keep their frames and timing and share one palette,
so they don't flicker.

## Getting started

Requirements: Python 3.12+ and Node 18+ (Node is only needed to rebuild CSS).

```bash
python -m venv .venv && .venv\Scripts\activate      # Windows (use source .venv/bin/activate elsewhere)
pip install -r requirements.txt
copy .env.example .env                                 # then set DJANGO_SECRET_KEY
python manage.py migrate                               # also seeds the lessons and the food catalogue
python manage.py runserver
```

Frontend (Tailwind CSS v4, self-hosted pixel fonts and icons):

```bash
npm install
npm run build          # copies fonts/icons and builds static/css/app.css
npm run watch:css      # while editing templates
```

Tests:

```bash
python manage.py test
```

In development, password-reset emails are printed to the terminal. Set the SMTP variables in `.env` to send real email.

## Deploying (e.g. Render)

Use `build.sh` as the build command and `gunicorn EoWeb.wsgi:application` (`Procfile`) to start.
Set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, and `TRUST_X_FORWARDED_FOR=True`
when running behind the platform's proxy. User avatars are stored in `media/`. On hosts with ephemeral disks,
use persistent storage for that folder.

## Credits

Pixel fonts: Press Start 2P and VT323 (SIL OFL). Icons: [pixelarticons](https://pixelarticons.com) (MIT).
