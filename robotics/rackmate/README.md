# RackMate — Vision-Assisted Robotic IT Hardware Sorting

RackMate is a simulation-first robotics and IT operations project. It models a two-link robotic pick-and-place arm that sorts IT components into category-specific bins and records each item in a lightweight asset inventory.

## Why this is useful in IT

- **Data-centre spare-part logistics:** route RAM, SSDs, CPUs and network cards into labelled storage bins.
- **IT asset management / CMDB intake:** register component labels, serial numbers, condition and lifecycle status.
- **Hardware labs:** maintain an auditable intake and sorting queue for lab components.
- **E-waste triage:** route damaged components to an inspection/recycling category.
- **Automation engineering:** expose robot state and task operations through a REST API that another IT system can call.

## Current implementation

- SQLite-backed asset register and task history.
- Two-link planar arm inverse kinematics with reachability checks.
- Interpolated joint-angle trajectories for pick and place.
- Category-to-bin mapping for RAM, SSD, CPU, network cards, cables and other items.
- Streamlit operator dashboard with intake queue, inventory export, task history, motion display and emergency-stop simulation.
- FastAPI endpoints for inventory, task execution and robot status.
- Optional YOLO adapter for a **custom-trained IT-component detector**. No model weights are bundled; generic pretrained models are not assumed to recognise these component classes reliably.
- Human confirmation is required before a vision detection becomes an inventory item.

## Architecture

    Camera / operator intake
              |
              v
    Optional custom YOLO detector ---> Human confirmation
              |                              |
              +---------------+--------------+
                              v
                       FastAPI / SQLite
                       IT asset inventory
                              |
                        Pick-place planner
                        2-link inverse IK
                              |
                      Simulation controller
                              |
                  Category-specific virtual bins
                              |
                   Task history / CSV export

## Run locally

Python 3.10+ recommended.

    cd robotics/rackmate
    python -m venv .venv

Windows PowerShell:

    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    streamlit run dashboard.py

macOS/Linux:

    source .venv/bin/activate
    pip install -r requirements.txt
    streamlit run dashboard.py

In a second terminal:

    cd robotics/rackmate
    uvicorn api:app --reload

API documentation: http://127.0.0.1:8000/docs

Run tests:

    cd robotics/rackmate
    pytest -q

## API examples

Register a component:

    curl -X POST http://127.0.0.1:8000/assets \
      -H "Content-Type: application/json" \
      -d '{"label":"NVMe SSD 1TB","category":"ssd","serial_number":"DEMO-SSD-001","condition":"working"}'

Simulate pick-and-place:

    curl -X POST http://127.0.0.1:8000/tasks/pick-place \
      -H "Content-Type: application/json" \
      -d '{"asset_id":1}'

## Optional computer vision

Install the optional dependency:

    pip install ultralytics

Train or obtain a model specifically labelled for component classes: ram, ssd, cpu, network_card, cable and other. Set the environment variable RACKMATE_YOLO_MODEL to the model file path.

The dashboard will use the model to propose detections. Operators must confirm labels and categories. Detection confidence is not a guarantee of correctness. A model trained on unrelated generic object classes should not be assumed to recognise PCBs or memory modules.

## Real robotic arm integration — future phase

The current controller is deliberately simulation-only. It does not connect to motors, GPIO, Arduino, ESP32, ROS 2 or MoveIt.

A safe hardware extension should:
1. Select a documented arm and confirm its payload, reach, joint limits and controller interface.
2. Build a ROS 2 hardware interface and URDF model matching the physical arm.
3. Validate motion planning and collision geometry in simulation (for example, ROS 2 + MoveIt 2 + Gazebo).
4. Add calibrated camera-to-robot coordinate transforms and a fixed, guarded work cell.
5. Add physical emergency stop, interlocks, speed/force limits and operator supervision.
6. Test with lightweight dummy objects before handling valuable electronics.
7. Keep a hardware adapter separate from simulation; never send unvalidated trajectories directly to motors.

The virtual emergency stop in this project is a software demonstration, not a safety-rated physical E-stop.

## Safety and limitations

- Simulation only: no physical robot movement is implemented.
- The planar 2-link model is an educational approximation, not a full industrial robot model.
- Pick coordinates and bin locations are illustrative and need calibration for a real cell.
- No collision detection, gripper physics, depth sensing, force feedback or real-time guarantees are implemented.
- Vision requires custom-trained weights and human confirmation.
- The inventory database is local SQLite, not a production CMDB.
- Do not connect this prototype to machinery or use it for safety-critical work without a qualified robotics engineer, risk assessment and validated safety system.

## Technology

Python, Streamlit, FastAPI, SQLite, inverse kinematics, optional Ultralytics YOLO, pytest.

## Portfolio description

**RackMate — Vision-Assisted Robotic IT Hardware Sorting:** Developed a simulation-first robotic pick-and-place workflow for IT component logistics, combining planar-arm inverse kinematics, category-based sorting, SQLite asset tracking, REST APIs, an operator dashboard and an optional custom YOLO vision adapter with human-in-the-loop confirmation.

## License

Add a license before redistributing or using this project commercially.
