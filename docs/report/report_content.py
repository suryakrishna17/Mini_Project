"""Shared structured content for the BMSCE 23CS5PWMIP Mini Project Report (PDF, DOCX, LaTeX)."""

from __future__ import annotations

PROJECT_TITLE = "Edge-Based Electric Vehicle Battery Monitoring And Anomaly Detection"
TEAM = [
    ("1", "Saachi R Katti", "1BF24CS259"),
    ("2", "Surya Krishna", "1BF24CS307"),
    ("3", "Rohan Raghu Prasad", "1BF24CS255"),
    ("4", "Rudra Singh", "1BF24CS257"),
]
GUIDE_NAME = "Dr. Umadevi V"
GUIDE_DESIG = "Professor, Department of CSE, BMSCE"
HOD_NAME = "Dr. Kavitha Sooda"

ABSTRACT_PARAS = [
    (
        "The rapid global transition toward electric vehicles (EVs) places unprecedented reliability "
        "demands on lithium-ion battery packs, where electrical and thermal faults—such as overvoltage, "
        "deep undervoltage, excessive discharge current, elevated cell temperature, internal short circuits, "
        "and accelerated self-discharge—can degrade capacity or trigger thermal runaway. Conventional "
        "single-threshold battery management checks often fail to capture multivariate correlations or "
        "subtle temporal drift, while purely cloud-dependent monitoring introduces latency and connectivity fragility."
    ),
    (
        "This project presents an Edge-Based Electric Vehicle Battery Monitoring and Anomaly Detection "
        "platform (EV FaultGuard) designed for low-cost embedded edge hardware paired with a full-stack "
        "diagnostic cockpit. On the edge node, an ESP32 microcontroller samples pack voltage and load "
        "current via an INA219 sensor, battery surface temperature via a DS18B20 1-Wire probe, and ambient "
        "temperature and relative humidity via a DHT22 sensor, rendering local status on an ILI9341 TFT "
        "display with buzzer and LED warnings."
    ),
    (
        "To combine edge autonomy with rich fault explainability, a dual-paradigm machine learning pipeline "
        "is trained on a 240-sample reference dataset spanning six operating scenarios (Normal, High Battery "
        "Temperature, Overvoltage, Undervoltage, High Current, and Hot Environment). An unsupervised 5-feature "
        "Isolation Forest (iforest_b, 200 trees) trained exclusively on normal baseline readings achieves "
        "85.0% binary accuracy and 0.9011 F1-score, and is serialized into a zero-dependency C++ header "
        "(esp32_model_data.h) verified for bit-level decision parity with scikit-learn."
    ),
    (
        "On the host FastAPI server and React 19 telemetry cockpit, supervised multi-class classifiers—Random "
        "Forest (100.0% 6-class accuracy) and XGBoost (95.0% 6-class accuracy)—identify specific fault "
        "categories alongside calibrated time-series safety indicators including rolling z-scores, thermal "
        "rise rate (dT/dt), MAD peer-cell outlier persistence, and resting OLS self-discharge slope estimation. "
        "Live ESP32 telemetry captured over Wi-Fi or USB serial—demonstrated using 20 real hardware and log "
        "samples in battery_readings.csv—supports guarded unsupervised retraining to adapt edge baselines "
        "over time. Automated verification across 16 pytest test cases confirms end-to-end correctness across "
        "dataset loading, ML inference, C++ export parity, safety rules, and REST APIs."
    ),
]

