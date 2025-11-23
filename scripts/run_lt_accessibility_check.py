import os
import time
import sys
import requests
import base64

# --------------------------------------------------
# Environment Variables
# --------------------------------------------------
USERNAME = os.getenv("LT_USERNAME")
ACCESS_KEY = os.getenv("LT_ACCESS_KEY")
PREFIX = os.getenv("LT_BUILD_PREFIX")

if not USERNAME or not ACCESS_KEY or not PREFIX:
    print("Missing LT_USERNAME, LT_ACCESS_KEY, or LT_BUILD_PREFIX")
    sys.exit(1)

# --------------------------------------------------
# Basic Auth Header
# --------------------------------------------------
token = base64.b64encode(f"{USERNAME}:{ACCESS_KEY}".encode()).decode()
AUTH_HEADER = {"Authorization": f"Basic {token}"}


# --------------------------------------------------
# STEP 1 — FIND BUILD ID
# --------------------------------------------------
def find_build_id():
    try:
        res = requests.get(
            "https://mobile-api.lambdatest.com/mobile-automation/api/v1/builds?limit=10",
            headers=AUTH_HEADER,
        )

        builds = res.json().get("data", [])

        for b in builds:
            name = b.get("name")
            if name and name.startswith(PREFIX):
                print(f"✓ Build matched: {b['build_id']} ({name})")
                return b["build_id"]

        return None

    except Exception as err:
        print("Error fetching build list:", err)
        return None


# --------------------------------------------------
# STEP 2 — POLL UNTIL BUILD IS NOT RUNNING
# --------------------------------------------------
def poll_build_status(build_id):
    print(f"Polling build {build_id} until completion...")

    while True:
        res = requests.get(
            f"https://mobile-api.lambdatest.com/mobile-automation/api/v1/builds/{build_id}",
            headers=AUTH_HEADER,
        )

        status = res.json()["data"]["status_ind"]
        print(f"Build status: {status}")

        if status != "running":
            print("✓ Build completed.")
            return

        time.sleep(5)


# --------------------------------------------------
# STEP 3 — GET ALL SESSIONS FOR THE BUILD
# --------------------------------------------------
def get_sessions(build_id):
    res = requests.get(
        f"https://mobile-api.lambdatest.com/mobile-automation/api/v1/sessions?build_id={build_id}",
        headers=AUTH_HEADER,
    )
    return res.json().get("data", [])


# --------------------------------------------------
# STEP 4 — CHECK ACCESSIBILITY FOR EACH SESSION
# --------------------------------------------------
def check_accessibility_for_session(session_id, session_name):
    scan_id = f"RDAUT_{session_id}"

    url = f"https://api.lambdatest.com/accessibility/api/v1/test-issue/{scan_id}"
    accessibility_url = f"https://accessibility.lambdatest.com/automation/test/{scan_id}"
    automation_url = f"https://appautomation.lambdatest.com/test?testID={session_id}&selectedTab=accessibility"

    max_retries = 12   # 60 seconds total
    interval = 5       # seconds

    for attempt in range(1, max_retries + 1):
        try:
            res = requests.get(url, headers=AUTH_HEADER)
            info = res.json().get("test_info", {})
            total_issues = info.get("total_issues", 0)

            print(f"\n🔎 Session: {session_name} ({session_id})")
            print(f"   • Accessibility issues: {total_issues}")
            print(f"   • Accessibility Report: {accessibility_url}")
            print(f"   • App Automation Dashboard: {automation_url}\n")

            return total_issues

        except Exception:
            if attempt == max_retries:
                print(
                    f"❌ Accessibility report for session {session_id} not available "
                    f"after {max_retries} attempts. Failing PR."
                )
                return float("inf")  # force PR fail

            print(
                f"Accessibility report for session {session_id} not ready "
                f"(attempt {attempt}). Retrying in {interval}s..."
            )
            time.sleep(interval)


# --------------------------------------------------
# MAIN FLOW
# --------------------------------------------------
def main():
    print(f"Searching for build with prefix: {PREFIX}")

    build_id = None

    # Retry build lookup for 50 seconds
    for _ in range(10):
        build_id = find_build_id()
        if build_id:
            break
        print("Build not found yet. Retrying in 5 sec...")
        time.sleep(5)

    if not build_id:
        print("ERROR: No build found matching prefix:", PREFIX)
        sys.exit(1)

    # Wait until build completes
    poll_build_status(build_id)

    # Get sessions
    sessions = get_sessions(build_id)
    print(f"Found {len(sessions)} session(s) under build.")

    issue_found = False

    # Check all sessions
    for s in sessions:
        session_id = s.get("test_id")
        session_name = s.get("name")
        issues = check_accessibility_for_session(session_id, session_name)
        if issues > 0:
            issue_found = True

    # Final result
    if issue_found:
        print("❌ Accessibility violations found. Failing PR.")
        sys.exit(1)
    else:
        print("✓ No accessibility issues found.")
        sys.exit(0)


if __name__ == "__main__":
    main()
