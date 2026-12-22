
import os
import ipaddress
import sqlite3

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify
)

from database import (
    initialize_database,
    add_device,
    get_all_devices,
    get_device_by_id,
    update_device,
    delete_device,
    save_monitoring_result,
    get_latest_logs
)

from monitor import ping_device


app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "netops360-development-key"
)

# Supported device types
DEVICE_TYPES = ["Router", "Switch", "Server", "Computer"]

# Initialize database
initialize_database()


# ==========================================
# HELPER: VALIDATE DEVICE
# ==========================================

def validate_device(name, ip_address, device_type):

    name = name.strip()
    ip_address = ip_address.strip()
    device_type = device_type.strip()

    if not name or not ip_address or not device_type:
        return None, "Please fill in all fields."

    try:
        ipaddress.ip_address(ip_address)
    except ValueError:
        return None, "Please enter a valid IP address."

    if device_type not in DEVICE_TYPES:
        return None, "Invalid device type."

    return {
        "name": name,
        "ip_address": ip_address,
        "device_type": device_type
    }, None


# ==========================================
# HELPER: MONITOR ALL DEVICES
# ==========================================

def perform_network_monitoring():

    devices = get_all_devices()

    if not devices:
        return {
            "success": False,
            "message": "No devices available for monitoring.",
            "results": []
        }

    results = []

    for device in devices:

        try:
            result = ping_device(device["ip_address"])

            save_monitoring_result(
                device_id=device["id"],
                status=result["status"],
                response_time=result["response_time"],
                packet_loss=result["packet_loss"],
                packets_sent=result["packets_sent"],
                packets_received=result["packets_received"]
            )

            results.append({
                "device": device["name"],
                "ip_address": device["ip_address"],
                "status": result["status"],
                "response_time": result["response_time"],
                "packet_loss": result["packet_loss"]
            })

        except Exception as error:

            app.logger.exception(
                "Monitoring failed for device %s",
                device["id"]
            )

            results.append({
                "device": device["name"],
                "ip_address": device["ip_address"],
                "status": "Error",
                "message": str(error)
            })

    return {
        "success": True,
        "message": "Network monitoring completed.",
        "results": results
    }


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/")
def dashboard():

    devices = get_all_devices()
    logs = get_latest_logs()

    latest_status = {}

    for log in logs:

        device_id = log["device_id"]

        if device_id not in latest_status:
            latest_status[device_id] = log["status"]

    total_devices = len(devices)

    online_devices = sum(
        1 for device in devices
        if latest_status.get(device["id"]) == "Online"
    )

    offline_devices = sum(
        1 for device in devices
        if latest_status.get(device["id"]) == "Offline"
    )

    availability = (
        round((online_devices / total_devices) * 100, 2)
        if total_devices else 0
    )

    return render_template(
        "dashboard.html",
        devices=devices,
        logs=logs,
        total_devices=total_devices,
        online_devices=online_devices,
        offline_devices=offline_devices,
        availability=availability
    )


# ==========================================
# ADD DEVICE
# ==========================================

@app.route("/add-device", methods=["POST"])
def add_new_device():

    device, error = validate_device(
        request.form.get("name", ""),
        request.form.get("ip_address", ""),
        request.form.get("device_type", "")
    )

    if error:
        flash(error, "error")
        return redirect(url_for("dashboard"))

    try:

        add_device(
            device["name"],
            device["ip_address"],
            device["device_type"]
        )

        flash("Device added successfully!", "success")

    except sqlite3.IntegrityError:

        flash("This IP address already exists.", "error")

    except Exception:

        app.logger.exception("Device addition failed")
        flash("Unable to add device.", "error")

    return redirect(url_for("dashboard"))


# ==========================================
# EDIT DEVICE
# ==========================================

@app.route("/edit-device/<int:device_id>", methods=["GET", "POST"])
def edit_device_route(device_id):

    device = get_device_by_id(device_id)

    if device is None:
        flash("Device not found.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        updated_device, error = validate_device(
            request.form.get("name", ""),
            request.form.get("ip_address", ""),
            request.form.get("device_type", "")
        )

        if error:
            flash(error, "error")
            return redirect(
                url_for("edit_device_route", device_id=device_id)
            )

        try:

            updated = update_device(
                device_id,
                updated_device["name"],
                updated_device["ip_address"],
                updated_device["device_type"]
            )

            if updated:
                flash("Device updated successfully!", "success")
            else:
                flash("Device could not be updated.", "error")

            return redirect(url_for("dashboard"))

        except sqlite3.IntegrityError:

            flash("This IP address is already registered.", "error")

        except Exception:

            app.logger.exception("Device update failed")
            flash("Unable to update device.", "error")

    return render_template(
        "edit_device.html",
        device=device,
        device_types=DEVICE_TYPES
    )


# ==========================================
# DELETE DEVICE
# ==========================================

@app.route("/delete-device/<int:device_id>", methods=["POST"])
def delete_device_route(device_id):

    try:

        deleted = delete_device(device_id)

        if deleted:
            flash("Device deleted successfully!", "success")
        else:
            flash("Device not found.", "error")

    except Exception:

        app.logger.exception("Device deletion failed")
        flash("Unable to delete device.", "error")

    return redirect(url_for("dashboard"))


# ==========================================
# MANUAL NETWORK MONITORING
# ==========================================

@app.route("/monitor", methods=["POST"])
def monitor_network():

    result = perform_network_monitoring()

    if result["success"]:
        flash("Network monitoring completed successfully!", "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("dashboard"))


# ==========================================
# AUTOMATIC MONITORING API
# ==========================================

@app.route("/api/monitor", methods=["POST"])
def automatic_monitoring():

    result = perform_network_monitoring()

    if not result["success"]:
        return jsonify(result), 400

    return jsonify(result), 200


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
