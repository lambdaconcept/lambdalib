# 2022 - LambdaConcept - po@lambdaconcept.com

from amaranth import *
from amaranth_stdio.serial import AsyncSerial


from lambdalib.cores.time.pwm import *


class Top(Elaboratable):
    def elaborate(self, platform):
        m = Module()

        # Out PWM
        sys_clk_freq = platform.default_clk_frequency

        m.submodules.pwm = pwm = PWM(sys_clk_freq, width=8, pwm_freq=20e3, pwm_min=0.0, pwm_max=1.0)

        # Get duty from serial
        baudrate = 3e6
        m.submodules.serial = serial = AsyncSerial(
            divisor=int(sys_clk_freq / baudrate),
            pins=platform.request("uart", 0),
        )

        rx = serial.rx
        m.d.comb += rx.ack.eq(1)
        with m.If(rx.ack & rx.rdy):
            m.d.sync += pwm.duty.eq(rx.data)

        # Output to GPIO
        out = platform.request("pwm")
        m.d.comb += out.o.eq(pwm.out)

        # Output to LED
        max_led = 4 if ("rgb_led", 3) in platform.resources else 2
        leds = [platform.request('rgb_led', i) for i in range(max_led)]
        for i in range(max_led):
            m.d.comb += leds[i].r.eq(pwm.out)

        return m


from amaranth.build import *


def build_ecpix(top):
    from amaranth_boards.ecpix5 import ECPIX585Platform
    platform = ECPIX585Platform()
    platform.add_resources([
        Resource("pwm", 0,
            Pins("1", dir="o", conn=("pmod", 0)),
            Attrs(IO_TYPE="LVCMOS33"),
        ),
    ])
    platform.build(top, name="top", build_dir="build.ecpix.uart_pwm",
                   do_program=False, verbose=False,
                   ecppack_opts="--compress --freq 62.0") # --spimode qspi")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=("ecpix"),
                        default="ecpix",
                        help="platform variant (default: %(default)s)")

    args = parser.parse_args()

    if args.platform == "ecpix":
        top = Top()
        build_ecpix(top)
