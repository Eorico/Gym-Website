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
- **Admin dashboard (RBAC)**: admins log in on the same page and land on `/manage/`. They can search and
  filter users, see each account's subscription and activity, change plans and roles, deactivate or
  delete accounts, and send password reset emails. Admins can't lock themselves out, and the
  last active admin can't be removed.
- **Mascot and trainers**: Ico, an original pixel cartoon strongman (skinny upper arms, huge forearms,
  squinting grin) based on trainer Ico's look. He flexes in the hero section, and waves then idles in the
  member and admin sidebars. The trainer portraits (Ico, David, E-bum) come from the same rig with different
  skins, so the site uses no real photos of people.
- **Light theme with motion**: white UI with red/gold pixel accents, scroll-reveal sections,
  bouncy hover states and page-enter transitions. All motion respects `prefers-reduced-motion`.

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
| **Cache** | `core/cache` | `CacheManager` (namespaced keys, per-user invalidation), `RateLimiter`, `LoginAttemptTracker`, `CounterStore` (MongoDB or cache) |
| **Middleware** | `core/middleware` | Security headers/CSP, 2-minute rate limiting on every request, no-store for private pages |

**Database: MongoDB.** Django talks to MongoDB through the official
[`django-mongodb-backend`](https://github.com/mongodb/django-mongodb-backend). Primary keys are ObjectIds,
so URLs use an `<oid:pk>` converter. There is no SQLite anymore.

**RBAC** (`accounts/rbac.py`): each `Profile` has a `role` (`member` or `admin`). Roles map to permissions
(`app.use`, `admin.view`, `users.manage`, ...). Views declare `required_perm`, and `PermissionRequiredMixin`
enforces it: members get 403 in `/manage/`, and admins following a member link are redirected to their own
dashboard. After login, everyone lands on their role's home page.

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
- **Rate limiting on every request, in 2-minute windows**: a global budget per client (`GLOBAL_RATE_LIMIT`,
  default 300 requests / 2 min per signed-in user or IP), plus stricter per-IP limits on login, signup,
  password reset and the contact form. Blocked clients get `429` with `Retry-After`. Counters are atomic
  documents in MongoDB with a TTL index, so the limits hold across all gunicorn workers.
- **Brute-force protection**: login lockout per username+IP for 2 minutes after 5 failures.
- **RBAC** for the admin area. Every admin action is a CSRF-protected POST and is written to the audit log.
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

Requirements: Python 3.12+, **MongoDB 7+** (local server or Atlas) and Node 18+ (Node is only needed to rebuild CSS).

```bash
python -m venv .venv && .venv\Scripts\activate      # Windows (use source .venv/bin/activate elsewhere)
pip install -r requirements.txt
copy .env.example .env                                 # set DJANGO_SECRET_KEY, MONGODB_URI, ADMIN_*
python manage.py migrate                               # creates collections, seeds lessons + foods
python manage.py create_admin                          # admin account from ADMIN_USERNAME / ADMIN_PASSWORD
python manage.py runserver
```

Then log in with the admin account on the normal login page to open the admin dashboard.

Asset commands:

```bash
python manage.py pixelate_assets   # pixelate source images/GIFs into static/pixel/
python manage.py build_mascot      # render the mascot sprite sheets (flex / wave / idle)
```

Frontend (Tailwind CSS v4, self-hosted pixel fonts and icons):

```bash
npm install
npm run build          # copies fonts/icons and builds static/css/app.css
npm run watch:css      # while editing templates
```

Tests (they need a running MongoDB; Django creates and drops a `test_` database):

```bash
python manage.py test
```

In development, password-reset emails are printed to the terminal. Set the SMTP variables in `.env` to send real email.

## Deploying (e.g. Render)

Use `build.sh` as the build command and `gunicorn EoWeb.wsgi:application` (`Procfile`) to start.
Set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `MONGODB_URI` (e.g. a MongoDB
Atlas connection string), `MONGODB_NAME`, and `TRUST_X_FORWARDED_FOR=True` when running behind the platform's proxy. User avatars are stored in `media/`. On hosts with ephemeral disks,
use persistent storage for that folder.

## Credits

Pixel fonts: Press Start 2P and VT323 (SIL OFL). Icons: [pixelarticons](https://pixelarticons.com) (MIT).