CH1_SECTIONS = [
    (
        "1.1 Background",
        [
            (
                "The rapid transition from internal combustion vehicles to electric vehicles (EVs) relies heavily on "
                "lithium-ion battery packs operating safely across diverse thermal and electrical load profiles. "
                "Abnormal events such as overvoltage during charging, deep undervoltage under load, excessive discharge "
                "current, elevated cell temperature, and ambient heat stress accelerate degradation and can initiate "
                "hazardous thermal runaway [1], [8]. While laboratory Battery Management Systems (BMS) monitor basic "
                "limits, low-cost on-vehicle edge systems that combine sensor fusion, machine learning anomaly detection, "
                "and real-time visualization remain limited."
            ),
            (
                "To address this gap, this project implements an edge-to-cloud battery monitoring and fault diagnosis "
                "platform centered on an ESP32 microcontroller and a FastAPI + React web cockpit. An unsupervised "
                "Isolation Forest trained on normal operating baselines executes directly on the ESP32 in C++ without "
                "cloud dependency, while supervised Random Forest and XGBoost classifiers on the host workstation "
                "provide multi-class fault attribution alongside time-series safety heuristics."
            ),
        ],
    ),
    (
        "1.2 Motivation",
        [
            (
                "Early detection of battery faults protects passengers, prevents irreversible pack damage, and reduces "
                "maintenance costs for EV owners and fleet operators. Furthermore, incorporating both battery-internal "
                "measurements (voltage, current, cell surface temperature) and external environmental context (ambient "
                "temperature and relative humidity) enables models to distinguish true internal faults from harsh "
                "operating environments."
            ),
        ],
    ),
    (
        "1.3 Scope of the Project",
        [
            (
                "The scope covers end-to-end telemetry acquisition, dual-paradigm machine learning, embedded C++ export, "
                "and interactive fault visualization: (1) ESP32 hardware firmware interfacing INA219, DS18B20, DHT22, "
                "ILI9341 TFT, buzzer, and status LED, plus a Wokwi virtual simulation; (2) offline training and "
                "comparison of Isolation Forest (3-feature and 5-feature), Random Forest, and XGBoost models on 240 "
                "labeled reference samples; (3) bit-verified C++ header serialization for standalone ESP32 inference; "
                "and (4) Wi-Fi/USB serial telemetry ingestion with guarded unsupervised retraining."
            ),
        ],
    ),
    (
        "1.4 Problem Statement",
        [
            (
                "Conventional low-cost battery monitors rely on static single-variable thresholds that cannot capture "
                "multivariate fault patterns or temporal drift, whereas cloud-only deep learning pipelines require "
                "high bandwidth and fail during connectivity outages. There is a clear need for an interpretable, "
                "edge-capable EV battery monitoring prototype that runs lightweight anomaly detection locally on an "
                "ESP32 while providing multi-class fault diagnosis, time-series safety indicators, and live baseline "
                "retraining on a companion diagnostic dashboard."
            ),
        ],
    ),
    (
        "1.5 SDG Justification",
        [
            (
                "This project aligns directly with United Nations Sustainable Development Goal 7 (SDG 7): Affordable "
                "and Clean Energy — Target 7.3 (Improve energy efficiency). By continuously monitoring lithium-ion "
                "battery health, detecting early electrical/thermal anomalies, and enabling timely intervention before "
                "catastrophic cell failure, the system extends battery pack lifespan, reduces premature lithium-ion "
                "waste, and promotes safer, more reliable adoption of clean electric mobility."
            ),
        ],
    ),
]

LIT_REVIEWS = [
    "[1] Li et al. (2024) proposed an efficient EV battery fault monitoring framework advancing from detection to quantitative severity estimation. Combining correlation-based feature selection, RNN-LSTM-BNN probabilistic thresholds, and DBSCAN unsupervised clustering, they achieved a 42.69% reduction in voltage RMSE and F1-scores exceeding 0.96 across self-discharge and internal short-circuit events.",
    "[2] Li et al. (2025) introduced a feature-engineering-driven multi-scale voltage anomaly detection approach for real-world EV lithium-ion packs. Using dimensionless indicators, Laplacian score selection, and adaptive DBSCAN, the framework reached 96.95% fault detection accuracy with a 3.2% false-positive rate and 97.18% AUC.",
    "[3] Yu et al. (2025) addressed scarce labeled fault data by applying unsupervised learning over time-domain, frequency-domain, and internal-resistance features extracted from real-world EV streams, demonstrating early thermal runaway warning more than seven days ahead of failure.",
    "[4] Sepasiahooyi and Abdollahi (2024) studied battery aging effects on fault diagnosis across cells aged up to seven years, deploying adaptive observers to isolate 0.05 V and 0.1 V voltage-sensor bias faults despite changing capacity and internal resistance.",
    "[5] Sujit et al. (2025) designed an IoT and blockchain-enabled BMS using LightGBM for demand prediction and optimization algorithms for charging control, reporting 96.52% accuracy, 97.93% precision, and 96.11% recall while noting edge compute migration as future work.",
    "[6] Sun et al. (2023) developed a Gated Recurrent Unit Variational Autoencoder (GRU-VAE) over sliding multivariate time-series windows for power battery anomaly detection, achieving 11/11 recall and 11/13 precision on real pack telemetry.",
    "[7] Jia et al. (2025) presented a multidimensional capacity degradation anomaly detection framework using stacking models and mileage-time degradation rates (RoCD) on real-world EV data, achieving a 2.34% capacity prediction error.",
    "[8] Li et al. (2025) published a comprehensive survey of lithium-ion anomaly detection methods across knowledge-based, model-based, statistical, and machine learning paradigms, highlighting cloud-edge collaboration and limited-label learning as key open challenges.",
    "[9] Tang et al. (2025) developed a cloud-based anomaly localization and classification architecture over discharge voltage features validated across 25 real electric vehicles, achieving over 98% detection accuracy across high-, medium-, and low-risk fault tiers.",
    "[10] Zhao et al. (2024) combined CNN-GRU hybrid neural networks with multi-threshold residuals for electric scooter batteries, issuing overvoltage warnings 630 seconds and undervoltage warnings 860 seconds earlier than conventional BMS alarms.",
    "[11] Nisha et al. (2025) demonstrated a TinyML neural health monitor exported as a C header to an ESP32 coupled with INA219 and DS18B20 sensors, achieving 0.0854 MAE within a compact 17.7 KB footprint (31% flash, 10% SRAM).",
    "[12] Crocioni et al. (2020) benchmarked quantized CNN, LSTM, and GRU architectures on STM32 microcontrollers for State-of-Health estimation, showing that 8-bit quantization halves memory and weight footprints with minimal RMSE degradation.",
    "[13] Weng et al. (2024) applied temporal convolutional networks (TCN) with 8-bit quantization on Arduino Nano 33 BLE Sense devices, compressing model memory by 21x to 39x and achieving approximately 5 ms on-device inference latency.",
    "[14] Gozuoglu and Elhattab (2026) introduced a multi-tier edge computing pipeline where an ESP32 senses voltage, current, and temperature using lightweight TinyML trees alongside rule-based causal reasoning, cutting inference latency to 0.2 s versus 0.8–1.2 s for cloud round-trips while achieving 94.8% accuracy.",
    "[15] Avinash and Rammohan (2024) proposed Level-Shift Anomaly Detection validated against MATLAB/Simulink and live temperature sensors, demonstrating superior internal short-circuit threshold sensitivity compared to Elliptical Envelope and baseline Isolation Forest.",
    "[16] Liao et al. (2025) introduced SL-DSVDD, a scale-learning deep support vector data description network for EV anomaly detection, achieving 0.997–1.000 AUC and outperforming DevNet by 0.0863 AUC.",
]

