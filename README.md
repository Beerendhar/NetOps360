# NetOps360 – Enterprise Network Operations Center Dashboard

NetOps360 is a Python-based Enterprise Network Operations Center (NOC) Dashboard developed using Flask. It helps monitor network devices, check connectivity, track response time and packet loss, and maintain monitoring history through a web-based dashboard.

## Features

- **Network Device Management** – Add, edit, and delete network devices.
- **Connectivity Monitoring** – Check device availability using the Windows ping command.
- **Response Time Monitoring** – Measure network response time in milliseconds.
- **Packet Loss Detection** – Identify packet loss during network monitoring.
- **Device Status Tracking** – Display devices as Online or Offline.
- **Monitoring History** – Store and view previous monitoring results.
- **Automatic Monitoring** – Automatically trigger network monitoring through an API at regular intervals while the dashboard is open.
- **Dashboard Interface** – View device statistics and network monitoring information.
- **Database Integration** – Store device details and monitoring records using SQLite.
- **Automated Testing** – Includes unit tests for monitoring and database operations.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Automatic monitoring |
| SQLite | Database management |
| Git | Version control |
| GitHub | Source code hosting |

## Project Structure

```text
NetOps360/
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── dashboard.js
│
├── templates/
│   ├── dashboard.html
│   ├── edit_device.html
│   └── monitoring_history.html
│
├── tests/
│   ├── __init__.py
│   ├── test_database.py
│   └── test_monitor.py
│
├── app.py
├── database.py
├── monitor.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Beerendhar/NetOps360.git
```

### 2. Navigate to the Project Folder

```bash
cd NetOps360
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

Open the following URL in your browser:

```text
http://127.0.0.1:5000
```

## How It Works

1. Add network devices through the dashboard by entering the device name, IP address, and device type.
2. Click the Monitor Network button to start monitoring.
3. The application checks device connectivity using the ping command.
4. Python processes the ping results and identifies the device status.
5. Response time and packet loss information are collected.
6. Monitoring results are stored in the SQLite database.
7. View current device information on the dashboard and previous results on the Monitoring History page.

## API Endpoint

**Automatic Network Monitoring**

| Property | Details |
|---|---|
| Endpoint | `/api/monitor` |
| Method | POST |
| Purpose | Monitor all registered network devices |

Example PowerShell command:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/monitor" -Method POST
```

## Running Automated Tests

Run the following command from the project root:

```bash
python -m unittest discover -s tests -v
```

The project includes 8 unit tests covering:

- Invalid IP address validation
- Ping timeout handling
- Successful ping monitoring
- Adding devices
- Duplicate IP validation
- Updating devices
- Saving monitoring results
- Deleting devices

**Test Result:** 8 tests passed successfully.

## Future Enhancements

- Email alerts for offline devices.
- Advanced network performance charts.
- Uptime and availability reports.
- Improved real-time dashboard updates.
- Network device performance analytics.

## Developer

**Beerendhar G**

B.E. Computer Science and Engineering

GitHub: [Beerendhar](https://github.com/Beerendhar)

Project Repository: [NetOps360](https://github.com/Beerendhar/NetOps360)

---

*NetOps360 – Simplifying Network Monitoring and Management.*