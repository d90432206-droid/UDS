# UDS Sequence

This project provides a Python script to send and receive UDS (Unified Diagnostic Services) requests and responses over CAN bus using the `python-can` and `udsoncan` libraries.

## Features
- Switches between different UDS diagnostic sessions (Default, Extended, Protected)
- Performs security access (seed/key exchange)
- Periodically sends Tester Present messages to keep the ECU session alive
- Supports both Vector and PCAN CAN interfaces
- Command-line interface for selecting CAN interface

## Requirements
- Python 3.7+
- CAN interface hardware (Vector, PCAN, etc.)
- Install dependencies:

```
pip install -r requirements.txt
```

## Usage

Run the script with the desired CAN interface:

For VECTOR:

```
python uds_basic_sequence.py --caninterface vector
```

or for PCAN:

```
python uds_basic_sequence.py --caninterface pcan
```

## File Descriptions
- `uds_sequence.py`: Main script to perform UDS communication over CAN
- `python_isotp_adapter.py`: Adapter for ISO-TP over CAN
- `timings.py`: CAN timing configurations
- `requirements.txt`: Python dependencies

## Customization
- Update CAN IDs and timing parameters in `uds_sequence.py` and `timings.py` as needed for your ECU and hardware.
- The script is structured for easy extension to add more UDS services or custom logic.

## Notes
- Make sure your CAN interface drivers are installed and accessible.
- The script will keep running, sending Tester Present messages, until interrupted (Ctrl+C).
- For more advanced UDS operations, refer to the [udsoncan documentation](https://python-can.github.io/udsoncan/).
