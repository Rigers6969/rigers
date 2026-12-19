"""Flask blueprint for the Autopilot page (autopilot.py)."""
from __future__ import annotations

from flask import Blueprint, jsonify, request, send_file

import autopilot

bp = Blueprint("autopilot_api", __name__)
autopilot.start_scheduler()


@bp.route("/api/autopilot")
def api_autopilot():
    return jsonify(autopilot.status())


@bp.route("/api/autopilot/settings", methods=["POST"])
def api_autopilot_settings():
    try:
        autopilot.save_settings(request.get_json(silent=True) or {})
        return jsonify(autopilot.status())
    except (autopilot.AutopilotError, ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400


@bp.route("/api/autopilot/media-keys", methods=["GET", "POST"])
def api_autopilot_media_keys():
    if request.method == "GET":
        return jsonify(autopilot.media_keys())
    try:
        return jsonify(autopilot.save_media_keys(request.get_json(silent=True) or {}))
    except autopilot.AutopilotError as exc:
        return jsonify({"error": str(exc)}), 400


@bp.route("/api/autopilot/run", methods=["POST"])
def api_autopilot_run():
    data = request.get_json(silent=True) or {}
    only = data.get("channel") or None
    length = data.get("length") if data.get("length") in ("short", "long") else None
    brief = str(data.get("brief") or "")[:3000]
    if brief.strip() and not only:
        return jsonify({"error": "Pick the channel for your video."}), 400
    if not autopilot.run_now(only, length, brief):
        return jsonify({"error": "The Autopilot is already working."}), 409
    return jsonify({"ok": True})


@bp.route("/api/autopilot/connect", methods=["POST"])
def api_autopilot_connect():
    channel = str((request.get_json(silent=True) or {}).get("channel", "")).strip()
    if not channel:
        return jsonify({"error": "Which channel?"}), 400
    try:
        autopilot.connect(channel)  # waits until you finish Google's sign-in in the browser
        return jsonify(autopilot.status())
    except autopilot.AutopilotError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Sign-in failed: {type(exc).__name__}: {exc}"}), 502


@bp.route("/api/autopilot/review")
def api_autopilot_review():
    return jsonify({"review": autopilot.review_list()})


def _download_name(slug: str, ext: str) -> str:
    import re

    title = autopilot.upload_text(slug).get("title") or slug
    return (re.sub(r"[^A-Za-z0-9 ._-]+", "", title).strip()[:80] or slug) + ext


@bp.route("/api/autopilot/review/<slug>/video")
def api_autopilot_review_video(slug):
    path = autopilot.video_file(slug)
    if path is None:
        return jsonify({"error": "Not found."}), 404
    if request.args.get("download"):
        return send_file(path, as_attachment=True, download_name=_download_name(slug, ".mp4"))
    return send_file(path, conditional=True)


@bp.route("/api/autopilot/review/<slug>/thumb/<int:n>")
def api_autopilot_review_thumb(slug, n):
    path = autopilot.thumb_file(slug, n)
    if path is None:
        return jsonify({"error": "Not found."}), 404
    if request.args.get("download"):
        return send_file(path, as_attachment=True, download_name=_download_name(slug, " - thumbnail.jpg"), max_age=0)
    return send_file(path, max_age=0)


@bp.route("/api/autopilot/review/<slug>/upload-text")
def api_autopilot_review_upload_text(slug):
    return jsonify(autopilot.upload_text(slug))


@bp.route("/api/autopilot/review/<slug>", methods=["POST"])
def api_autopilot_review_action(slug):
    data = request.get_json(silent=True) or {}
    try:
        if data.get("action") == "reject":
            autopilot.reject(slug)
            return jsonify({"ok": True})
        if data.get("action") == "uploaded":
            return jsonify(autopilot.mark_uploaded(slug, str(data.get("url") or ""), data.get("title")))
        return jsonify(autopilot.approve(slug, data.get("title"), int(data.get("thumb") or 1)))
    except autopilot.AutopilotError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Upload failed: {type(exc).__name__}: {exc}"}), 502


@bp.route("/api/autopilot/videos")
def api_autopilot_videos():
    return jsonify({"videos": autopilot.all_videos()})


@bp.route("/api/autopilot/videos/<slug>/post", methods=["POST"])
def api_autopilot_video_post(slug):
    try:
        return jsonify(autopilot.post_now(slug))
    except autopilot.AutopilotError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # Google / network
        return jsonify({"error": f"Upload failed: {type(exc).__name__}: {exc}"}), 502


@bp.route("/api/autopilot/videos/<slug>/file")
def api_autopilot_video_download(slug):
    path = autopilot.video_file(slug)
    if path is None:
        return jsonify({"error": "Not found."}), 404
    return send_file(path, as_attachment=request.args.get("download") == "1", download_name=f"{slug}.mp4",
                     conditional=True)


# ---------- channel playbooks (playbook.py): study the reference channels, learn from our own results ----------

@bp.route("/api/playbooks")
def api_playbooks():
    import playbook

    out = []
    for name in playbook.all_channels():
        learned = playbook.load_learned(name)
        out.append({"channel": name, "guide": playbook.guide(name), "lessons": learned.get("lessons", [])[-12:],
                    "measured": learned.get("measured", {}), "last_learned": learned.get("last_learned")})
    return jsonify({"playbooks": out, "job": playbook.status()})


@bp.route("/api/playbooks/<action>", methods=["POST"])
def api_playbooks_action(action):
    import playbook

    channel = str((request.get_json(silent=True) or {}).get("channel") or "").strip()
    if action not in ("study", "learn") or channel not in playbook.all_channels():
        return jsonify({"error": "Pick study or learn and one of: " + ", ".join(playbook.all_channels())}), 400
    if not playbook.start(action, channel):
        return jsonify({"error": "A playbook job is already running."}), 409
    return jsonify(playbook.status())


@bp.route("/api/setup-check")
def api_setup_check():
    """What this PC still needs before the first video (check_setup.py) - never any key itself."""
    import check_setup

    checks = check_setup.checks()
    return jsonify({"checks": checks, "ready": all(c["ok"] or not c["need"] for c in checks)})
