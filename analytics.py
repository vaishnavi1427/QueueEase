
from datetime import datetime
from database import Patient, Service, VisitStage


def get_analytics():
    patients = Patient.query.all()
    services = Service.query.filter_by(active=True).all()

    total_patients = len(patients)
    completed_visits = sum(
        1 for patient in patients if patient.status == "Completed"
    )
    active_visits = total_patients - completed_visits

    service_data = []

    for service in services:
        stages = VisitStage.query.filter_by(
            service_id=service.id
        ).all()

        waiting = sum(1 for stage in stages if stage.status == "Waiting")
        in_progress = sum(
            1 for stage in stages if stage.status == "In Progress"
        )
        completed = sum(
            1 for stage in stages if stage.status == "Completed"
        )

        durations = []

        for stage in stages:
            if stage.started_at and stage.completed_at:
                duration = (
                    stage.completed_at - stage.started_at
                ).total_seconds() / 60
                durations.append(duration)

        average_duration = (
            round(sum(durations) / len(durations), 1)
            if durations else 0
        )

        service_data.append({
            "name": service.name,
            "waiting": waiting,
            "in_progress": in_progress,
            "completed": completed,
            "average_duration": average_duration
        })

    return {
        "total_patients": total_patients,
        "completed_visits": completed_visits,
        "active_visits": active_visits,
        "service_data": service_data
    }
