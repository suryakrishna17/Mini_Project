"""Shared original engineering prose for the BMSCE 23CS5PWMIP Mini Project Report."""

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
        "Electric vehicle (EV) battery packs operate across wide load and ambient temperature swings where "
        "overcharging, deep discharge, excessive current draw, overheating, internal cell shorts, and rapid "
        "self-discharge can permanently damage lithium-ion cells. Simple fixed limit checks often miss faults "
        "that depend on more than one variable at once, such as distinguishing external heat from internal cell "
        "heating. At the same time, sending every sensor sample to a remote server for classification introduces "
        "network delay and leaves the pack unprotected when connectivity drops."
    ),
    (
        "This project implements an edge-to-host battery monitoring prototype using an ESP32 microcontroller "
        "paired with a FastAPI and React diagnostic interface. On the hardware node, an INA219 sensor measures "
        "2S pack voltage and load current, a DS18B20 probe tracks cell surface temperature, and a DHT22 sensor "
        "records ambient air temperature and relative humidity. Sensor values and local fault warnings appear "
        "directly on an attached ILI9341 TFT display alongside a status LED and piezo buzzer."
    ),
    (
        "Machine learning models were trained on a 240-row reference dataset covering Normal operation and five "
        "fault scenarios (High Battery Temperature, Overvoltage, Undervoltage, High Current, and Hot Environment). "
        "Because field hardware nodes do not always have labeled fault examples, a 200-tree Isolation Forest "
        "(iforest_b) was fitted solely on normal training rows and exported into a static C++ header "
        "(esp32_model_data.h, 5888 tree nodes, anomaly threshold 0.55356). On the held-out 60-row test set, "
        "iforest_b reached 85.0% accuracy and a 0.9011 F1-score while maintaining exact prediction parity with "
        "the Python pipeline."
    ),
    (
        "On the host workstation, supervised Random Forest (100.0% six-class accuracy) and XGBoost (95.0% "
        "six-class accuracy) models classify specific fault categories alongside time-series safety checks for "
        "rolling z-score jumps, temperature rise rate (dT/dt), peer-cell deviation, and resting voltage decay. "
        "Telemetry arriving over USB serial or Wi-Fi, including 20 logged hardware and preview samples in "
        "battery_readings.csv, can be reviewed and used for unsupervised edge retraining. Sixteen automated "
        "pytest checks verify data loading, safety rules, C++ parity, serial parsing, and API responses."
    ),
]

CH1_SECTIONS = [
    (
        "1.1 Background",
        [
            (
                "As electric two-wheelers and passenger EVs replace combustion vehicles, battery safety remains a "
                "primary engineering concern. Lithium-ion cells must stay within strict voltage, current, and "
                "thermal limits during charging and discharge. Operating above upper voltage limits, discharging "
                "below cutoff, drawing high transient currents, or running under elevated temperatures accelerates "
                "capacity fade and increases the risk of thermal runaway [1], [8]."
            ),
            (
                "Commercial Battery Management Systems (BMS) monitor basic voltage and temperature thresholds, "
                "yet low-cost educational and prototype EV setups rarely combine local microcontroller anomaly "
                "detection with environmental sensing and web-based fault analytics. In this work, an ESP32 node "
                "runs an exported Isolation Forest locally in C++ every two seconds while forwarding readings to "
                "a FastAPI server for six-class fault classification and time-series trend inspection."
            ),
        ],
    ),
    (
        "1.2 Motivation",
        [
            (
                "Detecting abnormal battery behaviour early protects riders, avoids expensive pack replacements, "
                "and helps technicians pinpoint whether a temperature spike comes from an internal cell fault or "
                "hot surrounding air. Pairing battery sensors with ambient temperature and humidity readings lets "
                "the anomaly detector separate environmental heat stress from cell-level thermal issues."
            ),
        ],
    ),
    (
        "1.3 Scope of the Project",
        [
            (
                "The system covers four practical parts: (1) ESP32 firmware reading INA219, DS18B20, and DHT22 sensors "
                "with local TFT, buzzer, and LED alerts, plus a Wokwi virtual simulation for hardware-free demos; "
                "(2) offline training and comparison of Isolation Forest (3-feature and 5-feature), Random Forest, "
                "and XGBoost models on 240 labeled observations; (3) static C++ header generation verified against "
                "scikit-learn; and (4) USB serial and Wi-Fi telemetry collection with user-confirmed retraining."
            ),
        ],
    ),
    (
        "1.4 Problem Statement",
        [
            (
                "Fixed single-sensor thresholds cannot spot combined electrical-thermal anomalies or slow resting "
                "voltage drift, whereas cloud-only neural networks depend on uninterrupted internet access and add "
                "round-trip delay. The objective is to build an edge-capable EV battery monitor that screens "
                "readings locally on an ESP32 without network reliance while giving engineers multi-class fault "
                "labels, safety alerts, and live retraining tools on a companion web application."
            ),
        ],
    ),
    (
        "1.5 SDG Justification",
        [
            (
                "This work supports United Nations Sustainable Development Goal 7 (Affordable and Clean Energy), "
                "specifically Target 7.3 on energy efficiency. Continuous battery health monitoring and early fault "
                "detection prevent premature lithium-ion pack degradation, cut battery e-waste, and improve the "
                "day-to-day safety of electric mobility."
            ),
        ],
    ),
]

