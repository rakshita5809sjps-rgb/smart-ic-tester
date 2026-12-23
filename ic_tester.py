import streamlit as st
import serial
import time
import re

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="IC Gate Tester",
    page_icon="🔌",
    layout="wide"
)

st.title("🔌 IC Gate Tester")
st.write("Identify and test all four gates of supported digital logic ICs.")


# =====================================================
# 2. SUPPORTED IC DATABASE
# =====================================================

IC_DATABASE = {
    "7400": {"name": "NAND Gate", "type": "NAND", "gates": 4, "inputs": 2},
    "7408": {"name": "AND Gate",  "type": "AND",  "gates": 4, "inputs": 2},
    "7432": {"name": "OR Gate",   "type": "OR",   "gates": 4, "inputs": 2},
    "7486": {"name": "XOR Gate",  "type": "XOR",  "gates": 4, "inputs": 2},
}


# =====================================================
# 3. IC IDENTIFICATION
# =====================================================

def identify_ic(user_input):
    if not user_input or not user_input.strip():
        return None, None

    cleaned = user_input.upper().strip()
    cleaned = re.sub(r"[\s-]", "", cleaned)

    # Accept examples such as:
    # 7400, SN7400, SN74HC00, 74LS00, SN74HC00N
    pattern = (
        r"(?:SN)?74"
        r"(?:HCT|HC|LS|ALS|AS|S)?"
        r"(00|08|32|86)"
        r"(?:N|D|P|M|J|T)?"
    )

    match = re.fullmatch(pattern, cleaned)

    if not match:
        return None, None

    number = "74" + match.group(1)
    return number, IC_DATABASE.get(number)


# =====================================================
# 4. EXPECTED LOGIC OUTPUT
# =====================================================

def calculate_output(gate_type, a, b):
    if gate_type == "AND":
        return a & b
    elif gate_type == "OR":
        return a | b
    elif gate_type == "NAND":
        return int(not (a & b))
    elif gate_type == "XOR":
        return a ^ b

    raise ValueError("Unsupported gate type")


# =====================================================
# 5. EXPECTED TRUTH TABLE
# =====================================================

def generate_truth_table(gate_type):
    combinations = [
        (0, 0),
        (0, 1),
        (1, 0),
        (1, 1)
    ]

    return [
        {
            "Input A": a,
            "Input B": b,
            "Expected Output": calculate_output(gate_type, a, b)
        }
        for a, b in combinations
    ]


# =====================================================
# 6. SESSION STATE
# =====================================================

