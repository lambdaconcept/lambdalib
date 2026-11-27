# 2022 - LambdaConcept - po@lambdaconcept.com

import logging

from amaranth import *


__all__ = ["PWM"]


class PWM(Elaboratable):
    def __init__(self, sys_clk_freq,
                 pwm_freq=5e3,
                 pwm_min=0.0, pwm_max=1.0,
                 width=8):
        self.sys_clk_freq = sys_clk_freq
        self.pwm_freq = pwm_freq
        self.pwm_min = pwm_min
        self.pwm_max = pwm_max
        self.width = width

        assert((pwm_min >= 0) and (pwm_min < pwm_max))
        assert((pwm_max > pwm_min) and (pwm_max <= 1))

        self.out = Signal()
        self.duty = Signal(self.width)

    def elaborate(self, platform):
        period = int(self.sys_clk_freq / self.pwm_freq)

        scale = (self.pwm_max - self.pwm_min)
        step = int(period * scale / (2 ** self.width))

        # Due to the integer rounding, recalculate the effective
        # PWM period in clock cycles, the "frame".
        frame = int(step * (2 ** self.width) / scale)

        logging.warning("PWM frequency: {:0.2f}".format(self.sys_clk_freq / frame))

        start = int(frame * self.pwm_min)
        stop = int(frame * self.pwm_max) - 1

        m = Module()

        step_en = Signal()
        step_inc = Signal(range(step))
        step_cnt = Signal.like(self.duty)

        duty_r = Signal.like(self.duty, reset=self.duty.reset)

        # Accept duty updates only when beginning a new PWM period.
        cyc = Signal(range(frame))
        with m.If(cyc < (frame - 1)):
            m.d.sync += cyc.eq(cyc + 1)
        with m.Else():
            m.d.sync += [
                cyc.eq(0),
                duty_r.eq(self.duty),
            ]

        # PWM output signal.
        with m.If(cyc < start):
            m.d.comb += self.out.eq(1)

        with m.Elif(cyc <= stop):
            m.d.comb += step_en.eq(1)
            m.d.comb += self.out.eq(step_cnt <= duty_r)

        with m.Else():
            m.d.comb += self.out.eq(0)

        # Step counter.
        with m.If(step_en):
            with m.If(step_inc < (step - 1)):
                m.d.sync += step_inc.eq(step_inc + 1)
            with m.Else():
                m.d.sync += [
                    step_inc.eq(0),
                    step_cnt.eq(step_cnt + 1),
                ]
        with m.Else():
            m.d.sync += [
                step_inc.eq(0),
                step_cnt.eq(0),
            ]

        return m


from amaranth.sim import *


def test_pwm():
    dut = PWM(100e6)
    sim = Simulator(dut)

    def bench():
        yield
        yield dut.duty.eq(0)
        for i in range(40000):
            yield
        yield dut.duty.eq(64)
        for i in range(40000):
            yield
        yield dut.duty.eq(255)
        for i in range(40000):
            yield

    sim.add_clock(1e-6)
    sim.add_sync_process(bench)
    with sim.write_vcd("tests/test_pwm.vcd"):
        sim.run()


if __name__ == "__main__":
    test_pwm(); print()
