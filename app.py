
from datetime import datetime, timedelta, time

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from database import (
    db,
    Patient,
    Service,
    initialize_database
)

from flow_engine import (
    seed_services,
    create_patient,
    start_stage,
    complete_stage,
    detect_bottlenecks,
    recommend_workload,
    get_return_time_recommendation
)

from analytics import get_analytics


app = Flask(__name__)
app.config["SECRET_KEY"] = "queueease-local-development-key"

initialize_database(app)

with app.app_context():
    seed_services()


@app.route("/")
def dashboard():
    today = datetime.today().date()
    tomorrow = today + timedelta(days=1)

    # Show only the latest five patient records.
    patients = Patient.query.order_by(
        Patient.created_at.desc()
    ).limit(5).all()

    # Count every patient registered today.
    today_count = Patient.query.filter(
        Patient.created_at >= datetime.combine(today, time.min),
        Patient.created_at < datetime.combine(tomorrow, time.min)
    ).count()

    services = Service.query.filter_by(active=True).all()

    bottlenecks = detect_bottlenecks()
    recommendations = recommend_workload()

    detected_count = sum(
        1 for item in bottlenecks
        if item["level"] == "High"
    )

    return render_template(
        "dashboard.html",
        patients=patients,
        today_count=today_count,
        services=services,
        bottlenecks=bottlenecks,
        recommendations=recommendations,
        detected_count=detected_count
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    services = Service.query.filter_by(active=True).all()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        selected_services = request.form.getlist("services")

        if not name or not phone or not selected_services:
            flash(
                "Please complete all fields and select at least one service.",
                "error"
            )
            return redirect(url_for("register"))

        try:
            service_ids = [int(value) for value in selected_services]
        except ValueError:
            flash("Invalid service selection.", "error")
            return redirect(url_for("register"))

        valid_ids = {service.id for service in services}

        if (
            len(set(service_ids)) != len(service_ids)
            or not set(service_ids).issubset(valid_ids)
        ):
            flash("Please select valid services.", "error")
            return redirect(url_for("register"))

        # Use the configured clinic workflow order.
        service_order = {
            service.id: index
            for index, service in enumerate(services)
        }

        service_ids.sort(
            key=lambda service_id: service_order[service_id]
        )

        patient = create_patient(name, phone, service_ids)

        flash(
            f"Patient registered successfully. ID: {patient.patient_code}",
            "success"
        )

        return redirect(
            url_for("patient_detail", patient_id=patient.id)
        )

    return render_template("register.html", services=services)


@app.route("/patients")
def patients():
    all_patients = Patient.query.order_by(
        Patient.created_at.desc()
    ).all()

    return render_template(
        "patients.html",
        patients=all_patients
    )


@app.route("/patient/<int:patient_id>")
def patient_detail(patient_id):
    patient = db.get_or_404(Patient, patient_id)

    return_recommendation = get_return_time_recommendation(patient)

    return render_template(
        "patient_detail.html",
        patient=patient,
        return_recommendation=return_recommendation
    )


@app.route("/stage/<int:stage_id>/start", methods=["POST"])
def start_service(stage_id):
    if start_stage(stage_id):
        flash("Service stage started.", "success")
    else:
        flash(
            "This stage cannot be started yet. Check the previous stages.",
            "error"
        )

    return redirect(
        request.referrer or url_for("dashboard")
    )


@app.route("/stage/<int:stage_id>/complete", methods=["POST"])
def finish_service(stage_id):
    if complete_stage(stage_id):
        flash("Service stage completed.", "success")
    else:
        flash("Unable to complete this stage.", "error")

    return redirect(
        request.referrer or url_for("dashboard")
    )


@app.route("/services")
def services():
    all_services = Service.query.filter_by(active=True).all()

    return render_template(
        "services.html",
        services=all_services
    )


@app.route("/analytics")
def analytics():
    data = get_analytics()

    return render_template(
        "analytics.html",
        data=data
    )


if __name__ == "__main__":
    app.run(debug=True)