SW_TABLE = [
    ["Layer", "Technology / Package", "Purpose"],
    ["Runtime & Language", "Python 3.14, Node.js v22", "Backend ML/API execution and frontend build tooling"],
    ["Backend Framework", "FastAPI, Uvicorn, Pydantic", "REST inference API, Wi-Fi CSV ingestion, SPA serving"],
    ["ML & Data Processing", "scikit-learn 1.9, XGBoost 3.3, Pandas, NumPy, Joblib", "Isolation Forest, Random Forest, XGBoost, stdlib XLSX fallback"],
    ["Frontend Cockpit", "React 19, Vite 6, Tailwind CSS 4, Lucide Icons", "OLED-dark dashboard, Virtual TFT, SVG trend charts, Model Arena"],
    ["Embedded & Sim", "Arduino IDE / ESP32 Core, Wokwi Simulator", "On-device C++ inference and virtual potentiometer demo"],
    ["Verification", "Pytest 9.1, FastAPI TestClient", "Automated unit, parity, safety, and integration tests"],
]

HW_TABLE = [
    ["Component", "Interface / GPIO Pins", "Functional Role"],
    ["ESP32 DevKit v1", "Wi-Fi STA, USB UART (115200 baud)", "200-tree Isolation Forest edge inference & HTTP/Serial telemetry"],
    ["INA219 Sensor", "I2C (SDA: GPIO 21, SCL: GPIO 22)", "Measures 2S pack bus voltage (divided by 2) and load current"],
    ["DS18B20 Probe", "1-Wire (GPIO 4, 4.7 kΩ pull-up)", "Battery cell surface temperature monitoring (°C)"],
    ["DHT22 Sensor", "Digital (GPIO 13, 10 kΩ pull-up)", "Ambient temperature (°C) and relative humidity (%)"],
    ["ILI9341 TFT Display", "SPI (SCK 18, MISO 19, MOSI 23, CS 5, DC 15, RST 2)", "Local dashboard displaying pack/cell voltage, current, temps, status"],
    ["Buzzer & Status LED", "GPIO 27 (PWM tone), GPIO 32 (LED)", "1 Hz (700 Hz) slow alert & 4 Hz (2400 Hz) fast emergency alert"],
]

RESULTS_TABLE = [
    ["Model", "Paradigm", "Features", "Binary Acc", "Binary F1", "6-Class Acc"],
    ["iforest_a", "Unsupervised", "V, I, T_bat", "80.0%", "0.8636", "—"],
    ["iforest_b (ESP32)", "Unsupervised", "V, I, T_bat, T_amb, RH", "85.0%", "0.9011", "—"],
    ["rf_classifier", "Supervised", "V, I, T_bat, T_amb", "100.0%", "1.0000", "100.0%"],
    ["xgb_classifier", "Supervised", "V, I, T_bat, T_amb", "100.0%", "1.0000", "95.0%"],
]

