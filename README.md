# LANDSAFE — Irshalwadi region
Responsive Flask public map and protected controller dashboard.

## Locations
Approximate map-centre markers: Irshalwadi (18.93287,73.23446), Manivali/Chowk Manivali (18.9156,73.2392), Nanivali (18.9231,73.2445), Nadhal (18.9165,73.2264), Chowk (approx. 18.9088,73.2340), Morbe (18.9143,73.2616). Manivali is currently represented by the nearby Chowk Manivali centre. Confirm all exact pin locations before operational use.

**Important:** Seeded connecting lines are illustrative only, not verified roads, route geometry, or navigation instructions. Replace with verified road data before real-world use.

## Local run
Python 3.10+. Run `pip install -r requirements.txt`, set `ADMIN_USER` and `ADMIN_PASSWORD`, then `python app.py`. Public: http://127.0.0.1:5000/ Controller: http://127.0.0.1:5000/login. Local default credentials: controller / ChangeThisPassword123! Change immediately.

## Deployment
Deploy one shared server and one persistent database. `render.yaml` configures Render with a persistent disk (paid hosting feature). Set strong `ADMIN_PASSWORD` and `SECRET_KEY` in host environment settings. Do not commit secrets. Public view polls every 3 seconds. For scale or multiple server instances, use managed PostgreSQL.