defaults = {
    "ic_number": "",
    "ic_details": {},
    "hardware_results": {},
    "tested": False,
    "test_error": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# 7. IC INPUT
# =====================================================

st.header("Step 1: Identify IC")

ic_input = st.text_input(
    "Enter IC number",
    placeholder="Example: 7400, 74HC08, SN74HC32N, 7486"
)

if st.button("Identify IC", type="primary"):
    number, details = identify_ic(ic_input)

    st.session_state.hardware_results = {}
    st.session_state.tested = False
    st.session_state.test_error = ""

    if details:
        st.session_state.ic_number = number
        st.session_state.ic_details = details
        st.success(f"Successfully identified IC {number}!")
    else:
        st.session_state.ic_number = ""
        st.session_state.ic_details = {}
        st.error(
            "Unsupported IC. Supported types are 7400, 7408, 7432 and 7486."
        )


# =====================================================
# 8. DISPLAY IC INFORMATION AND TRUTH TABLE
# =====================================================

if st.session_state.ic_number:
    number = st.session_state.ic_number
    details = st.session_state.ic_details

    st.divider()
    st.header("Step 2: IC Information")

    col1, col2, col3 = st.columns(3)
    col1.metric("IC Number", number)
    col2.metric("Gate Type", details["name"])
    col3.metric("Total Gates", details["gates"])

    st.divider()
    st.header("Step 3: Expected Truth Table")

    truth_table = generate_truth_table(details["type"])
    st.dataframe(
        truth_table,
        use_container_width=True,
        hide_index=True
    )

    # =================================================
    # 9. HARDWARE TEST
    # =================================================

    st.divider()
    st.header("Step 4: Hardware Testing")

    st.info(
        "The ESP32 will test all four gates. Each gate is checked "
        "with input combinations 00, 01, 10 and 11."
    )

    port = st.text_input("ESP32 COM Port", value="COM5")
    baud_rate = st.selectbox(
        "Baud Rate",
        [115200, 9600, 57600],
        index=0
    )

    if st.button("Start Testing All 4 Gates", type="primary"):
        esp = None
        received = {1: [], 2: [], 3: [], 4: []}
        done_received = False
        error_message = None

        try:
            esp = serial.Serial(
                port=port.strip(),
                baudrate=baud_rate,
                timeout=1
            )

            # Opening the serial port may reset the ESP32.
            time.sleep(2)
            esp.reset_input_buffer()

            # Send selected IC number to ESP32.
            command = f"TEST,{number}\n"
            esp.write(command.encode("utf-8"))

            start_time = time.time()

            while time.time() - start_time < 30:
                line = esp.readline().decode(
                    "utf-8",
                    errors="ignore"
                ).strip()

                if not line:
                    continue

                if line == "DONE":
                    done_received = True
                    break

                if line.startswith("ERROR,"):
                    error_message = line
                    break

                if line.startswith("RESULT,"):
                    parts = line.split(",")

                    # Expected format:
                    # RESULT,gate,inputA,inputB,actualOutput
                    if len(parts) != 5:
                        continue

                    try:
                        gate = int(parts[1])
                        a = int(parts[2])
                        b = int(parts[3])
                        actual = int(parts[4])
                    except ValueError:
                        continue

                    if (
                        gate not in (1, 2, 3, 4)
                        or a not in (0, 1)
                        or b not in (0, 1)
                        or actual not in (0, 1)
                    ):
                        continue

                    expected = calculate_output(
                        details["type"], a, b
                    )

                    received[gate].append({
                        "Input A": a,
                        "Input B": b,
                        "Expected Output": expected,
                        "Actual Output": actual,
                        "Status": (
                            "PASS" if actual == expected else "FAIL"
                        )
                    })

            # Validate that every gate received all four
            # unique input combinations.
            required = {(0, 0), (0, 1), (1, 0), (1, 1)}
            valid_results = {}

            if not error_message:
                for gate in (1, 2, 3, 4):
                    gate_results = received[gate]
                    combinations = {
                        (row["Input A"], row["Input B"])
                        for row in gate_results
                    }

                    if len(gate_results) != 4 or combinations != required:
                        error_message = (
                            f"Gate {gate}: incomplete or duplicate results. "
                            f"Received {len(gate_results)} of 4 combinations."
                        )
                        break

                    valid_results[gate] = gate_results

            if not done_received and not error_message:
                error_message = (
                    "ESP32 did not send DONE within 30 seconds."
                )

            if error_message:
                st.session_state.hardware_results = {}
                st.session_state.tested = False
                st.session_state.test_error = error_message
                st.error(error_message)
            else:
                st.session_state.hardware_results = valid_results
                st.session_state.tested = True
                st.session_state.test_error = ""
                st.success("All four gates have completed testing!")

        except serial.SerialException as e:
            st.session_state.tested = False
            st.session_state.hardware_results = {}
            st.error(f"Serial connection error: {e}")

        except Exception as e:
            st.session_state.tested = False
            st.session_state.hardware_results = {}
            st.error(f"Unexpected error: {e}")

        finally:
            if esp is not None and esp.is_open:
                esp.close()

    # =================================================
    # 10. DISPLAY INDIVIDUAL GATE RESULTS
    # =================================================

    if st.session_state.tested:
        st.divider()
        st.header("Hardware Test Results")

        total_passed = 0
        total_failed = 0

        for gate in (1, 2, 3, 4):
            st.subheader(f"Gate {gate}")

            gate_results = st.session_state.hardware_results[gate]

            st.dataframe(
                gate_results,
                use_container_width=True,
                hide_index=True
            )

            passed = sum(
                row["Status"] == "PASS"
                for row in gate_results
            )
            failed = len(gate_results) - passed

            total_passed += passed
            total_failed += failed

            col1, col2 = st.columns(2)
            col1.metric("Passed", f"{passed}/4")
            col2.metric("Failed", f"{failed}/4")

            if passed == 4:
                st.success(f"Gate {gate} is working correctly.")
            else:
                st.error(f"Gate {gate} has one or more incorrect outputs.")

        # =================================================
        # 11. OVERALL IC SUMMARY
        # =================================================

        st.divider()
        st.header("Overall IC Test Summary")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Passed", f"{total_passed}/16")
        col2.metric("Total Failed", f"{total_failed}/16")
        col3.metric("Gates Tested", "4/4")

        if total_passed == 16:
            st.success(
                f"IC {number} is working correctly. All four gates passed."
            )
        else:
            st.error(
                f"IC {number} has one or more failed output tests."
            )


# =====================================================
# 12. RESET
# =====================================================

st.divider()

if st.button("Reset Application"):
    st.session_state.ic_number = ""
    st.session_state.ic_details = {}
    st.session_state.hardware_results = {}
    st.session_state.tested = False
    st.session_state.test_error = ""
    st.rerun()


# =====================================================
# 13. FOOTER
# =====================================================

st.divider()
st.caption("Digital Electronics Project | IC Gate Tester")
