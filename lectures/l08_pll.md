footer: Carsten Wulff 2024
slidenumbers:true
autoscale:true
theme:Plain Jane,1
date: 2027-03-13

<!--pan_skip: -->

## TFE4188 - Lecture 8
# Clocks and PLLs

<!--pan_title: Clocks and PLLs -->


---

<!--pan_doc:

**Keywords:** Systems, Feedback, PLL, Integer Divider, SD, SD PLL, Modulation, linear phase model

<iframe width="560" height="315" src="https://www.youtube.com/embed/f0dJtMrwuJk?si=jZpeDYCXxWd8Ysh3" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>

-->

<!--pan_skip: -->

# Goal

**Why** do we need to generate clocks 

Introduction to **PLLs**

---

<!--pan_skip: -->

#[fit] Why

---

<!--pan_skip: -->

[.column]
## Digital 
## Radio
## Energy harvesters
## Switched regulators

[.column]
## ADCs
## Accurate delay
## SC filters
## ...

---
<!--pan_doc: 


# Why clocks?

Virtually all integrated circuits have some form of clock system.

For digital we need clocks to tell us when the data is correct. For Radio's we need clocks to generate the carrier wave. For analog we need 
clocks for switched regulators, ADCs, accurate delay's or indeed, long delays. 

The principle of a clock is simple. Make a 1-bit digital signal that toggles with a period $T$ and a frequency $f = 1/T$.

The implementation is not necessarily simple. 

The key parameters of a clock are the frequency of the fundamental, noise of the frequency spectrum, and stability over 
process and enviromental conditions.

When I start a design process, I want to know why, how, what (and sometimes who). If I understand the problem from first principles
it's more likely that the design will be suitable. 

But proving that something is suitable, or indeed optimal, is not easy in the world of analog design. Analog design is similar
to physics. An hypothesis is almost impossible to prove "correct", but easier to prove wrong. 

## A customer story

Take an example.

### Imagine a world 

> "I have a customer that needs an accurate clock to count seconds". -- Some manager that talked to a customer, but don't understand details.

