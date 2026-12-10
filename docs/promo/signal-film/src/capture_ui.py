#!/usr/bin/env python3
"""Capture unmodified MagicNet v1.9.6 WebUI with a browser-only display fixture.

Requires the official release webroot at assets/real-ui/webroot and Playwright.
No Android device, real user data, network test, or privileged command is used.
All native bridge requests stay inside this browser. Unknown requests fail.
The release HTML, JS, CSS and component layouts are not modified.
"""
from __future__ import annotations

import hashlib
import http.server
import json
import re
import shutil
import threading
from functools import partial
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WEBROOT = ROOT / "assets/real-ui/webroot"
COMMIT = "465457bbb72e98abd9f0133beb189efb1d6161b5"
REPO = "LIghtJUNction/magicnet-android"
STAMP = 1796745600  # Fixed fixture timestamp; not a real observation.


def envelope(command, data):
    return json.dumps({"schema": 1, "ok": True, "command": command, "data": data})


def fixture_responses():
    return {
        "--json capabilities": envelope("machine.capabilities", {
            "read_only": True,
            "commands": ["machine.capabilities", "service.status", "sub.inspect", "app.inspect", "hotspot.status", "network.status", "wifi.inspect"],
            "mutation_commands": [], "private_commands": [],
        }),
        "--json service status": envelope("service.status", {
            "core": {"sing_box": {"process_state": "running", "running": True, "pid_summary": "123", "rss_kib": None}},
            "supervisors": {"fswatch": "stopped"},
            "api": {"url": "http://127.0.0.1:9090", "webui": ""},
            "readiness": {"overall": True},
            "transparent": {"configured_mode": "tun", "effective_type": "tun", "effective_mode": "tun", "capability": "not_required", "local_cgroup": "inactive", "shared_tc": "inactive", "shared_interface_count": 0, "transition": "stable", "has_recent_error": False, "dataplane_ready": True},
            "connectivity": {"target": "https://www.google.com/generate_204", "path": "selected_proxy", "mixed_status": "online", "status": "online", "reason": "probe_ok", "warning": False, "consecutive_failures": 0, "last_action": "none", "action_status": "none", "checked_at": STAMP, "next_check_at": STAMP + 60, "latency_ms": 148, "retry_in_seconds": None, "http_status": 204},
        }),
        "app list": "mode=blacklist\nproxy apps:\norg.telegram.messenger\ndirect apps:\ncom.android.chrome\nbypass apps:\ncom.android.settings\n",
        "--json app inspect": envelope("app.inspect", {"packages": [
            {"packageName": "com.android.chrome", "appLabel": "Chrome"},
            {"packageName": "org.mozilla.firefox", "appLabel": "Firefox"},
            {"packageName": "org.telegram.messenger", "appLabel": "Telegram"},
            {"packageName": "com.termux", "appLabel": "Termux"},
            {"packageName": "com.android.settings", "appLabel": "Android Settings"},
        ]}),
        "app recommendations": "com.android.settings\n",
        "--json sub inspect": envelope("sub.inspect", {
            "source": {"mode": "remote_url", "configured_count": 1},
            "update": {"owner": "none", "running": False, "lock_present": False, "transaction_pending": False},
            "last": {"phase": "commit", "result": "success", "attempt_epoch": STAMP, "success_epoch": STAMP, "configured_count": 1, "source_count": 1, "imported_count": 6, "skipped_count": 0, "generation_id": "demo", "has_reason": False},
            "cache": {"entries": 6, "source_entries": 1, "provenance_entries": 1, "identity": "url_sha256_identity"},
            "schedule": {"interval_hours": "off", "enabled": False, "owner": "none", "running": False, "owner_valid": True},
            "refresh": {"event_count": 0, "error_count": 0},
            "configuration": {"sing_box_urls": ["https://example.invalid/demo-subscription"], "user_agent": "", "filters": []},
            "source_usage": [],
        }),
        "--json hotspot status": envelope("hotspot.status", {
            "configured": {"outbound": "direct", "enabled": False, "transparent_mode": "tun"},
            "effective": {"route_state": "disabled", "offload_owned": False, "tun_rule_count": 0},
        }),
        "--json network status": envelope("network.status", {
            "configured": {"ipv6_mode": "prefer_ipv6", "mtu": 1500, "udp_timeout": "5m"},
            "effective": {"ipv6_mode": "prefer_ipv6", "mtu": 1500, "udp_timeout": "5m", "stack": "mixed"},
        }),
        "--json wifi inspect": envelope("wifi.inspect", {
            "policy": {"enabled": False, "mode": "blacklist", "interval_seconds": 5, "supervisor": "stopped"},
            "network": {"connected": False, "matched": False, "desired_mode": "rule", "ssid": "", "bssid": ""},
            "current_mode": "rule", "configuration": {"ssids": [], "bssids": []},
        }),
    }


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def capture_bridge():
    responses = fixture_responses()
    return r"""
    (() => {
      localStorage.setItem('magicnet.webui.theme', 'dark');
      localStorage.setItem('magicnet.webui.locale', 'en');
      localStorage.setItem('magicnet.webui.onboarding.v1', 'dismissed');
      const responses = RESPONSES;
      window.__magicnetCaptureRequests = [];
      window.__magicnetFixtureUnknown = [];
      if (window.ksu) throw new Error('Display fixture will not replace a native bridge.');
      window.ksu = {
        spawn(command, _args, _options, callbackName) {
          const matched = command.match(/^su -M -c '\/data\/adb\/modules\/MagicNet\/cli (.+)'$/);
          const args = matched ? matched[1] : '';
          window.__magicnetCaptureRequests.push(args || command);
          const known = Object.hasOwn(responses, args);
          if (!known) window.__magicnetFixtureUnknown.push(command);
          setTimeout(() => {
            const cb = window[callbackName];
            if (!cb) return;
            const out = known ? responses[args] : JSON.stringify({schema:1,ok:false,command:'machine.error',error:{code:'machine.unsupported_command',message:'Read-only promotional display fixture; request unavailable.'}});
            cb.stdout.emit('data', out);
            cb.emit('exit', known ? 0 : 1);
          }, 5);
        }
      };
    })();
    """.replace("RESPONSES", json.dumps(responses))


