# Module 1

## Learning goals

- Understand what a database does and why local-first storage can suit an IoT device.
- Explore SQLite tables and schemas from the command line, run queries, and save query output.
- Relate telemetry rows, dataset size, and a shop-floor reporting scenario to storage and operating costs.
- Review generated SQL critically and verify its result and edge cases before relying on it.

## Evidence navigation

- [SQLite shell tour](./shell-tour.txt) and [shell power commands](./shell-power.md)
- [Telemetry queries](./queries.sql), [saved query result](./result.json), and [Datasette notes](./datasette.md)
- [LLM-assisted profiling](./llm-profiling.md)
- [Environment check script](../uv-check.py)

The following is the actual output of `.\.venv\Scripts\python.exe uv-check.py` in this repository on 30 November 2026. It records the environment without installing or changing dependencies.

```text
uv-managed Python: D:\OneDrive\Documents\GitHub\databases_portfolio_sanjay\.venv\Scripts\python.exe
python             3.14.8
sqlite (stdlib)    3.53.1
duckdb             1.5.6
datasette          0.65.5
sqlite-utils       4.2.1
pydantic           2.14.0
sqlalchemy         2.1.4
```

## Task Inspirations

- Inspiration 1
HEAD
    I want to learn how to save simple data, like a machine's battery level, directly inside the machine itself instead of sending it to the internet.
- Inspiration 2
    I plan to explore building a local database to log print times, nozzle temperatures, and error codes for a 3D printer, storing the data directly on its control board.

  I want to learn how to save simple data, like a machine's battery level, directly inside the machine itself instead of sending it to the internet.
  
- Inspiration 2
  I plan to explore building a local database to log print times, nozzle temperatures, and error codes for a 3D printer, storing the data directly on its control board.


## Task Personal Profile

My name is Sanjay Pachan Maheshwari and I am an undergraduate student pursuing a Bachelor of Engineering in Mechatronics and Automation at HSBI with foundational programming experience in C and C++. My primary goal for this course is to build a robust, practical skillset: I want to develop a deep understanding of database architecture, master the SQL language, and learn how to independently create and manage databases locally. By focusing on local-first persistence, I aim to bridge my mechatronics background with reliable, offline-capable data storage solutions.

## Task What is IoT

Domains and included areas:
- Industrial IoT (IIoT) & Industry 4.0: Smart manufacturing, CNC and machine tool monitoring, predictive maintenance, and digital twins.
- Smart Home & Building Automation: Environmental sensing, automated lighting, smart HVAC control, and energy management systems.
- Smart Cities & Infrastructure: Intelligent traffic management, smart grids, automated waste collection, and environmental monitoring.
- Healthcare & Medical IoT: Remote patient telemetry, smart medical equipment, and wearable health-tracking devices.

Commonly used (data) protocols:
- MQTT (Message Queuing Telemetry Transport): A lightweight publish-subscribe protocol designed for bandwidth-constrained, high-latency networks and resource-limited edge devices.
- HTTP/HTTPS & REST APIs: Standard web protocols used for device configuration, management dashboards, and cloud integration.
- CoAP (Constrained Application Protocol): A specialized web transfer protocol tailored for constrained nodes and low-power IoT networks.
- Modbus / OPC UA: Industrial communication protocols widely used to interface with PLCs, sensors, and factory automation hardware.

Typical devices (appliance or micro controller):
- Microcontrollers & Single-Board Computers: ESP32, Arduino, Raspberry Pi, and STM32 development boards.
- Industrial Hardware: Programmable Logic Controllers (PLCs), smart industrial sensors, CNC milling machines, and 3D printers.
- Smart Consumer Appliances: Connected thermostats, automated lighting systems, IP security cameras, and wearable fitness trackers.

Challenges:
- Network Reliability: Handling intermittent connectivity, offline periods, and unstable network conditions without losing critical diagnostic data.
- Data Storage & Management: Efficiently storing, querying, and filtering massive streams of high-frequency time-series telemetry data locally on edge devices or in cloud repositories.
- Security & Privacy: Securing resource-constrained nodes against vulnerabilities, unauthorized access, and man-in-the-middle attacks.
- Power & Resource Constraints: Operating under strict CPU, memory, and battery limitations on embedded hardware.

## Reflection 1
[Reflection 1](../Reflections/ref01.md)
