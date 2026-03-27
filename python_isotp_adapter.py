# Copyright 2025 Robert Bosch GmbH. All rights reserved.
#
# This source code is copyright protected and proprietary
# to Robert Bosch GmbH. Only those rights that have been
# explicitly granted to you by Robert Bosch GmbH in written
# form may be exercised. All other rights remain with
# Robert Bosch GmbH.

"""
PythonIsotpAdapter
******************

:module: python_isotp_adapter

:synopsis: can be used by the ecu class to communicate via isotp protocol over CAN

.. currentmodule:: common

"""
from __future__ import annotations

import atexit
import logging

import isotp
from can.bus import BusABC
from udsoncan.connections import PythonIsoTpConnection

# from ..connection import (  # noqa: Protocol that the Adapter needs to respect
#     IsoTpConnection,
# )

# If IsoTpConnection is not used elsewhere in this file, you can remove this import.
# If you need IsoTpConnection, define a placeholder Protocol here or update the import path accordingly.

log = logging.getLogger(__name__)


ISOTP_PARAMS = {
    "stmin": 32,  # Will request the sender to wait 32ms between consecutive frame. 0-127ms or 100-900ns with values from 0xF1-0xF9
    "blocksize": 8,  # Request the sender to send 8 consecutives frames before sending a new flow control message
    "wftmax": 0,  # Number of wait frame allowed before triggering an error
    "tx_data_length": 64,  # Link layer (CAN layer) works with 8 byte payload (CAN 2.0)
    "tx_data_min_length": 8,  # Minimum length of CAN messages. When different from None, messages are padded to meet this length. Works with CAN 2.0 and CAN FD.
    "tx_padding": 0xCC,  # Will pad all transmitted CAN messages with Bosch Pattern 11001100.
    "rx_flowcontrol_timeout": 1000,  # Triggers a timeout if a flow control is awaited for more than 1000 milliseconds
    "rx_consecutive_frame_timeout": 1000,  # Triggers a timeout if a consecutive frame is awaited for more than 1000 milliseconds
    "override_receiver_stmin": None,  # When sending, respect the stmin requirement of the receiver. If set to 0, go as fast as possible.
    "max_frame_size": 4095,  # Limit the size of receive frame.
    "can_fd": True,
    "bitrate_switch": True,
}


class PythonIsoTpAdapter(PythonIsoTpConnection):
    """Adapter to use udsoncan's PythonIsoTpConnection with the generated ecu class.
    Requires udsoncan, python-can and can-isotp to be installed.
    """

    @classmethod
    def from_bus(
        cls, bus: BusABC, can_rx_id: int, can_tx_id: int, isotp_params: dict = ISOTP_PARAMS
    ) -> PythonIsoTpAdapter:
        return cls(can_rx_id=can_rx_id, can_tx_id=can_tx_id, bus=bus, isotp_params=isotp_params)

    @classmethod
    def from_isotp_layer(
        cls, isotp_layer: isotp.TransportLayer, isotp_params: dict = ISOTP_PARAMS
    ) -> PythonIsoTpAdapter:
        return cls(isotp_layer=isotp_layer, isotp_params=isotp_params)

    def __init__(
        self,
        can_rx_id: int | None = None,
        can_tx_id: int | None = None,
        bus: BusABC | None = None,
        isotp_layer: isotp.TransportLayer | None = None,
        isotp_params: dict = ISOTP_PARAMS,
    ) -> None:
        """
        Initialize the underlying ISO TP connection.

        :param can_rx_id: CAN id for receiving messages
        :param can_tx_id: CAN id for transmitting messages
        :param bus: CAN bus from python-can (optional). If provided, it will be used for creation of the
            underlying ``isotp.CanStack``.
        :param isotp_layer: ISO TP layer to use instead of the ``isotp.CanStack``. This must be a subclass
            of ``isotp.TransportLayer``.
        :param isotp_params: option to overwrite the default ISO TP parameters used for the connection.
        :raises ValueError: if both ``bus`` and ``isotp_layer`` arguments are provided, or neither of
            them are provided.
        """
        self.isotp_layer: isotp.TransportLayer | isotp.CanStack

        if can_rx_id is not None and can_tx_id is not None:
            # Network layer addressing scheme
            tp_addr = isotp.Address(isotp.AddressingMode.Normal_11bits, txid=can_tx_id, rxid=can_rx_id)
        else:
            tp_addr = None

        # Network/Transport layer (IsoTP protocol)
        self._bus = bus

        def shutdown_bus():
            """
            Guarantee that the underlying python-can Bus is properly shutdown when python exits.
            This cannot be done otherwise as python-can provides a shutdown method, but the opening
            is done at instanciation of the bus.
            As the constructor already takes an fully instantiated bus instance, calling ``bus.shutdown``
            when closing the connection would make it impossible to re-open the bus.
            """
            if bus is not None:
                bus.shutdown()

        atexit.register(shutdown_bus)

        if bus is not None and isotp_layer is not None:
            raise ValueError("Cannot provide both 'bus' and 'isotp_layer' arguments")
        elif bus is not None:
            if tp_addr is None:
                raise ValueError("CAN Rx and Tx IDs are required when providing a bus")
            stack = isotp.CanStack(bus=bus, address=tp_addr, params=isotp_params)
        elif isotp_layer is not None:
            stack = isotp_layer
            for k in isotp_params:
                stack.params.set(k, isotp_params[k], validate=False)
            stack.params.validate()
            if tp_addr is not None:
                stack.set_address(tp_addr)
        else:
            raise ValueError("Either 'bus' or 'isotp_layer' argument must be provided")

        super().__init__(isotp_layer=stack, name="ISO TP")

    def open(self):
        return super().open()

    def close(self) -> None:
        super().close()

    def send(self, data):
        return super().send(data)

    def recv(self, timeout: float = 2) -> bytes:
        return super().wait_frame(timeout=timeout, exception=True)
