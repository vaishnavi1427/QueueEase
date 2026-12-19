
from datetime import datetime, timedelta
from math import ceil

from database import db, Patient, Service, VisitStage


DEFAULT_SERVICES = [
    ("Registration", "Patient registration", 5, 2),
    ("Consultation", "Doctor consultation", 15, 2),
    ("Laboratory", "Laboratory testing", 12, 2),
    ("Pharmacy", "Medicine collection", 7, 2),
    ("Billing", "Billing and payment", 5, 1),
]


def seed_services():
    for name, description, duration, capacity in DEFAULT_SERVICES:
        service = Service.query.filter_by(name=name).first()

        if not service:
            db.session.add(
                Service(
                    name=name,
                    description=description,
                    average_duration=duration,
                    capacity=capacity
                )
            )

    db.session.commit()


def create_patient(name, phone, selected_services):
    patient_count = Patient.query.count() + 1

    patient = Patient(
        patient_code=f"QE{patient_count:04d}",
        name=name.strip(),
        phone=phone.strip()
    )

    db.session.add(patient)
    db.session.flush()

    for index, service_id in enumerate(selected_services, start=1):
        stage = VisitStage(
            patient_id=patient.id,
            service_id=service_id,
            sequence=index
        )
        db.session.add(stage)

    db.session.commit()
    return patient


def get_current_stage(patient):
    for stage in patient.stages:
        if stage.status not in ["Completed", "Skipped"]:
            return stage

    return None


def complete_stage(stage_id):
    stage = db.session.get(VisitStage, stage_id)

    if not stage or stage.status != "In Progress":
        return False

    stage.status = "Completed"
    stage.completed_at = datetime.utcnow()

    patient = stage.patient

    if not get_current_stage(patient):
        patient.status = "Completed"

    db.session.commit()
    return True


def start_stage(stage_id):
    stage = db.session.get(VisitStage, stage_id)

    if not stage or stage.status != "Waiting":
        return False

    previous_stages = [
        item for item in stage.patient.stages
        if item.sequence < stage.sequence
    ]

    if any(item.status != "Completed" for item in previous_stages):
        return False

    stage.status = "In Progress"
    stage.started_at = datetime.utcnow()

    db.session.commit()
    return True


def get_service_queue(service_id):
    return VisitStage.query.filter_by(
        service_id=service_id,
        status="Waiting"
    ).order_by(VisitStage.id.asc()).all()


def detect_bottlenecks():
    results = []

    for service in Service.query.filter_by(active=True).all():
        waiting = VisitStage.query.filter_by(
            service_id=service.id,
            status="Waiting"
        ).count()

        in_progress = VisitStage.query.filter_by(
            service_id=service.id,
            status="In Progress"
        ).count()

        workload = waiting + in_progress
        capacity = max(service.capacity, 1)

        estimated_load = workload * service.average_duration
        load_per_staff = workload / capacity

        if load_per_staff >= 2.5:
            level = "High"
        elif load_per_staff >= 1.5:
            level = "Moderate"
        else:
            level = "Normal"

        results.append({
            "service": service.name,
            "waiting": waiting,
            "in_progress": in_progress,
            "workload": workload,
            "capacity": capacity,
            "load_per_staff": round(load_per_staff, 1),
            "estimated_load": estimated_load,
            "level": level
        })

    return results


def recommend_workload():
    recommendations = []

    for item in detect_bottlenecks():
        workload = item["workload"]
        capacity = item["capacity"]

        if workload == 0:
            continue

        # Aim for approximately two patients per staff member.
        required_staff = ceil(workload / 2)

        if required_staff > capacity:
            additional_staff = required_staff - capacity

            recommendations.append(
                f"{item['service']} needs approximately "
                f"{additional_staff} additional staff member(s). "
                f"Current workload: {workload} patients; "
                f"current staff capacity: {capacity}."
            )

        elif item["level"] == "Moderate":
            recommendations.append(
                f"Monitor {item['service']}. "
                "Its workload is increasing."
            )

    if not recommendations:
        recommendations.append(
            "No additional staff recommended. "
            "Current service workloads are manageable."
        )

    return recommendations


def get_return_time_recommendation(patient):
    stages = patient.stages

    current_index = None

    for index, stage in enumerate(stages):
        if stage.status not in ["Completed", "Skipped"]:
            current_index = index
            break

    if current_index is None:
        return "All clinic services have been completed."

    current_stage = stages[current_index]
    target_stage = current_stage

    estimated_wait = 0

    if current_stage.status == "In Progress":
        # Estimate remaining time in the current service.
        service = current_stage.service

        elapsed = 0

        if current_stage.started_at:
            elapsed = (
                datetime.utcnow() - current_stage.started_at
            ).total_seconds() / 60

        remaining = max(
            0,
            service.average_duration - elapsed
        )

        estimated_wait += remaining

        # Move the estimate to the next service.
        if current_index + 1 >= len(stages):
            return (
                "Final service is currently in progress. "
                "No further service is scheduled."
            )

        target_stage = stages[current_index + 1]

    service = target_stage.service

    # Count other patients currently waiting or being served.
    waiting = VisitStage.query.filter_by(
        service_id=service.id,
        status="Waiting"
    ).count()

    in_progress = VisitStage.query.filter_by(
        service_id=service.id,
        status="In Progress"
    ).count()

    # Exclude this patient's own stage from the queue ahead.
    own_stage_waiting = (
        1 if target_stage.status == "Waiting" else 0
    )

    other_patients = max(
        0,
        waiting + in_progress - own_stage_waiting
    )

    capacity = max(service.capacity, 1)

    queue_wait = (
        ceil(other_patients / capacity)
        * service.average_duration
    )

    estimated_wait += queue_wait

    estimated_wait = max(0, ceil(estimated_wait))

    estimated_time = (
        datetime.now() + timedelta(minutes=estimated_wait)
    )

    return (
        f"Estimated next service: {service.name}. "
        f"Approximate waiting time: {estimated_wait} minutes. "
        f"Estimated time: {estimated_time.strftime('%I:%M %p')}."
    )