def main():
    from playwright.sync_api import sync_playwright
    if not (WEBROOT / "index.html").is_file():
        raise SystemExit("Extract official MagicNet v1.9.6 WebUI to assets/real-ui/webroot first.")
    responses = fixture_responses()
    bridge = r"""
    (() => {
      localStorage.setItem('magicnet.webui.theme', 'dark');
      localStorage.setItem('magicnet.webui.locale', 'en');
      localStorage.setItem('magicnet.webui.onboarding.v1', 'dismissed');
      const responses = RESPONSES;
      window.__magicnetCaptureRequests = [];
      window.__magicnetFixtureUnknown = [];
      if (window.ksu) throw new Error('Display fixture will not replace a native bridge.');
      window.ksu = {
        spawn(command, _args, _options, callbackName) {
          const matched = command.match(/^su -M -c '\/data\/adb\/modules\/MagicNet\/cli (.+)'$/);
          const args = matched ? matched[1] : '';
          window.__magicnetCaptureRequests.push(args || command);
          const known = Object.hasOwn(responses, args);
          if (!known) window.__magicnetFixtureUnknown.push(command);
          setTimeout(() => {
            const cb = window[callbackName];
            if (!cb) return;
            const out = known ? responses[args] : JSON.stringify({schema:1,ok:false,command:'machine.error',error:{code:'machine.unsupported_command',message:'Read-only promotional display fixture; request unavailable.'}});
            cb.stdout.emit('data', out);
            cb.emit('exit', known ? 0 : 1);
          }, 5);
        }
      };
    })();
    """.replace("RESPONSES", json.dumps(responses))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(WEBROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    errors = []
    requests = []
    unknown = []
    try:
        with sync_playwright() as p:
            candidates = [Path(p.chromium.executable_path), *Path("/home/agent/.cache/ms-playwright").glob("chromium-*/chrome-linux*/chrome")]
            executable = next((str(path) for path in candidates if path.is_file()), shutil.which("chromium"))
            browser = p.chromium.launch(headless=True, executable_path=executable, args=["--no-sandbox", "--disable-dev-shm-usage"])
            context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1, color_scheme="dark", locale="en-US")
            context.add_init_script(bridge)
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            url = f"http://127.0.0.1:{server.server_port}/"
            for name, route, selector in [("ui-overview", "#/control", ".mn-control"), ("ui-routing", "#/apps", ".apps-catalog-row")]:
                page.goto(url + route, wait_until="networkidle")
                page.locator(selector).first.wait_for(state="visible")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(450)
                if name == "ui-routing":
                    page.locator(".apps-catalog-row").filter(has_text="Chrome").wait_for()
                requests.extend(page.evaluate("window.__magicnetCaptureRequests"))
                unknown.extend(page.evaluate("window.__magicnetFixtureUnknown"))
                page.screenshot(path=str(ROOT / f"assets/{name}.png"), full_page=False, animations="disabled")
                (ROOT / f"assets/{name}-text.txt").write_text(page.locator("body").inner_text())
                print(name, page.title(), page.locator("body").inner_text()[:900])
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    files = {}
    for rel in ["assets/ui-routing.png", "assets/ui-overview.png", "assets/real-ui/webroot/index.html"]:
        path = ROOT / rel
        files[rel] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size}
    provenance = {
        "product": "MagicNet Android", "release": "v1.9.6", "source_repository": f"https://github.com/{REPO}",
        "source_commit": COMMIT,
        "capture_type": "Screenshots of unmodified official compiled WebUI; browser-only read-only fixture data",
        "display_data": "Synthetic examples only. App names, policy choices, service running state, subscription counts and connectivity fields are fixture data, not a measurement or a real device observation.",
        "layout_modifications": "None", "theme": "dark", "locale": "en", "viewport": {"width": 1440, "height": 900},
        "native_commands_executed": False, "network_tests_executed": False, "real_user_data": False,
        "fixture_protocol_sources": [f"https://github.com/{REPO}/blob/{COMMIT}/webui/{p}" for p in ["e2e/read-only-native-fixture.mjs", "e2e/control-policy.spec.mjs", "machine-fixtures.mjs", "src/composables/parsers.ts", "src/composables/machineStatus.ts"]],
        "requests": requests, "unsupported_requests": unknown, "page_errors": errors, "files": files,
    }
    (ROOT / "assets/ui-provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    if errors or unknown:
        raise SystemExit(json.dumps({"page_errors": errors, "unsupported_requests": unknown}))


if __name__ == "__main__":
    main()