LIT_REVIEWS = [
    "[1] Li et al. (2024) studied fault severity estimation in EV packs rather than binary fault flags alone. Using correlation feature selection, probabilistic RNN-LSTM-BNN bounds, and DBSCAN clustering, their pipeline cut voltage RMSE by 42.69% and achieved F1-scores above 0.96 on internal short-circuit and self-discharge cases.",
    "[2] Li et al. (2025) built a multi-scale voltage anomaly detector for on-road EV packs. By ranking dimensionless indicators with Laplacian scores and clustering via adaptive DBSCAN, they reported 96.95% detection accuracy, a 3.2% false-alarm rate, and 97.18% AUC.",
    "[3] Yu et al. (2025) focused on scarce labeled field data by training unsupervised models on time-domain, frequency-domain, and resistance features from EV telemetry. Their method raised thermal runaway warnings more than seven days prior to failure.",
    "[4] Sepasiahooyi and Abdollahi (2024) examined how cell aging shifts internal resistance and capacity over seven years of use. Using adaptive observers, their detector isolated 0.05 V and 0.1 V voltage-sensor bias faults despite age-related parameter drift.",
    "[5] Sujit et al. (2025) combined LightGBM demand forecasting, charging optimization, and blockchain transaction logging in an IoT BMS, reporting 96.52% accuracy, 97.93% precision, and 96.11% recall while identifying edge migration as future work.",
    "[6] Sun et al. (2023) fed normalized sliding multivariate windows into a Gated Recurrent Unit Variational Autoencoder (GRU-VAE) to score battery pack anomalies, achieving 11/11 recall and 11/13 precision on vehicle pack data.",
    "[7] Jia et al. (2025) tracked abnormal capacity fade across real EV mileage and calendar time using stacked estimators and rate-of-capacity-degradation metrics, keeping capacity prediction error to 2.34%.",
    "[8] Li et al. (2025) reviewed knowledge-based, model-based, statistical, and machine learning battery anomaly techniques, noting limited fault labels and cloud-edge partitioning as major practical bottlenecks.",
    "[9] Tang et al. (2025) grouped EV discharge voltage curves into high-, medium-, and low-risk tiers in a cloud pipeline validated across 25 vehicles, achieving over 98% fault classification accuracy.",
    "[10] Zhao et al. (2024) paired a hybrid CNN-GRU predictor with multi-threshold residual checks for electric scooter packs, triggering overvoltage and undervoltage warnings 630 s and 860 s earlier than standard BMS limits.",
    "[11] Nisha et al. (2025) exported a compact neural network as a C header onto an ESP32 wired to INA219 and DS18B20 sensors, obtaining 0.0854 test MAE within 17.7 KB (31% flash and 10% SRAM).",
    "[12] Crocioni et al. (2020) compared quantized CNN, LSTM, and GRU architectures on STM32 microcontrollers for State-of-Health estimation, confirming that 8-bit quantization halves weight and RAM usage with minor RMSE loss.",
    "[13] Weng et al. (2024) deployed 8-bit quantized temporal convolutional networks (TCN) on an Arduino Nano 33 BLE Sense, shrinking memory size by 21x to 39x with roughly 5 ms per inference.",
    "[14] Gozuoglu and Elhattab (2026) separated sensing and causal reasoning across an ESP32 and a local host tier, cutting inference delay from 0.8–1.2 s (cloud) down to 0.2 s while maintaining 94.8% accuracy.",
    "[15] Avinash and Rammohan (2024) validated a Level-Shift Anomaly Detection algorithm against MATLAB/Simulink models and physical temperature measurements, showing stronger sensitivity near fault thresholds than Elliptical Envelope and basic Isolation Forest.",
    "[16] Liao et al. (2025) proposed a scale-learning deep support vector data description model (SL-DSVDD) for EV anomaly scoring, reaching 0.997–1.000 AUC and exceeding DevNet by 0.0863 AUC.",
]