As a designer, I might latch on to the word "accurate clock", and translate into "most accurate clock in the world", then I'd google atomic clocks, like 
[Rubidium standard](https://en.wikipedia.org/wiki/Rubidium_standard) that I know is based on the hyperfine transition of electrons between two energy levels in rubidium-87. 

I know from quantum mechanics that the hyperfine transition between two energy levels will produce an precise frequency, as the frequency of the 
photons transmitted is defined by $E = \hbar \omega = h f$. 

I also know that quantum electro dynamics is the most precise theory in 
physics, so we know what's going on. 

As long as the Rubidium gas is clean (few energy states in the vicinity of the hyperfine transition), the atoms are not disturbed too much by each other, the temperature 
does not drift too much, then the frequency will be precise. So I buy a [rubidium oscillator](https://www2.mouser.com/ProductDetail/IQD/LFRBXO059244Bulk?qs=iw0hurA%2FaD0K8weKx%2Fu2ow%3D%3D) at 
a cost of \$ 3k.

I design an ASIC to count the clock ticks, package it plastic, make a box, and give my manager.

Who will most likely say something like 

> "Are you insane? The customer wants to put the clock on a wristband, and make millions. We can't have a cost of \$ 3k per device. You must
make it smaller and it must cost 10 cents to make"

Where I would respond.

> "What you're asking is physically impossible. We can't make the device that cheap, or that small. Nobody can do that."

And both my manager and I would be correct.

### Imagine a better world

Most people in this world have no idea how things work. Very few people are able to understand the full stack. Everyone of us must
simplify what we know to some extent. As such, as a circuit designer, it's your responsibility to fully understand what is asked of you. 

When someone says 

> " I have a customer that needs an accurate clock to count seconds"

Your response should be "Why does the customer need an accurate clock? How accurate? What is the customer going to use the clock for?". Unless you understand the details of the problem, 
then your design will be sub-optimal. It might be a great clock source, but it will be useless for 
solving the problem.

## Frequency

The frequency of the clock is the frequency of the fundamental. If it's a digital clock (1-bit) with 50 % duty-cycle, then we know that a digital 
pulse train is an infinite sum of odd harmonics, where the fundamental is given by the period of the train. 


## Noise 

Clock noise have many names. Cycle-to-cycle jitter is how the period changes with time. Jitter may also mean how the period right now
will change in the future, so a time-domain change in the amount of cycle-to-cycle jitter. Phase noise is how the period changes as a 
function of time scales. For example, a clock might have fast period changes over short time spans, but if we average over a year, the period is stable.

What type of noise you care about depends on the problem. Digital will care about the cycle-to-cycle jitter affects on setup and hold times. 
Radio's will care about the frequency content of the noise with an offset to the carrier wave. 

## Stability

The variation over all corners and enviromental conditions is usually given in a percentage, parts per million, or parts per billion. 

For a digital clock to run a Micro-Controller, maybe it's sufficient with 10% accuracy of the clock frequency. For a Bluetooth radio we must
have +-50 ppm, set by the standard. For GPS we might need parts-per-billion. 


## Conclusion

Each "clock problem" will have different frequency, noise and stability requirements. You must know the order of magnitude of those before you can design a clock source. There is no "one-solution fits all" clock generation IP.


# A typical System-On-Chip clock system

On the [nRF52832 development kit](https://www.nordicsemi.com/Products/Development-hardware/nrf52-dk) you can see some components that indicate what type of clock system must be inside the IC. 

On the board you will find the following items.


1. 32 MHz crystal
2. 32 KiHz crystal
3. PCB antenna
4. DC/DC inductor 
-->


<!--pan_doc:

## 32 MHz crystal 

Any Bluetooth radio will need a frequency reference. We need to generate an accurate 2.402 GHz - 2.480 GHz carrier frequency for the 
gaussian frequency shift keying (GFSK) modulation. The Bluetooth Standard requires a +- 50 ppm accurate timing reference, and carrier frequency offset accuracy.

I'm not sure it's possible yet to make an IC that does not have some form of frequency reference, like a crystal. The ICs I've seen 
so far that have "crystal less radio" usually have a resonator (crystal or bulk-acoustic-wave or MEMS resonator) on die. 

The power consumption of a high frequency crystal will be proportional to frequency. Assuming we have a digital output, then the power of that
digital output will be $P = C V^2 f$, for example 
$P = 100\text{ fF} \times 1\text{ V}^2 \times 32\text{ MHz} = 3.2\text{ } \mu\text{W}$
is probably close to a minimum power consumption of a 32 MHz clock.

## 32 KiHz crystal 

Reducing the frequency, we can get down to minimum power consumption of $P = 100\text{ fF} \times 1\text{ V}^2 \times 32\text{ KiHz} = 3.2 \text{ nW}$ for a clock. 

For a system that sleeps most of the time, and only wakes up at regular ticks to do something, then a low-frequency crystal might be worth the effort. 

## PCB antenna

Since we can see the PCB antenna, we know that the IC includes a radio. From that fact we can deduce what must be inside the SoC. If we read 
the [Product Specification](https://docs.nordicsemi.com/r/bundle/ps_nrf52832/page/nrf52832_ps.html) we can understand more.

## DC/DC inductor

Since we can see a large inductor, we can also make the assumption that the IC contains a switched regulator. That switched regulator, especially if it has a pulse-width-modulated control loop, will need a clock. 

-->

---

<!--pan_doc: 

From our assumptions we could make a guess what must be inside the IC, something like the picture below.

There will be a crystal oscillator connected to the crystal. We'll learn about those later.

These crystal oscillators generate a fixed frequency, 32 MHz, or 32 KiHz, but there might be other clocks needed inside the IC.

To generate those clocks, there will be phase-locked loops (PLL), frequency locked loops (FLL), or delay-locked loops (DLL). 

PLLs take a reference input, and can generate a higher frequency, (or indeed lower frequency) output. A PLL is a magical block. It's one of the few analog IPs where we can actually design for infinite gain in our feedback loop.

-->

![fit](../media/l10_clockic_tikz.pdf)

<!--pan_doc:
<sub>Figure 1: Guess at the clock system inside the SoC: crystal oscillators (XO) for 32 MHz and 32768 Hz, a PLL for the radio local oscillator, an RC oscillator, and the MCU clock</sub>
-->

---

<!--pan_doc:

Most of the digital blocks on an IC will be synchronous logic, see figure below. A fundamental principle of synchronous logic is that the data at the flip-flops (DFF, rectangles with triangle clock input, D, Q and $\overline{\text{Q}}$) only need to be correct at certain times. 

The sequence of transitions in the combinatorial logic is of no consequence, as long as the B 
inputs are correct when the clock goes high next time.

The registers, or flip-flops, are your SystemVerilog "always\_ff" code. While the blue cloud is your "always\_comb" code. 

In a SoC we have to check, for all paths between a Y[N] and B[M] that the path is fast enough for all transients to settle before the clock
strikes next time. How early the B data must arrive in relation to the clock edge is the setup time of the DFFs.

We also must check for all paths that the B[M] are held for long enough after the clock strikes such that our flip-flop does not change 
state. The hold time is the distance from the clock edge to where the data is allowed to change. Negative hold times are common in DFFs, so the data can start to change before the clock edge.

In an IC with millions of flip-flops there can be billions of paths. The setup and hold time for every single one must be checked. One could imagine a simulation 
of all the paths on a netlist with parasitics (capacitors and resistors from layout) to check the delays, but there are so many combinations that the simulation time becomes unpractical. 

Static Timing Analysis (STA) is a light-weight way to check all the paths. For the STA we make a model of the delay in each cell (captured in a liberty file), the setup/hold times of all flip-flops, wire propagation delays, clock frequency (or period), and the variation in the clock frequency. The process, voltage, temperature variation must also be checked for all components, so the number of liberty files can quickly grow large. 

For an analog designer the constraints from digital will tell us what's the maximum frequency we can have at any point in time, and what is the maximum cycle-to-cycle variation in the period.

-->

![fit](../media/logic_tikz.pdf)

<!--pan_doc:
<sub>Figure 2: Synchronous logic: flip-flops capture the data on the clock edge, with combinatorial logic (blue cloud) between register stages</sub>
-->

---

#[fit] PLL

<!--pan_doc:

PLL, or it's cousins FLL and DLL are really cool. A PLL is based on the familiar concept of feedback, shown in the figure below. As long
as we make $H(s)$ infinite we can force the output to be an exact copy of the input. 

-->

---

![fit](../media/l10_fb_tikz.pdf)

<!--pan_doc:
<sub>Figure 3: Feedback loop where an infinite gain H(s) forces the output to be an exact copy of the input</sub>
-->

---

<!--pan_doc:

## Integer PLL

For a frequency loop the figure looks a bit different. If we want a higher output frequency we can divide the frequency by a number (N) 
and compare with our reference (for example the 32 MHz reference from the crystal oscillator). 

We then take the error, apply a transfer function $H(s)$ with high gain, and control our oscillator frequency. 

If the down-divided output frequency is too high, we force the oscillator to a lower frequency. If the down-divided output frequency
is too low we force the oscillator to a higher frequency. 

If we design the $H(s)$ correctly, then we have $f_o = N \times f_{in}$

-->

![fit](../media/l10_freq_fb_tikz.pdf)

<!--pan_doc:
<sub>Figure 4: Integer PLL: the oscillator output is divided by N and compared to the reference, giving an output frequency N times the reference</sub>
-->

---

<!--pan_doc: 
Sometimes you want a finer frequency resolution, in that case you'd add a divider on the reference and get $f_o = N \times \frac{f_{in}}{M}$.. 

-->

![fit](../media/l08_pll_m_tikz.pdf)

<!--pan_doc:
<sub>Figure 5: Integer PLL with an additional divide-by-M on the reference for finer frequency resolution</sub>
-->

---

<!--pan_doc: 

## Fractional PLL

Trouble is that dividing down the input frequency will reduce your loop bandwidth, as the low-pass filter needs to be about 1/10'th of the reference frequency. As such, the PLL will respond slower to a frequency change.

We can also use a fractional divider, where we swap between two, or more, integers in a sigma-delta fashion in the divider. 

-->

![fit](../media/l08_pll_sd_tikz.pdf)

<!--pan_doc:
<sub>Figure 6: Fractional PLL where a sigma-delta modulator switches the feedback divider between integer values</sub>
-->

---

<!--pan_doc:

## Modulation in PLLs

From your signal processing, or communication courses, you may recognize the equation below. 

-->


$$ A_m(t) \times cos\left( 2 \pi f_{carrier}t + \phi_{m}(t)\right)$$


<!--pan_doc:

The $A_m$ is the amplitude modulation, while the $\phi_m$ is the phase modulation. Bluetooth Low Energy is constant envelope, so the $A_m$ is a constant. The phase modulation is applied to the carrier, but how is it done?

One option is shown below. We could modulate our frequency reference directly. That could maybe be a sigma-delta divider on the reference, or directly modulating the oscillator. 

-->


---

![fit](../media/l08_pll_mod_tikz.pdf)

<!--pan_doc:
<sub>Figure 7: Modulating the PLL by adding the modulation signal directly to the frequency reference</sub>
-->


---

<!--pan_doc:

Most modern radios, however, will have a two-point modulation. The modulation signal is applied to the VCO (or DCO), and the opposite signal is applied to the feedback divider. As such, the modulation is not seen by the loop. 

-->

![fit](../media/l08_pll_2mod_tikz.pdf)

<!--pan_doc:
<sub>Figure 8: Two-point modulation: the modulation is applied to the oscillator and the opposite signal to the sigma-delta feedback divider, so the loop does not see it</sub>
-->


---


#[fit] PLL Example

---


<!--pan_doc:

I've made an example [PLL](https://github.com/wulffern/rey_pll_sky130a) that you can download and play with. I make no claims that 
it's a good PLL. But it does give you a starting point.

A PLL can consist of a oscillator (REY\_PLL\_ROSC) that generates our output frequency. A divider (REY\_PLL\_DIVN) that generates a feedback frequency that we can compare to the reference. A Phase and Frequency Detector (REY\_PLL\_PFD) and a charge-pump (REY\_PLL\_CP) that model the $+$, or the comparison function in our previous picture. And a loop filter (REY\_PLL\_LPF) that is our $H(s)$.

Follow the loop clockwise from the reference in the figure below. The reference is 8 MHz, the divider divides by 64, so the loop settles when the output is 512 MHz. The last block, REY\_PLL\_CTRL, is not a part of the loop. It starts the PLL, and it can hold the control voltage at either supply so we can measure the oscillator alone.

-->

![fit](../media/l08/reypll_top_tikz.pdf)

<!--pan_doc:
<sub>Figure 9: The REY\_PLL example with phase-frequency detector, charge pump, loop filter, ring oscillator and divide-by-64 feedback. UP sinks current and DN sources it, since a higher control voltage gives a lower frequency</sub>
-->

---

<!--pan_skip: -->

#[fit]PLLs need calculation!

 \#noCowboyDesign



---

<!--pan_doc:

Read any book on PLLs, talk to any PLL designer and they will all tell you the same thing. **PLLs require calculation**. You must 
setup a linear model of the feedback loop, and calculate the loop transfer function to check the stability, and the loop gain. 
**This is the way!** (to quote Mandalorian).

But how can we make a linear model of a non-linear system? The voltages inside a PLL must be non-linear, they are clocks. A PLL is not linear 
in time-domain!

I have no idea who first thought of the idea, but it turns out, that one can model a PLL as a linear system if one consider the phase of the voltages inside the PLL, especially when the PLL is locked (phase of the output and reference is mostly aligned). Where the phase is defined as

-->



$$ \phi(t) = 2 \pi \int_0^t f(\tau) d\tau$$

---

<!--pan_doc:

As long as the bandwidth of the $H(s)$ is about $\frac{1}{10}$ of the reference frequency, then the linear model below holds (at least is good enough).

The phase of our input is $\phi_{in}(s)$, the phase of the output is $\phi(s)$, the divided phase is $\phi_{div}(s)$ and the phase error is $\phi_d(s)$. 

The $K_{pd}$ is the gain of our phase-frequency detector and charge-pump. The $K_{lp}H_{lp}(s)$ is our loop filter $H(s)$. 
The $K_{osc}/s$ is our oscillator transfer function. And the $1/N$ is our feedback divider. 

-->


![left fit](../media/l10_pll_sm_tikz.pdf)

<!--pan_doc:
<sub>Figure 10: Linear phase-domain model of the PLL with phase-detector gain, loop filter, oscillator integrator and 1/N feedback divider</sub>
-->

## Loop gain

<!--pan_doc:

The loop transfer function can then be analyzed and we get.

-->


$$ \frac{\phi_d}{\phi_{in}} = \frac{1}{1 + L(s)}$$ 


$$ L(s) = \frac{ K_{osc} K_{pd} K_{lp} H_{lp}(s) }{N s} $$


<!--pan_doc:

Here is the magic of PLLs. Notice what happens when $s = j\omega = j 0$, or at zero frequency. If we assume that $H_{lp}(s)$ is a low pass filter, then $H_{lp}(0) = \text{constant}$. The loop gain, however, will have a $L(0) \propto \frac{1}{0}$ which approaches infinity at 0. 

That means, we have an infinite DC gain in the loop transfer function. It is the only case I know of in an analog design where we can actually have infinite gain. Infinite gain translates to infinite precision.

If the reference was a Rubidium oscillator we could generate any frequency with the same precision as the frequency of the Rubidium oscillator. Magic. 

For the linear model, we need to figure out the factors, like $K_{osc}$, which must be determined by simulation.

-->


---

## Controlled oscillator

<!--pan_doc:

The gain of the oscillator is the change in output frequency as a function of the change of the control node. For a voltage-controlled oscillator (VCO) we could sweep the control voltage, and check the frequency. The derivative of the f(V) would be proportional to the  $K_{vco}$.

The control node does not need to be a voltage. Anything that changes the frequency of the oscillator can be used as a control node. There 
exist PLLs with voltage control, current control, capacitance control, and digital control. 

For the REY\_PLL\_ROSC the control node is the gate of two PMOS transistors, $V_{CTRL}$. In the figure below, look at how the current gets to the ring.

-->

$$K_{osc} = 2 \pi\frac{ df}{dV_{cntl}}$$



![right fit](../media/l08/reypll_ring_tikz.pdf)

<!--pan_doc:
<sub>Figure 11: The ring oscillator in REY\_PLL\_ROSC. Seven inverters share one supply, $V_S$, which is fed by 24 equal current mirror units. The numbers are the units in each branch. The weak transistor is four transistors in series</sub>

An inverter charges the next one with the current it gets, so the frequency is set by the current. One third of the current is fixed, and $V_{CTRL}$ can only take away the rest. The oscillator then never stops, and the range, and with it $K_{osc}$, is limited.

The strong and the weak transistor turn off at different voltages. That spreads the change over most of the control range, and keeps $K_{osc}$ between 200 MHz/V and 420 MHz/V over the corners.

A high $V_{CTRL}$ turns the PMOS off. We get less current and a lower frequency, so $K_{osc}$ is negative. The loop does not care, as long as we remember to turn the charge pump around.

Something else must then set the frequency, and that is the bias circuit below. Look for the transistor $MN_1$ and the resistor ladder. They share the node $V_G$, so the current is $I = V_{GS}/R$.
-->

---

![fit](../media/l08/reypll_bias_tikz.pdf)

<!--pan_doc:
<sub>Figure 12: The bias of the oscillator, $I = V_{GS1}/R$. The trim bits short parts of the resistor. The dashed box is the start-up circuit</sub>

The resistor changes from wafer to wafer, and so do the transistors. The three trim bits short parts of the resistor, so each chip can choose the current that puts the frequency where we want it.

If there is no current in the loop, then $V_G$ is zero, and the loop is happy to stay there. The inverter in the dashed box sees the low $V_G$ and turns on a transistor that pulls current until the loop runs on its own.
-->

---


### [REY\_PLL\_SKY130A/sim/REY\_PLL\_ROSC/](https://github.com/wulffern/rey_pll_sky130a/tree/main/sim/REY_PLL_ROSC)

<!--pan_doc:

I simulate the ring oscillator in ngspice with a transient simulation and get the oscillator frequency as a function of voltage. 

**tran.spi**, for one trim code
```spice
let v_act = 1.8
while v_act ge -0.01
alter VCT v_act
tran 10p 200n
meas tran vctrl avg v(VCTRL)
meas tran tpd trig v(CK) val='0.9' td=100n rise=1
+ targ v(CK) val='0.9' td=100n rise=11
let v_act = v_act - 0.6
end
```

The measurement counts ten periods, so the frequency is `10/tpd`. The $K_{osc}$ is the slope where the loop will operate, and not the average over the whole curve

```python
    df = df.sort_values("vctrl", ascending=False)
    f = 10/df["tpd"]
    kvco = np.interp(512e6, f, np.gradient(f, df["vctrl"]))
```

Below I've made a plot of the oscillation frequency, with a finer step in the control voltage. The typical corner is on the left, and the process corners on the right. Compare the black line to the dashed line, and look at where each curve crosses 512 MHz.

-->

![fit](../media/rey_pll_kvco_tikz.pdf)

<!--pan_doc:
<sub>Figure 13: Ring-oscillator frequency versus control voltage. Left: the typical corner, schematic and extracted layout. Right: the extracted layout in five process corners at 27 C, each with its own trim code</sub>

The black line is the oscillator with the capacitance of the wires, and the dashed line is without. The wires take almost half of the speed: the fastest frequency is 680 MHz with them, and 1190 MHz without. At 512 MHz all the corners are on the steep part of the curve.

**The $K_{osc}$ in the loop must come from the extracted layout.**

At 512 MHz the slope is about $-300$ MHz/V in the typical corner.

Look at how far down the black line goes. Close to VDD only the fixed current is left, and the frequency stops at half of the maximum. In a simulation of the schematic the ring gets 53 $\mu$A when $V_{CTRL}$ is at ground, and 23 $\mu$A when it is at VDD. That is less than half the current, so why is the frequency not less than half?

The answer is $V_S$. With less current $V_S$ falls from 1.39 V to 1.19 V, and an inverter with a lower swing needs less charge to switch. The frequency follows $I/V_S$, and not $I$ alone.

The right plot shows why we need the trim codes. With them, all the corners cross 512 MHz with $V_{CTRL}$ between 0.82 V and 0.96 V. That is at 27 C, and temperature moves the crossing too, so there must be room on both sides. The curves are flat close to VDD, and where the curve is flat there is no $K_{osc}$, and no loop.
-->

---

## Phase detector and charge pump

<!--pan_doc:

The two blocks compare our reference clock to our feedback clock, and produce an error signal. The gain of the pair is the average current fed into the loop filter per radian of phase error, and it is worth deriving once because the $2\pi$ looks arbitrary until you do.

The phase-frequency detector turns a phase error into a pulse width. If the feedback clock arrives late by a phase $\Delta\phi$, the UP output is high for the fraction $\Delta\phi/2\pi$ of the reference period, because a full period is $2\pi$ of phase. During that pulse the charge pump delivers its full current $I_{cp}$, and for the rest of the period it delivers nothing. The average current into the filter is therefore

$$ \overline{I} = I_{cp}\frac{\Delta\phi}{2\pi} $$

and the gain, being average current per radian, is what is left when you divide by $\Delta\phi$:

-->


$$ K_{pd} = \frac{I_{cp}}{2 \pi} $$

<!--pan_doc:

Two things follow that are easy to miss. The gain does not depend on the reference frequency, because both the pulse width and the period scale together. And it is the *average* current that the loop filter sees, which is only a fair description if the filter is slow compared with the reference — the same assumption that let us draw a linear model in the first place.

-->



<!--pan_doc:

In the phase-frequency detector below, follow what happens when CK\_REF comes before CK\_FB. UP goes high at the edge of CK\_REF, and DN goes high at the edge of CK\_FB. Then both are high, and both are reset.

-->

![left fit](../media/l08/reypll_pfd_tikz.pdf)

<!--pan_doc:
<sub>Figure 14: The phase-frequency detector REY\_PLL\_PFD. Two flip-flops with D high, one clocked by CK\_REF and the other by CK\_FB. When both outputs are high the two are reset, and the pulse width that is left is the time between the edges</sub>

The flip-flop must not leave reset while its clock is high. The boxes marked "hold" keep each flip-flop in reset until its clock is low again.

The charge pump turns the pulses into charge. UP means that the oscillator is too slow, so UP must lower $V_{CTRL}$. In most text books you'll find it the other way around.

-->

![right fit](../media/l08/reypll_cp_tikz.pdf)

<!--pan_doc:
<sub>Figure 15: The charge pump REY\_PLL\_CP. UP sinks current from $V_{CTRL}$, DN sources it. Three small transistors that park $V_{CTRL}$ when the loop is off, and help it at power up, are not drawn</sub>

The bias $V_{BP}$ comes from the oscillator, and the charge pump makes about 1.4 $\mu$A from it. A chip that needs more current in the oscillator also gets more current in the charge pump.

Look at where the switches are. They are at the supplies, and the current sources are next to $V_{CTRL}$. A current source then stands between each switch and $V_{CTRL}$, and keeps most of the charge from the switch away from the filter.

The two extra transistors to the left are switches that are always on. A current mirror copies best when both sides look the same, so the side with the diode has the same switches as the side that is switched.
-->

---

## Loop filter

<!--pan_doc:

In the book you'll find a first order loop filter, and a second order loop filter. Engineers are creative, so you'll likely find other loop filters in the literature.

I would start with the "known to work" loop filters 
before you explore on your own. 

If you're really interested in PLLs, you should buy [Design of CMOS Phase-Locked Loops](https://www.amazon.com/Design-CMOS-Phase-Locked-Loops-Architecture/dp/1108494544) by Behzad Razavi. 

The filter connects to VDD, and not to ground. The control device is a PMOS with its source close to VDD, so when VDD moves, the gate should move with it.

There are eight equal unit cells in the filter, each with four resistors under a capacitor. The resistors of six cells are in series, and make $R$. The resistors of the other two are not used, since a larger $R$ moves the crossing of the loop gain closer to the second pole. Seven of the capacitors are $C_1$, and the last one is split between $C_1$ and $C_2$.

$C_2$ is 0.33 pF, and the capacitor we draw is only 0.15 pF of that. The rest is the gates of the oscillator, the wires, and the resistor. Some of $C_2$ is always there, whether you draw it or not.

-->

 
$$ K_{lp}H_{lp}(s)= K_{lp}\left(\frac{1}{s} + \frac{1}{\omega_z}\right) $$

$$ K_{lp}H_{lp}(s) = \frac{1}{s(C_1 + C_2)}\frac{1 + s R C_1}{1 +
sR\frac{C_1C_2}{C_1 + C_2}}$$


![right fit](../media/l08/reypll_lpf_tikz.pdf)

<!--pan_doc:
<sub>Figure 16: The loop filter REY\_PLL\_LPF. $R$ is 24 units in series, about 360 k$\Omega$. In the layout $C_1$ is 3.9 pF and $C_2$ is 0.33 pF</sub>
-->

---

## Divider 

<!--pan_doc:


The divider is modelled as 

-->

$$ K_{div} = \frac{1}{N}$$


![right fit](../media/l08/reypll_divn_tikz.pdf)

<!--pan_doc:
<sub>Figure 17: The feedback divider REY\_PLL\_DIVN: six flip-flops wired as toggles, each clocking the next, dividing CK by 64 to make CK\_FB</sub>
-->


---
[.column]


## Loop transfer function

<!--pan_doc:

With the loop transfer function we can start to model what happens in the linear loop. What is the phase response, and what is the gain response. 

-->

$$ L(s) = \frac{ K_{osc} K_{pd} K_{lp} H_{lp}(s) }{N s} $$

[.column]


### Python model

<!--pan_doc:

I've made a python model of the loop, you can find it at
-->
[aic2027/ex/rey\_pll\_loop.py](https://github.com/wulffern/aic2027/blob/main/ex/rey_pll_loop.py)

<!--pan_doc:

There is also a model of another PLL, SUN\_PLL, that you can play with in the browser, and a jupyter notebook with more on the phase/frequency detector and the charge pump.

-->

[SUN\_PLL interactive](https://wulffern.github.io/aic2027/assets/examples/pll.html) - [sun\_pll\_sky130nm/jupyter/pfd](https://github.com/wulffern/sun_pll_sky130nm/blob/main/jupyter/pfd.ipynb)


---

<!--pan_doc:

Below is a plot  of the loop gain, and the transfer function from input phase to divider phase. 

We can see that the loop gain at low frequency is large, and proportional to $1/s$. As such, the phase of the divided down feedback clock is the same as our reference. 

The closed loop transfer function $\phi_{div}/\phi_{in}$ shows us that the divided phase at low frequency is the same as the input phase. Since the phase is the same, and the frequency must be the same, then we know that the output clock will be N times reference frequency.

The loop gain crosses 0 dB at 0.31 MHz with 58 degrees of phase margin. In the worst corner it is 48 degrees.

Look at where the phase has its maximum. It is between the zero of the filter at 0.11 MHz, and the second pole at 1.4 MHz, and the loop gain crosses 0 dB close to it. The loop gain is proportional to $I_{cp}$, so it is the small pump current that keeps the crossing there. More current moves the crossing up in frequency, past the maximum, and the phase margin gets smaller.

The $I_{cp}$ in the loop gain is 1.2 $\mu$A, although the charge pump gives 1.4 $\mu$A when it is on. Close to lock the pulses are short, and each pulse must first charge the nodes between the transistors before any current gets to the filter.

Check the plot against the assumption we made for the linear model. The reference frequency is 8 MHz, and the loop gain crosses 0 dB at less than a twentieth of that.

A PLL with a poor phase margin can still lock in a transient simulation. **A PLL that locks is not the same as a PLL that is stable enough.** That is what the calculation is for.

-->

![fit](../media/rey_pll_loop_tikz.pdf)

<!--pan_doc:
<sub>Figure 18: Magnitude and phase of the loop gain, with the values from the extracted layout. The dashed line marks where the loop gain crosses 0 dB</sub>
-->

---

<!--pan_doc:

The top testbench for the PLL is [tran.spi](https://github.com/wulffern/rey_pll_sky130a/blob/main/sim/REY_PLL/tran.spi).

I power up the PLL and wait for the output clock to settle. In the plot below, compare the first 3 microseconds to what comes after.

-->

![fit](../media/rey_pll_lock_tikz.pdf)

<!--pan_doc:
<sub>Figure 19: Simulated control voltage and output frequency from power-up, on the extracted layout at the typical corner. It is within 0.5 % of 512 MHz after 6 microseconds</sub>

The control voltage starts at VDD, where the oscillator is slowest. The phase detector sees that the oscillator is too slow, and the charge pump pulls $V_{CTRL}$ down with a pulse every reference period. The steps are large, since 1.4 $\mu$A in 360 k$\Omega$ is 0.5 V.

For the first 3 microseconds the frequency goes up and down. The frequency is wrong, so the phase error grows, and the pulses get longer. When the phase error passes a full period the phase detector starts from zero again, and the pulses are short. That is a cycle slip, and you can count four of them in the plot.

Then the frequency passes 512 MHz, goes up to 541 MHz, and comes back.

The phase margin tells us something about the end of the plot, but nothing about the cycle slips. The linear model is only valid close to lock.

The control voltage never gets completely quiet. The charge pump delivers a short pulse every reference period, so the oscillator gets a kick 8 million times a second. In the spectrum of the clock you'll find it as a spur 8 MHz away from the carrier. Here it moves $V_{CTRL}$ by 4 mV peak to peak.

The PLL locks in all five process corners, at -40 C and 125 C, and at 1.7 V and 1.9 V. The slowest takes 7.3 microseconds, and the largest ripple is 5.2 mV.

You can find the schematics, layout, testbenches, python script etc at [REY\_PLL\_SKY130A](https://github.com/wulffern/rey_pll_sky130a).

Below is the layout of the PLL. The oscillator is to the left, with the bias at the top, the current mirrors below, and the ring next to them. The loop filter fills the right side, even with a $C_1$ of only 3.9 pF. Look for the eight unit cells, and the one that is split in two. The red lines under the capacitors are the poly resistors.

The ring is small, and it stands alone. The wires between the inverters decide how fast it is, so the inverters are in one column, in an order where no wire is longer than two inverters.

The current mirrors are 32 equal transistors. The ones that belong to the same current are spread out, so that all the currents have the same centre. If the threshold voltage changes from the left side to the right side, then it changes the same for all of them. The transistors at the ends of the columns are dummies, so the ones we use all have the same neighbours.

-->

---

![fit](../media/rey_pll_layout.png)

<!--pan_doc:
<sub>Figure 20: Layout of REY\_PLL, 130 $\mu$m by 96 $\mu$m. Poly is red, diffusion is under it, and the other colours are metal</sub>
-->

---

# Summary
<!--pan_doc:

The one-page version of this chapter:

-->

- Everything on the chip wants a clock, and every clock is a compromise between frequency accuracy (ppm), phase noise and power
- A crystal gives the accurate reference; the PLL multiplies it up to the frequency the system needs
- PFD turns phase error into pulse width, the charge pump into charge, the loop filter into a control voltage, the oscillator into frequency, and the divider closes the loop
- The type-II loop needs its zero: C1 sets the zero with R, C2 cleans the ripple, and the loop bandwidth balances reference noise against VCO noise
- Inside the bandwidth the PLL follows the reference; outside, the oscillator is on its own - phase noise plots read exactly that way
- REY_PLL is the whole story in five schematics: ROSC, PFD, charge pump, loop filter, divider
- The wires take almost half of the speed of the oscillator, so $K_{osc}$ must come from the extracted layout

---

# Would you like to know more?

<!--pan_doc:

Back in 2020 there was a Master student at NTNU on PLL. I would recommend looking at that 
thesis to learn more, and to get inspired [Ultra Low Power Frequency Synthesizer](https://ntnuopen.ntnu.no/ntnu-xmlui/handle/11250/2778127).


A Low Noise Sub-Sampling PLL in Which Divider Noise is Eliminated and PD/CP Noise is Not Multiplied by N2 [@gao09]


All-digital PLL and transmitter for mobile phones [@staszewski05]


A 2.9–4.0-GHz Fractional-N Digital PLL With Bang-Bang Phase Detector and 560-fsrms Integrated Jitter at 4.5-mW Power [@tasca11]

Pictures by Carsten, Written by model, Approved by Carsten

-->


---

<!--pan_skip: -->

## [REY\_PLL\_SKY130A](https://github.com/wulffern/rey_pll_sky130a)


---



#[fit] Thanks!


