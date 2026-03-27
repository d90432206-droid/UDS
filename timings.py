# Copyright 2025 Robert Bosch GmbH. All rights reserved.
#
# This source code is copyright protected and proprietary
# to Robert Bosch GmbH. Only those rights that have been
# explicitly granted to you by Robert Bosch GmbH in written
# form may be exercised. All other rights remain with
# Robert Bosch GmbH.

from can import BitTimingFd


class BES3:
    CAN_FD = BitTimingFd(  # These clock settings and quantas are used on all embedded BES3 Devices
        f_clock=80_000_000,
        nom_brp=4,
        nom_tseg1=31,
        nom_tseg2=8,
        nom_sjw=8,
        data_brp=4,
        data_tseg1=7,
        data_tseg2=2,
        data_sjw=2,
    )
