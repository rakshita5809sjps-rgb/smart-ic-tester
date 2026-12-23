# smart-ic-tester
An ESP32-based smart IC tester that identifies logic ICs and analyses individual gate functionality using Python and Streamlit.



# Smart IC Tester: IC Identification and Health Analysis

An intelligent hardware-software project for testing digital logic ICs using ESP32 and Python.

## About the Project

The Smart IC Tester is designed to identify and analyse the functionality of digital logic ICs. It combines a Python-based Streamlit interface with ESP32 hardware to test individual logic gates.

The user enters the IC number, and the application generates the corresponding truth table. The ESP32 applies different input combinations to the IC and checks its outputs against the expected results.

## Features

- Manual IC number input
- Automatic truth table generation
- Individual gate testing
- Hardware-based output verification
- Gate-wise PASS/FAIL results
- Python and ESP32 serial communication

## Supported ICs

| IC Number | Logic Gate |
|---|---|
| 7400 | NAND |
| 7408 | AND |
| 7432 | OR |
| 7486 | XOR |

## Technologies Used

- Python
- Streamlit
- ESP32
- Arduino IDE
- Digital Electronics
- Serial Communication

## Working

1. Enter the IC number in the Streamlit application.
2. The software identifies the logic gate.
3. The corresponding truth table is generated.
4. Test instructions are sent to ESP32.
5. ESP32 applies input combinations and reads the IC outputs.
6. The software compares actual and expected outputs.
7. Individual gate health is displayed as PASS or FAIL.

## Project Architecture

User Input → Python/Streamlit → Serial Communication → ESP32 → IC Testing → Results

## Future Scope

- Camera-assisted IC identification using OCR.
- Support for more digital ICs.
- Improved hardware testing capabilities.

## Project Information

**Domain:** Electronics and Communication Engineering

**Institution:** NIT Jalandhar

**Project:** Smart IC Tester – IC Identification and Health Analysis