SW_TABLE = [
    ["Layer", "Technology / Package", "Purpose"],
    ["Runtime & Language", "Python 3.14, Node.js v22", "Backend ML/API execution and frontend build tooling"],
    ["Backend Framework", "FastAPI, Uvicorn, Pydantic", "REST inference API, Wi-Fi CSV ingestion, SPA serving"],
    ["ML & Data Processing", "scikit-learn 1.9, XGBoost 3.3, Pandas, NumPy, Joblib", "Isolation Forest, Random Forest, XGBoost, stdlib XLSX fallback"],
    ["Frontend Cockpit", "React 19, Vite 6, Tailwind CSS 4, Lucide Icons", "Dashboard UI, Virtual TFT, SVG charts, Model Arena"],
    ["Embedded & Sim", "Arduino IDE / ESP32 Core, Wokwi Simulator", "On-device C++ inference and virtual potentiometer demo"],
    ["Verification", "Pytest 9.1, FastAPI TestClient", "Automated unit, parity, safety, and integration tests"],
]

HW_TABLE = [
    ["Component", "Interface / GPIO Pins", "Functional Role"],
    ["ESP32 DevKit v1", "Wi-Fi STA, USB UART (115200 baud)", "200-tree Isolation Forest inference and HTTP/Serial telemetry"],
    ["INA219 Sensor", "I2C (SDA: GPIO 21, SCL: GPIO 22)", "Measures 2S pack bus voltage (divided by 2) and load current"],
    ["DS18B20 Probe", "1-Wire (GPIO 4, 4.7 kΩ pull-up)", "Battery cell surface temperature monitoring (°C)"],
    ["DHT22 Sensor", "Digital (GPIO 13, 10 kΩ pull-up)", "Ambient temperature (°C) and relative humidity (%)"],
    ["ILI9341 TFT Display", "SPI (SCK 18, MISO 19, MOSI 23, CS 5, DC 15, RST 2)", "Local readout of pack/cell voltage, current, temps, and status"],
    ["Buzzer & Status LED", "GPIO 27 (PWM tone), GPIO 32 (LED)", "1 Hz (700 Hz) slow alert and 4 Hz (2400 Hz) fast emergency alert"],
]

RESULTS_TABLE = [
    ["Model", "Paradigm", "Features", "Binary Acc", "Binary F1", "6-Class Acc"],
    ["iforest_a", "Unsupervised", "V, I, T_bat", "80.0%", "0.8636", "—"],
    ["iforest_b (ESP32)", "Unsupervised", "V, I, T_bat, T_amb, RH", "85.0%", "0.9011", "—"],
    ["rf_classifier", "Supervised", "V, I, T_bat, T_amb", "100.0%", "1.0000", "100.0%"],
    ["xgb_classifier", "Supervised", "V, I, T_bat, T_amb", "100.0%", "1.0000", "95.0%"],
]

DESIGN_PARAS = [
    (
        "1) Threshold Calibration (backend/safety_engine.py): Inspection of the 240-row dataset showed that "
        "Undervoltage samples fall between 2.716 V and 2.934 V (mean 2.840 V), while Overvoltage samples fall "
        "between 4.228 V and 4.344 V (mean 4.279 V). Earlier prototype firmware used a 2.0 V undervoltage cutoff, "
        "which missed all 40 Undervoltage rows in the dataset. Updating UNDERVOLTAGE_THRESHOLD_V to 2.95 V and "
        "OVERVOLTAGE_THRESHOLD_V to 4.15 V aligns hardware and software alerts with Li-ion cell limits. Thermal "
        "and current limits are set to 45.0 °C (high battery temp), 55.0 °C (thermal runaway), 3.0 A (high current), "
        "and 35.0 °C (hot ambient)."
    ),
    (
        "2) Time-Series Safety Checks: Single-row limits are paired with four temporal indicators: (a) rolling "
        "5-minute voltage and current z-scores across the last 5 samples (flagging |z| > 3.0); (b) battery surface "
        "temperature rise rate dT/dt >= 1.0 °C/min over 30 to 60 seconds; (c) MAD peer-cell outlier persistence "
        "(|z| > 3.5 for 3 consecutive readings) for Possible_Internal_Short_Circuit when cell_voltages JSON arrays "
        "are supplied; and (d) ordinary least squares resting voltage slope over 1 hour of low current "
        "(|I| <= 0.1 A, temperature spread <= 2.0 °C), flagging decay steeper than -0.05 V/hr as Possible_Self_Discharge."
    ),
    (
        "3) Secret Isolation and C++ Parity: Hardcoded Wi-Fi SSIDs and passwords in the original sketch were moved "
        "into a gitignored config.h header loaded via __has_include(\"config.h\") with a template in config.example.h. "
        "During export, backend/esp32_export.py serializes iforest_b into 5888 static Node structs and runs "
        "verify_exported_predictor() to confirm exact agreement between Python float32 tree traversal and scikit-learn."
    ),
]

