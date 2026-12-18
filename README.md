# Developer Portfolio

A collection of practical projects across Python, applied machine learning, NLP, Java backend development, LLM engineering and GenAI systems.

## Next-generation LLM & GenAI projects

| Project | Stack | Engineering focus |
|---|---|---|
| [Agentic Research Copilot](next-gen-ai/agentic-research-copilot/) | Python, FastAPI, TF-IDF, optional LLM API | Plan/retrieve/synthesize/critique workflow with evidence trace |
| [ContextVault — MCP Memory Workbench](next-gen-ai/mcp-memory-workbench/) | Python, MCP, SQLite FTS5 | Persistent local memory exposed as MCP tools and resources |
| [LLM Red-Team & Observability Workbench](next-gen-ai/llm-redteam-observability/) | Python, Streamlit, OpenAI-compatible API | Safety/grounding test suites, latency, token/cost metrics, CSV reports |

## Unified multi-model AI application

| Project | Stack | Engineering focus |
|---|---|---|
| [Omni AI Workbench](next-gen-ai/omni-ai-workbench/) | Python, Streamlit, OpenAI-compatible APIs, Ollama | Multi-provider chat, coding/study/research modes, file context and side-by-side model comparison |

## Robotics & IT automation

| Project | Stack | Engineering focus |
|---|---|---|
| [RackMate — Robotic IT Hardware Sorting](robotics/rackmate/) | Python, Streamlit, FastAPI, SQLite, inverse kinematics, optional YOLO | Simulation-first pick-and-place arm, IT asset inventory, category sorting, REST integration and operator-confirmed vision intake |

## Bio-medical AI research blueprints

| Project | Stack / methods | Research focus |
|---|---|---|
| [Diabetic Foot Thermogram Intelligence](bio-medical/diabetic-foot-thermogram-intelligence/) | Python, PyTorch, U-Net++ / SegFormer, ConvNeXt, Siamese fusion, Grad-CAM | Plantar thermal segmentation, bilateral asymmetry analysis, uncertainty and cross-device validation |
| [TB-XVision](bio-medical/tb-xvision/) | Python, PyTorch, DenseNet, ConvNeXt / Swin, multi-task detection, Grad-CAM | TB-related CXR classification, annotated-region localization, calibration and cross-source validation |

Both projects now include PyTorch model architectures, dataset loaders, patient-grouped training scripts, inference utilities, explainability helpers and checkpoint-aware Streamlit research dashboards. They are research implementations, not clinically validated systems; no trained weights or performance claims are included. The thermogram segmentation dataset does not itself provide clinical risk labels, so classification requires a separately approved labelled cohort.

## Individual portfolio projects

| Project | Stack | Focus |
|---|---|---|
| [Smart Expense Tracker](smart-expense-tracker/) | Python, Flask, SQLite | CRUD, validation, reporting |
| [AI Resume Analyzer](ai-resume-analyzer/) | Python, Streamlit, scikit-learn | NLP, TF-IDF matching, keyword gaps |
| [Fraud Detection Lab](fraud-detection-lab/) | Python, pandas, scikit-learn | Imbalanced classification, evaluation |
| [Job Application Tracker API](job-tracker-api/) | Java, Spring Boot, H2 | REST, persistence, CRUD |
| [Secure Task API](secure-task-api/) | Java, Spring Boot | Layered API design |

## Academic project implementations

| Project | Stack | What is implemented |
|---|---|---|
| [Emergency Medical Assistance & Allergy Alert](project-showcases/emergency-medical-assistance-allergy-alert/) | Java, Spring Boot, JavaScript | Simulated alert REST API and illustrative risk calculator |
| [Explainable Ultrasound Image Classification](project-showcases/fetal-neurological-risk-screening/) | Python, TensorFlow/Keras, CNN, Grad-CAM | Image dataset loader, CNN training, inference and explainability utility |
| [Smart Agriculture Assistance Platform — SIH](project-showcases/smart-agriculture-assistance-platform-sih/) | Java, Spring Boot, JavaScript | Soil/weather input API and rule-based crop ranking demo |

## Collaborative projects

| Project | Stack | Details |
|---|---|---|
| [Orchids — Geo-Aware Health Risk Alert](collaborative-projects/orchids-geo-aware-health-risk-alert/) | Next.js, React, TypeScript | Location-aware environmental health dashboard, condition-based alerts, exposure tracking. [Original team repository](https://github.com/Prashiiiii/orchids-geo-aware-health-risk-alert) |

## About
Computer Science undergraduate interested in backend engineering, Python, applied machine learning and AI engineering.

## Attribution, implementation and limitations
The three next-generation AI projects are newly authored portfolio implementations. The research copilot uses local TF-IDF retrieval and optional LLM synthesis; the MCP workbench provides local SQLite memory tools; the evaluation workbench uses transparent lexical checks that are not proof of model safety. Each project documents setup and limitations.

The three academic project folders contain new portfolio implementations based on project summaries, not recovered copies of original team submissions. The emergency and fetal-health projects are educational prototypes, not medical devices or diagnostic systems. The agriculture ranking is a rule-based demonstration, not a validated agronomic recommendation engine. Collaborative work links to its original team repository; individual contributions should be represented accurately.
