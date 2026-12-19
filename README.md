# QueueEase – Smart Queue Management System

QueueEase is a Flask-based queue management application designed to simplify service workflows by organizing registrations, managing waiting lists, and tracking customer or patient progress.

## Features

- **Patient Registration:** Register individuals and maintain their details.
- **Service Selection:** Organize registrations according to the required service.
- **Queue Management:** Manage waiting lists and queue progression.
- **Status Tracking:** Monitor individual registration and queue statuses.
- **Analytics Dashboard:** View queue-related information and operational insights.

## How It Works

1. Register a patient.
2. Select the required service.
3. Add the registration to the appropriate queue.
4. Track the patient's current status.
5. Review queue information through the analytics dashboard.

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Templating:** Jinja2

## Project Structure

```text
QueueEase/
├── app.py
├── database.py
├── analytics.py
├── flow_engine.py
├── requirements.txt
├── database/
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── register.html
    ├── patients.html
    ├── patient_detail.html
    ├── services.html
    └── analytics.html
```

## Installation and Setup

**1. Clone the repository**

```bash
git clone https://github.com/vaishnavi1427/QueueEase.git
cd QueueEase
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

**3. Activate the environment**

Windows:

```bash
venv\Scripts\activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Run the application**

```bash
python app.py
```

Open the local URL displayed in the terminal in your browser.

## Future Enhancements

- Real-time queue notifications.
- Estimated waiting-time predictions.
- Appointment scheduling.
- Digital display for queue updates.
- Role-based access for staff and administrators.

## Author

**M. Vaishnavi Krishna**

B.Tech – Computer Science and Engineering