IMPL_METHODOLOGY = (
    "The 240-row dataset (stored as data/ev_battery_dataset.csv alongside the source ev_battery_test_data.xlsx) "
    "contains 40 samples per class across six scenarios. A stratified 75/25 split allocates 180 rows to training "
    "and 60 rows to testing. To prevent dependency failures when openpyxl is absent, backend/dataset.py includes "
    "a standard-library XML/ZIP XLSX reader fallback. Isolation Forest models (iforest_a and iforest_b) train only "
    "on the 30 normal rows in the training split, whereas Random Forest and XGBoost classifiers use all 180 "
    "training samples across all six fault categories."
)

IMPL_ALGORITHMS = [
    (
        "Isolation Forest (iforest_a, iforest_b): Fits 200 isolation trees (contamination = 0.05, random_state = 42) "
        "after median imputation. Readings that separate near tree roots yield short average path lengths h(x) and "
        "anomaly scores s(x, n) = 2^(-E[h(x)] / c(n)) above the exported threshold (0.55356 for iforest_b)."
    ),
    (
        "Random Forest and XGBoost (rf_classifier, xgb_classifier): A 200-tree Random Forest and a 150-estimator "
        "XGBoost model (max_depth = 4, learning_rate = 0.1) run on the host server over four core features "
        "(voltage_V, current_A, battery_temp_C, ambient_temp_C) to output specific fault labels and class probabilities."
    ),
]

IMPL_TOOLS = (
    "The backend runs on Python 3.14 with FastAPI, Uvicorn, Pydantic, scikit-learn, XGBoost, Pandas, and Joblib. "
    "The web interface uses React 19, Vite 6, Tailwind CSS 4, and Lucide icons compiled into frontend/dist and "
    "served from FastAPI at http://127.0.0.1:8000 via python run.py. Edge code targets ESP32 Arduino C++ and Wokwi."
)

IMPL_TESTING = (
    "Sixteen pytest cases validate the codebase: CSV/XLSX dataset consistency and loading of the 20-row capture "
    "data/battery_readings.csv (tests/test_dataset_and_ml.py); calibrated thresholds, rapid thermal rise, MAD "
    "peer-cell outliers, and OLS rest decay (tests/test_safety_engine.py); bit-level C++ parity across 44 vectors "
    "including NaN imputation (tests/test_esp32_export.py); CSV/JSON serial parsing (tests/test_serial_protocol.py); "
    "and FastAPI endpoints with CSV export (tests/test_api.py)."
)

RESULTS_PARAS = [
    (
        "Figure 6.1 summarizes the 240-row dataset across all six operating states. Normal cells stay tightly grouped "
        "around 3.752 V (std 0.048 V) and 28.92 °C, whereas High_Battery_Temperature averages 48.95 °C under moderate "
        "ambient air (mean 31.92 °C) and Hot_Environment shows high ambient heat (39.35–43.91 °C) pushing battery "
        "temperature to 32.89–43.04 °C."
    ),
    (
        "On the 60-row held-out test set (Table 6.1 and Figure 6.2), adding ambient temperature to Isolation Forest "
        "(iforest_b) raised accuracy from 80.0% to 85.0% and F1-score from 0.8636 to 0.9011, with zero false alarms "
        "on normal test samples (Figure 6.3). Supervised rf_classifier achieved 100.0% six-class accuracy, and "
        "xgb_classifier reached 95.0% six-class accuracy (100.0% binary fault detection)."
    ),
    (
        "Live ingestion was verified against 20 logged rows in data/battery_readings.csv (15 dataset preview entries "
        "plus 5 ESP32 serial readings recorded on 30 Nov 2026, plotted in Figure 6.4). All five serial samples "
        "(0.39 V, 0.0 A, 29.50–29.75 °C, 45.7–47.0% RH) triggered Undervoltage alerts as expected."
    ),
]

CONCLUSION_PARAS = [
    (
        "This project built a working edge-to-host EV battery monitoring prototype combining local ESP32 Isolation "
        "Forest screening (85.0% accuracy, 0.9011 F1, 5888 static C++ nodes) with host Random Forest (100.0% six-class "
        "accuracy) and XGBoost (95.0% six-class accuracy) diagnosis, calibrated time-series safety alerts, and a "
        "React/FastAPI dashboard."
    ),
    (
        "Known Limits and Next Steps: First, the 240-row training workbook is synthetic data for software testing; "
        "re-benchmarking on public multi-cycle aging datasets such as NASA or CALCE will strengthen real-cell tuning. "
        "Second, the INA219 hardware setup reads 2S pack voltage divided by two rather than per-cell taps; adding an "
        "analog multiplexer or dedicated BMS front-end IC (such as BQ76920) will enable live per-cell short detection. "
        "Third, adding Coulomb-counting State-of-Charge tracking and MQTT telemetry will support multi-pack monitoring."
    ),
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
