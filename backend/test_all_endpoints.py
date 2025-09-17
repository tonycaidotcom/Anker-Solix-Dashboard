import json
from datetime import datetime, timedelta
import sys
import requests

BASE_URL = "http://localhost:8001"
DEFAULT_USERNAME = "tonycai"
TIMEOUT = 30


def section(title: str) -> None:
	print("\n" + "=" * 20 + f" {title} " + "=" * 20)


def jprint(label: str, obj, limit: int = 2000) -> None:
	try:
		text = json.dumps(obj, indent=2, default=str)
	except Exception:
		text = str(obj)
	if len(text) > limit:
		text = text[:limit] + "... [truncated]"
	print(f"{label}:\n{text}")


def main(username: str) -> int:
	s = requests.Session()

	# Auth: login
	section("AUTH /api/auth/login")
	r = s.post(f"{BASE_URL}/api/auth/login", json={"username": username}, timeout=TIMEOUT)
	if r.status_code != 200:
		print("Login failed:", r.status_code, r.text)
		return 1
	login = r.json()
	jprint("login", {"user": login.get("user"), "token_start": login.get("access_token", "")[:16] + "..."})
	headers = {"Authorization": f"Bearer {login['access_token']}"}

	# Devices: list
	section("DEVICES GET /api/devices/")
	r = s.get(f"{BASE_URL}/api/devices/", headers=headers, timeout=TIMEOUT)
	devices = r.json() if r.ok else []
	jprint("devices", devices)

	# Devices: details
	for d in devices:
		did = d.get("device_id") or d.get("id")
		if not did:
			continue
		section(f"DEVICE GET /api/devices/{did}")
		r = s.get(f"{BASE_URL}/api/devices/{did}", headers=headers, timeout=TIMEOUT)
		jprint("device_details", r.json())

	# Devices: rediscover
	section("DEVICES POST /api/devices/rediscover")
	r = s.post(f"{BASE_URL}/api/devices/rediscover", headers=headers, timeout=TIMEOUT)
	jprint("rediscover", r.json() if r.ok else {"status": r.status_code, "error": r.text})

	# Energy: realtime (all devices latest per device)
	section("ENERGY GET /api/energy/realtime")
	r = s.get(f"{BASE_URL}/api/energy/realtime", headers=headers, timeout=TIMEOUT)
	jprint("realtime", r.json())

	# Energy: realtime for each known device id (by DB device_id)
	for d in devices:
		did = d.get("id")  # API expects DB id for device_id query? We also try string device_id
		if did:
			section(f"ENERGY GET /api/energy/realtime?device_id={did}")
			r = s.get(f"{BASE_URL}/api/energy/realtime", headers=headers, params={"device_id": did}, timeout=TIMEOUT)
			jprint("realtime_by_db_id", r.json())
		str_id = d.get("device_id")
		if str_id and isinstance(str_id, str):
			# Some endpoints may use DB id; if string fails, this returns same as all-devices or empty
			section(f"ENERGY GET /api/energy/realtime?device_id={str_id} (string)")
			r = s.get(f"{BASE_URL}/api/energy/realtime", headers=headers, params={"device_id": str_id}, timeout=TIMEOUT)
			jprint("realtime_by_string", r.json())

	# Energy: history hour (24h)
	end = datetime.utcnow()
	start = end - timedelta(hours=24)
	section("ENERGY GET /api/energy/history?interval=hour")
	r = s.get(
		f"{BASE_URL}/api/energy/history",
		headers=headers,
		params={"start_date": start.isoformat(), "end_date": end.isoformat(), "interval": "hour"},
		timeout=TIMEOUT,
	)
	jprint("history_hour", r.json())

	# Energy: history day (7d)
	end = datetime.utcnow()
	start = end - timedelta(days=7)
	section("ENERGY GET /api/energy/history?interval=day")
	r = s.get(
		f"{BASE_URL}/api/energy/history",
		headers=headers,
		params={"start_date": start.isoformat(), "end_date": end.isoformat(), "interval": "day"},
		timeout=TIMEOUT,
	)
	jprint("history_day", r.json())

	# Energy: daily (last 30d)
	section("ENERGY GET /api/energy/daily")
	r = s.get(f"{BASE_URL}/api/energy/daily", headers=headers, timeout=TIMEOUT)
	jprint("daily", r.json())

	# Energy: monthly (current year)
	section("ENERGY GET /api/energy/monthly")
	r = s.get(f"{BASE_URL}/api/energy/monthly", headers=headers, timeout=TIMEOUT)
	jprint("monthly", r.json())

	# Energy: sync-now
	section("ENERGY POST /api/energy/sync-now")
	r = s.post(f"{BASE_URL}/api/energy/sync-now", headers=headers, timeout=TIMEOUT)
	jprint("sync_now", r.json() if r.ok else {"status": r.status_code, "error": r.text})

	return 0


if __name__ == "__main__":
	username = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_USERNAME
	sys.exit(main(username))
