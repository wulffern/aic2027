Block diagram of the GR06 temperature sensor, with its waveforms below.

A block marked PTAT core makes a current proportional to temperature. It
goes to a block marked mirrors, divided by 100, which gives the current
$I$. The current charges a capacitor $C$ to ground, and the voltage on it
is $V_C$. A switch controlled by reset shorts the capacitor. $V_C$ goes to
the plus input of a comparator. The supply $V_{DD}$ goes through a block
that divides by three, and that is $V_{ref}$ on the minus input. The
comparator output and reset go to a NOR gate, and its output is the
pulse.

The waveforms show two cycles. While reset is high, $V_C$ is zero. When
reset goes low the pulse goes high and $V_C$ ramps up. The pulse goes low
when $V_C$ crosses $V_{ref}$. The time from the reset to the crossing is
marked $t$.

Three red numbers mark what could make $t$ step: 1 on the supply divider,
2 on the comparator, and 3 between the PTAT core and the mirrors.