BIBLIOGRAPHY = [
    '[1] J. Li, Y. Che, K. Zhang, H. Liu, Y. Zhuang, C. Liu, and X. Hu, "Efficient battery fault monitoring in electric vehicles: Advancing from detection to quantification," Energy, vol. 313, p. 134150, 2024.',
    '[2] S. Li, C. Zhang, J. Du, L. Zhang, and Y. Jiang, "Feature engineering-driven multi-scale voltage anomaly detection for Lithium-ion batteries in real-world electric vehicles," Applied Energy, vol. 377, Part C, p. 124634, 2025.',
    '[3] Q. Yu, Y. Yang, A. Tang, Z. Wu, Y. Xu, W. Shen, and F. Zhou, "Unsupervised learning for lithium-ion batteries fault diagnosis and thermal runaway early warning in real-world electric vehicles," Journal of Energy Storage, vol. 109, p. 115194, 2025.',
    '[4] S. Sepasiahooyi and F. Abdollahi, "Fault detection of new and aged lithium-ion battery cells in electric vehicles," Green Energy and Intelligent Transportation, vol. 3, no. 3, p. 100165, 2024.',
    '[5] K. Sujit, K. C. Ramaswamy, S. R. Mathiyalagan, J. Giri, and M. Kanan, "An efficient battery management system for electric vehicles using IoT & Blockchain," Results in Engineering, vol. 27, p. 106284, 2025.',
    '[6] C. Sun, Z. He, H. Lin, L. Cai, H. Cai, and M. Gao, "Anomaly detection of power battery pack using gated recurrent units based variational autoencoder," Applied Soft Computing, vol. 132, p. 109903, 2023.',
    '[7] Z. Jia, Z. Wang, Z. Sun, X. Chen, P. Liu, F. Sun, C. Zhong, and F. Ruzzenenti, "A multidimensional anomaly detection framework for battery capacity degradation in electric vehicles using real-world data," Energy, vol. 335, p. 138240, 2025.',
    '[8] X. Li, Q. Wang, C. Xu, Y. Wu, and L. Li, "Survey of Lithium-Ion Battery Anomaly Detection Methods in Electric Vehicles," IEEE Transactions on Transportation Electrification, vol. 11, no. 1, pp. 4189–4201, Feb. 2025.',
    '[9] A. Tang, Z. Wu, Y. Xu, K. Liu, and Q. Yu, "Cloud-Based Li-ion Battery Anomaly Detection, Localization and Classification," IEEE Transactions on Industrial Informatics, vol. 21, no. 3, pp. 2650–2658, 2025.',
    '[10] H. Zhao, Z. Zhao, X. Shu, J. Shen, Y. Liu, Y. Zhang, Z. Chen, and Y. Liu, "Voltage Fault Diagnosis and Prognostic of Lithium-Ion Batteries in Electric Scooters Based on Hybrid Neural Network and Multiple Thresholds," Journal of Power Sources, vol. 618, p. 235197, 2024.',
    '[11] K. L. Nisha et al., "Optimizing battery life: a TinyML approach to lithium-ion battery health monitoring," IAES Int. J. Artif. Intell., vol. 14, no. 5, pp. 3858–3868, 2025.',
    '[12] G. Crocioni, D. Pau, J.-M. Delorme, and G. Gruosso, "Li-Ion Batteries Parameter Estimation With Tiny Neural Networks Embedded on Intelligent IoT Microcontrollers," IEEE Access, vol. 8, pp. 122135–122146, 2020.',
    '[13] Y. Weng, W. Guan, and C. Ababei, "Prediction of Remaining Useful Life and Cell Temperature for Li-ion Batteries using TinyML," in Proc. IEEE Int. Midwest Symp. Circuits and Systems (MWSCAS), 2024.',
    '[14] A. Gozuoglu and M. Elhattab, "Lightweight Real-Time Energy Anomaly Detection And Rule-Based Causal Reasoning Using Multi-Tier Edge Computing," Bitlis Eren Univ. J. Sci., vol. 15, no. 2, pp. 515–529, 2026.',
    '[15] D. H. Avinash and A. Rammohan, "Integrating Level Shift Anomaly Detection for Fault Diagnosis of Battery Management System for Lithium-Ion Batteries," IEEE Access, vol. 12, pp. 116071–116084, 2024.',
    '[16] C. Liao, D. Peng, J. Tian, Z. Wang, and C. Liu, "SL-DSVDD: Scale learning based deep support vector data description network for EV battery anomaly detection," Journal of Energy Storage, vol. 134, Part A, p. 118076, 2025.',
]
