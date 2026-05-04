# 🏭 QC_AI_SYSTEM - AI Quality Control Simulation

## 📌 Overview
QC_AI_SYSTEM is a **simulated industrial quality control system** built with **PySide6 (Python)**.  
The system mimics a real factory production line where products are tested using an **AI-based quality checker**, stored in a database, and analyzed through a dashboard.

It follows a clean architecture:
- MVC (Model - View - Controller)
- Service Layer (AI + Statistics)
- Data Access Layer (SQLite)
- Realtime Conveyor Simulation

---

## 🎯 Key Features

### 🏭 Production Line Simulation
- Realtime conveyor system (factory-like workflow)
- Processes products sequentially
- Thread-based execution (non-blocking UI)

### 🤖 AI Quality Checker
- Rule-based AI scoring system
- Product classification:
  - EXCELLENT
  - PASS
  - WARNING
  - FAIL
- Error detection simulation

### 📊 Dashboard System
- Total products
- Pass / Fail statistics
- Error rate percentage
- Realtime updates

### 💾 Database Integration
- SQLite database support
- Store products and test results
- Batch analysis queries

### 📈 Analytics
- Average score
- Max / Min score
- Batch performance analysis

---

## 🧠 System Architecture
