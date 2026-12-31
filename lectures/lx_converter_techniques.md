footer: Carsten Wulff 2027
slidenumbers:true
autoscale:true
theme:Plain Jane,1
date: 2027-04-24

<!--pan_skip: -->

# TFE4188 - Lecture X
# Converter Techniques

<!--pan_title: Converter Techniques -->

<!--pan_author: Written by Claude (Anthropic) -- ideas by Carsten~Wulff -->

<!--pan_doc:

**Keywords:** Interpolation, Folding, Subranging, SAR, Pipeline, Auto-zero, Averaging, Redundancy, Segmentation, DEM, Calibration, CLS, CBSC, Bottom Plate Sampling, Bootstrapping, MASH, CT SD, Incremental, Dual Slope, VCO ADC, FDSM, TDC, Interleaving, Chopping, Return to Zero, Bridge Capacitor, Dither, Excess Loop Delay, Floating Point, IF Sampling, Split Capacitor Array, Two Bits per Step, Replica Switch, Background Calibration, Direct Charge Transfer, Noise Coupling, Quadrature SD, Comb Filter, Charge Balancing, Switched Current, Substrate Noise, Leakage, Code Density Test

-->

---

<!--pan_skip: -->

# Goal

Know which problem each converter technique addresses

Know the cost and the limitations of each technique

---

<!--pan_doc:

# Why

Each technique in this chapter addresses a specific problem: an offset in a comparator, mismatch between capacitors, finite gain in an amplifier.

Each technique also has a cost, such as an extra clock phase, more noise or more digital logic. Several of the later techniques address the cost of an earlier one.

Most of the references are from 1972 to 2010.

Variants and related techniques are listed in tables at the end of the chapter.

The techniques are sorted by problem, not by converter architecture. Each one is described with

- **Problem:** the error or limitation
- **Solution:** the circuit that addresses it
- **Comments:** cost, limitations and later developments

The theory for quantization, oversampling and noise-shaping is in [Oversampling
and Sigma-Delta ADCs](https://analogicus.com/aic2027/oversampling_and_sigma-delta_adcs).
How switched-capacitor circuits work is in [Switched-Capacitor
Circuits](https://analogicus.com/aic2027/switched-capacitor_circuits).

-->

<!--pan_doc:

| The problem | The techniques |
|:---|:---|
| Number of comparators | Interpolation, capacitive interpolation, folding, serial folding stages, folding before the flash, tracking, subranging, shared coarse and fine comparators, charge redistribution, charge-balance comparator, comparator tree, two capacitors, pipelining |
| Successive approximation | Split capacitor array, two bits per step, one-sided overrange, two comparator noise levels, common-mode independent sampling |
| Comparator errors | Auto-zero, background auto-zero, sign-bit feedback, coarse and fine comparator, averaging, random swapping of comparator inputs, redundancy, bubbles and metastability, overdrive recovery, inductive load in the latch, time-domain comparator, twin encoders |
| Drift and flicker noise | Chopping, system-level chopping, fractal chopping, noise-shaped chopping clock |
| Element mismatch | Segmentation, cascaded resistor strings, interpolation with a constant number of cycles, MOS transistor ladder, switching order, geometric averaging, trimming, dynamic element matching of currents, element rotation, element rotation with two pointers, noise-shaped segmentation, sign-magnitude currents, current copying, trimming a source in use, semi-digital filter, time and capacitor multiplexing, pulse-width output, digital calibration, split ADC, self-configured capacitors, mismatch noise cancellation |
| Calibration during conversion | Calibration queue, skip-and-fill, slow reference ADC, signal-dependent dither |

| The problem | The techniques |
|:---|:---|
| DAC switching errors | Switch driver crossing point, sampled drive signals, data multiplexing, cascoded current source, return to zero, dual return to zero, hold during the transition, oscillating current pulse, asynchronous sample clock, parallel-path DAC, nonlinear DAC for a sine |
| Supply and ground resistance | Local current references, ground current cancellation |
| DAC output stage | Direct charge transfer, DAC output inside the loop |
| Capacitor non-idealities | Bridge capacitor, voltage coefficient cancellation, series-compensated MOS capacitors, dielectric relaxation |
| Processes without linear capacitors | Switched-current memory, two-step current memory, charge-domain conversion |
| Gain-of-two accuracy | Transformer, reference refreshing, error averaging, commutated feedback capacitor, reference feedforward |
| Amplifier power and gain | Amplifier sharing, signal polarity inversion, correlated level shifting, auto-zeroed integrator, open-loop amplifiers, comparator-based circuits, inverters and ring amplifiers, pseudo-differential amplifiers, dynamic biasing, bias current from the clock, range scaling |
| Switch non-idealities | Bottom plate sampling, bootstrapping, replica switch bridge, switched-opamp, switched-RC, bias current at the virtual ground, opamp reset |
| Sampling front end | Matched sampling paths, comparison on the held sample, precharged sample-and-hold, input common-mode cancellation, charge reset |

| The problem | The techniques |
|:---|:---|
| Quantization noise | Cascading (MASH), multibit quantizer in the last stage, pipeline outside the loop, truncation of the feedback word, noise coupling, continuous-time loops, capacitor DAC with switched resistor, pulse-width modulated feedback, passive loop filter, incremental and extended counting, bandpass, quadrature sigma-delta, data-dependent DAC exchange, double-delay resonator, resonator tuned as an oscillator, flux quantum feedback, noise-shaped SAR, multistage comb filter |
| Sigma-delta stability and tones | Input feedforward, loop delay compensation, local overload feedback, mixed analog and digital integrator, dither |
| Time-domain conversion | Slopes, coarse and fine slopes, charge balancing, dual-ramp DAC, voltage-to-frequency conversion, frequency delta-sigma modulation, two flip-flops and an XOR, multi-phase quantizer, VCO linearization, VCO inside a loop, time residue conversion, vernier delay line, passive interpolation of delays, time amplifier, asynchronous sigma-delta, level-crossing conversion |
| Conversion rate | Double sampling, fully floating sampling capacitor, noise transfer function zero at half the sample rate, self-timing, clock-less pipeline, interleaving, one sampling switch for all channels, clock edge reassignment, random chopping of the channel offset, parallel modulators with Hadamard modulation, interleaved modulator with one set of integrators, look-ahead decision, pipelined oversampling, optically triggered sampling |
| Input and reference loading | Rough and fine charging, kickback cancellation, threshold inside the comparator, distributed track-and-hold, predistorted references, shared input and reference capacitor |
| Dynamic range | Floating-point conversion, variable full-scale, logarithmic conversion, filter inside the loop |
| Noise from digital circuits | Quiet zones for sampling, supply noise copied to the gate |
| Temperature, leakage and radiation | Constant power on the chip, differential leakage cancellation, cascaded sampling, bias with equal gate-source voltage |
| Integration of front-end functions | Mixer at the virtual ground, mixer inside the loop, FIR filter in the sampling network, sensor in the loop, RMS conversion, high-impedance input integrator |
| Equalization in the converter | Partial analog equalizer, decision feedback inside a pipeline |
| Many channels on one chip | Shared ramp and counter, merging pipelines |
| Power scaling with sample rate | Power cycling, reconfigurable converter |
| Testing | Code density test |

-->

---

<!--pan_skip: -->

![fit](../media/dct_problems_tikz.pdf)

---

#[fit] Number of comparators

<!--pan_doc:

A flash ADC compares the input to all levels at once. For $N$ bits it needs $2^N - 1$ comparators, which is 255 for eight bits [@Peterson79].

Each added bit doubles the area, the power and the input capacitance. The techniques in this section reduce the number of comparators.

-->

---

<!--pan_doc:

## Interpolation

**Problem:** Each level has its own preamplifier, and all of them load the input

The preamplifier in a comparator has larger input transistors than the latch, and sets the input capacitance. With one preamplifier per level, the input of an 8-bit flash is loaded by 255 of them.

**Solution:** Generate intermediate levels with resistors between preamplifiers

The outputs of two neighbouring preamplifiers have zero crossings at two neighbouring references. The voltage halfway between their outputs has a zero crossing halfway between the references. A resistor string between the outputs gives a tap at this voltage. The latch on the tap decides at a level that has no preamplifier and no reference [@Grift87].

![inline](../media/dct_average_tikz.pdf)

<sub>Figure 1: Three preamplifiers in a flash ADC. The resistor string (red) makes the levels halfway between the references, and also averages the offset of the preamplifiers</sub>

**Comments:** Halves the number of preamplifiers. The number of latches is unchanged

Both preamplifiers must be in their linear range at the zero crossing of the tap. Interpolation can therefore only be used between references that are close.

The string resistance and the input capacitance of the latches give an RC delay that is different for the taps and the ends.

-->

---

<!--pan_skip: -->

## Interpolation

![right fit](../media/dct_average_tikz.pdf)

<sub>Every level loads the input</sub>

Resistors make the levels between

---

<!--pan_doc:

## Capacitive interpolation

**Problem:** A resistor string between preamplifiers loads them, and has an error at the ends

The resistors must be small at high speed, so they are difficult to drive [@Flynn96]. At the ends of the string a preamplifier has neighbors on one side only. Extra preamplifiers outside the range are used to keep the ends linear [@Sandner05].

**Solution:** Couple two preamplifiers to the next stage with one capacitor each

Kusumoto used inverters with a switch from output to input [@Kusumoto93]. In $\phi_2$ the first stage amplifies. The second stage is shorted, and its input capacitors sample the outputs of the first stage.

The middle inverter in the second stage has two equal capacitors, one from each neighbor. It sees the mean of the two signals, and switches halfway between the two references. Unequal capacitors give other levels.

![inline](../media/dct_capinterp_tikz.pdf)

<sub>Figure 2: Capacitive interpolation between two inverters. The two red capacitors give a third level without a reference. Inspired by [@Kusumoto93] and [@Sandner05]</sub>

**Comments:** The input capacitance of the next stage divides the signal

The capacitors also store the offset, so the same clock phase is used for auto-zero and interpolation.

A gain difference between the two inverters moves the level. According to Kusumoto a difference of 50 % gives a DNL of 0.2 LSB.

Sandner used several stages of capacitive interpolation in a 6-bit flash. Two reference voltages were sufficient, and there was no resistor ladder [@Sandner05].

-->

---

<!--pan_skip: -->

## Capacitive interpolation

![right fit](../media/dct_capinterp_tikz.pdf)

<sub>A resistor string loads the preamplifiers</sub>

Capacitors make the level between

---

<!--pan_doc:

## Folding

**Problem:** Most latches in a flash give no information about the input

In a flash, only the comparators with a reference close to the input resolve the code. The ones below are all one, and the ones above are all zero.

**Solution:** Use the same latch for several levels

Differential pairs with different references are connected to the same load, with the outputs of every second pair crossed. When the input increases, the output goes up, down and up again. One latch on the output then decides at three input levels [@Fiedler79] [@Plassche88].

A coarse ADC with few comparators runs in parallel, and determines which fold the input is in.

![inline](../media/dct_folding_tikz.pdf)

<sub>Figure 3: Folding amplifier. The output of the middle pair is crossed (red), so the differential output has three zero crossings and one latch covers three levels</sub>

**Comments:** The folded signal has a higher bandwidth than the input

With a folding factor of eight, a full-scale input gives eight periods at the output. The bandwidth at the folding node limits the input frequency. Nauta used a transresistance amplifier to keep the impedance of that node low [@Nauta95].

Folding reduces the number of latches, not the number of input pairs. Interpolation reduces the number of input pairs. Van de Plassche combined the two in an 8-bit converter [@Plassche88].

The folded signal is rounded at the top, where the gain is low. Van de Grift used two folded signals with 90 degrees phase shift, and used the one that is in its linear region [@Grift84].

The current in a resonant tunneling diode is a folding function of voltage. Wei used this to fold without differential pairs [@Wei93].

The coarse and the fine ADC must agree on when the input enters a new fold. If they do not, the output has an error of one fold. Redundancy, described under comparator errors, corrects this.

-->

---

<!--pan_skip: -->

## Folding

![right fit](../media/dct_folding_tikz.pdf)

<sub>Most latches give no information</sub>

One latch decides several levels

---

<!--pan_doc:

## Serial folding stages

**Problem:** The number of comparators in a flash doubles for each bit

A 5-bit flash has 31 comparators and a resistor ladder.

**Solution:** Connect folding stages in series, with one comparator per stage

Each stage finds the sign of its input, which is one bit. The same stage folds the input around zero, and centers the result. With $V_0 = V_{in}$, the output of a stage is

$$ V_{k+1} = \frac{V_R}{2^{k+1}} - |V_k| $$

The next stage sees a signal with twice as many zero crossings. $N$ bits need $N$ comparators, and there is no DAC. The bits are a Gray code, since they change one at a time. Moreland used three converters of this type in a 14-bit ADC [@Moreland00].

![inline](../media/dct_magamp_tikz.pdf)

<sub>Figure 4: Four bits from three folding stages and one comparator. To the left of each stage is its input against $V_{in}$, with the folded signals in red, and to the right the bit it gives. Inspired by [@Moreland00]</sub>

**Comments:** The amplitude is halved in each stage

The folding stage in [@Moreland00] was made of differential pairs and emitter followers, and had no gain. The corner of the fold was rounded, with an error of 18 mV at an input range of 2 V. The rounding and the loss of amplitude limited the converter to about 5 bits.

The signal passes through all the stages before the bits are latched. The delay is the sum of the delays of the stages.

-->

---

<!--pan_skip: -->

## Serial folding stages

![right fit](../media/dct_magamp_tikz.pdf)

<sub>Comparators double for each bit</sub>

One folding stage per bit

---

<!--pan_doc:

## Folding before the flash

**Problem:** A folding converter has as many input pairs as a flash

A folding amplifier is only linear in a part of its range. Several folding amplifiers with shifted references are therefore used in parallel. The number of latches is reduced, but the number of input stages and the input capacitance are not [@Nagaraj99].

**Solution:** Find the sign of the sample, and swap the two input wires if it is negative

The differential input is sampled. One comparator finds the sign, which is the MSB. The sign controls four switches in front of the flash. The flash always sees a positive voltage, so it needs half the number of comparators [@Nagaraj99].

Verbruggen used no amplifier. The swap switches connect the sampling capacitor to the input capacitance of the flash. A 5-bit converter then had 16 comparators in place of 31 [@Verbruggen09].

![inline](../media/dct_foldfront_tikz.pdf)

<sub>Figure 5: One folding stage in front of a flash. The swap switches and the folded characteristic are red. Inspired by [@Nagaraj99] and [@Verbruggen09]</sub>

**Comments:** An input close to zero gives a slow or wrong sign

Nagaraj connected some comparators directly to the sample, before the swap switches. They cover the levels around zero, and their result is used when the input is there. The 6-bit converter had 39 comparators.

In [@Verbruggen09] the output of the folding stage is zero if the sign is undecided, which is close to the correct value. The charge sharing attenuates the signal.

-->

---

<!--pan_skip: -->

## Folding before the flash

![right fit](../media/dct_foldfront_tikz.pdf)

<sub>Folding has as many input pairs as a flash</sub>

Swap the inputs when the sign is negative

---

<!--pan_doc:

## Tracking

**Problem:** In an oversampled signal the next sample is close to the previous one, but the full range is searched

A flash compares to all levels for each sample, and a SAR starts from the MSB for each sample, independent of the previous result.

**Solution:** Start the search from the previous result

One implementation is a counter, a DAC and one comparator. The counter goes up if the DAC is below the input, and down if it is above. One comparator is sufficient for any number of bits if the input changes less than one LSB per clock.

Bruggemann used $2n$ comparators at exponentially spaced levels, so that the size of the correction increases with the size of the error. This reduces the time to follow a large step [@Bruggemann83].

![inline](../media/dct_tracking_tikz.pdf)

<sub>Figure 6: A tracking converter with one comparator, and its calculated waveforms. The DAC (red) follows the input with one LSB per clock, and is behind during the slope overload</sub>

**Comments:** Has slope overload if the input changes faster than the converter can follow

During slope overload the output is wrong until the converter has caught up.

Dörrer replaced the 4-bit flash inside a sigma-delta loop with three comparators that track the signal [@Dorrer05].

-->

---

<!--pan_skip: -->

## Tracking

![right fit](../media/dct_tracking_tikz.pdf)

<sub>Each search covers the full range</sub>

Start from the previous result

---

<!--pan_doc:

## Subranging

**Problem:** A two-step converter needs an accurate subtraction

A two-step converter finds the upper bits with a coarse flash, converts them to a voltage, subtracts it from the input, and converts the difference with a fine flash. The number of comparators is reduced from $2^N$ to about $2\cdot 2^{N/2}$. The subtraction, and the residue amplifier if there is one, must have the accuracy of the full converter.

**Solution:** Connect the references from one section of the ladder to the fine comparators, instead of subtracting from the signal

Use one resistor ladder. The coarse comparators find the section of the ladder the input is in. The taps inside that section are then connected to the fine comparators, and compared to the same input. Dingwall made an 8-bit converter with 31 comparators and without DAC, subtraction or amplifier [@Dingwall85].

![inline](../media/dct_subrange_tikz.pdf)

<sub>Figure 7: Subranging with an intermeshed ladder. The coarse comparators select which section of the fine ladder the fine comparators see (red). Inspired by [@Dingwall85]</sub>

**Comments:** The coarse and fine levels come from the same ladder, which must settle twice

Since the coarse and the fine levels come from the same ladder, there is no gain matching between them.

The fine ladder must settle after the switches change, and the input must be held in the meantime. Doernberg used capacitor arrays between the ladder and the fine comparators, and reported 10 bits without an op-amp [@Doernberg89].

If the coarse comparators select the wrong section, the input is outside the range of the fine comparators. Extra fine levels on each side correct this [@Razavi92].

-->

---

<!--pan_skip: -->

## Subranging

![right fit](../media/dct_subrange_tikz.pdf)

<sub>The subtraction must be accurate</sub>

Move the references, not the signal

---

<!--pan_doc:

## Shared coarse and fine comparators

**Problem:** A subranging converter has one set of comparators for each step, and one set waits while the other decides

The coarse and the fine comparators also sample the input separately. A difference between them gives an error at the borders of the ladder sections [@Taft01].

**Solution:** Use the same comparators for the coarse and the fine step

Hosotani used an auto-zeroed inverter comparator with three switches at the input capacitor. The first switch samples the input. The second connects the coarse reference, and the 15 comparators find the upper four bits. The third connects the fine reference from the selected section, and the same 15 comparators find the lower four bits [@Hosotani90].

The charge on the capacitor is not changed between the two steps, so both use the same sample. An 8-bit converter with separate comparators needs 30.

![inline](../media/dct_sharedcmp_tikz.pdf)

<sub>Figure 8: Comparator with three inputs, and the voltage $V_1$ in the three phases. The switch for the fine reference (red) lets the same comparator make the coarse and the fine decision. Redrawn from [@Hosotani90]</sub>

**Comments:** The comparator must recover from the coarse decision before the fine decision

The worst case is a large coarse difference followed by a small fine difference with the opposite sign [@Hosotani90].

Since both steps use the same signal path, Taft reduced the overlap between the sections to one LSB. Taft also switched in a second feedback capacitor in the first amplifier during the coarse step. The gain is then lower, and the amplifier is more linear for the large coarse differences [@Taft01].

Both converters used two channels to double the conversion rate.

-->

---

<!--pan_skip: -->

## Shared coarse and fine comparators

![right fit](../media/dct_sharedcmp_tikz.pdf)

<sub>One set of comparators always waits</sub>

Same comparators for both steps

---

<!--pan_doc:

## Charge redistribution

**Problem:** A successive approximation search needs a DAC, a subtractor and a sample-and-hold

A binary search finds $N$ bits in $N$ decisions with one comparator. Converters before 1975 used a resistor DAC with trimmed thin-film resistors and a separate sample-and-hold.

**Solution:** One capacitor array does all three

McCreary and Gray sampled the input on a binary weighted capacitor array in MOS technology, and isolated the charge on the top plate [@McCreary75].

During the search the bottom plates are switched between ground and $V_R$, one capacitor at a time. Each switch adds a binary fraction of $V_R$ to the top plate. The comparator detects whether the top plate is above or below zero.

![inline](../media/dct_cdac_tikz.pdf)

<sub>Figure 9: Charge redistribution SAR ADC in the sampling phase. The capacitors sample the input, subtract from it, and are the DAC</sub>

**Comments:** No amplifier is needed. The array doubles in size for each bit

The parasitic capacitance on the top plate attenuates the signal, but does not move the zero crossing. The linearity is set by the ratios of the capacitors.

The array size can be reduced by using a resistor string for some of the bits [@Fotouhi79], or by using two equal capacitors and serial charge sharing [@Suarez75].

The array is charged from the reference. When the MSB is tested and rejected, that charge is lost. Splitting the MSB capacitor [@ginsburg07], or only switching downwards [@liu10], reduces the energy.

-->

---

<!--pan_skip: -->

## Charge redistribution

![right fit](../media/dct_cdac_tikz.pdf)

<sub>A SAR needs DAC, subtraction and sampling</sub>

One capacitor array does all three

---

<!--pan_doc:

## Charge-balance comparator

**Problem:** A resistor string DAC doubles in size for each bit

Hamade made a successive approximation converter with a resistor string, a matrix of switches and a chopper-type comparator [@Hamade78]. For eight bits this needs 256 resistors and about 512 switches [@Redfern79].

**Solution:** Couple several pairs of voltages to one comparator, through capacitors of different size

In $\phi_1$ the inverter is shorted, and each capacitor is connected to the first voltage of its pair. In $\phi_2$ each capacitor is connected to the second voltage, and moves a charge to node X. The comparator decides on the sign of the sum of the charges [@Redfern79].

One pair is the analog input. The next pair is two taps on the resistor string, and gives the upper four bits. The last pair is two taps on the same string, coupled with a 16 times smaller capacitor. It gives the lower four bits.

![inline](../media/dct_chargebal_tikz.pdf)

<sub>Figure 10: Charge-balance comparator with three input pairs. The capacitor of size $C/16$ (red) scales the voltage from the resistor string. Redrawn from [@Redfern79]</sub>

**Comments:** The ratio of the capacitors must be accurate

Redfern used 20 resistors and 32 switches for eight bits. The capacitor of $C/16$ had to be accurate to one part in 64.

A mismatch in the capacitor of the analog input changes the gain of the converter, not the linearity. The analog input is differential, and a fixed offset can be added with one more pair.

-->

---

<!--pan_skip: -->

## Charge-balance comparator

![right fit](../media/dct_chargebal_tikz.pdf)

<sub>A resistor string doubles for each bit</sub>

Capacitors weight several voltages

---

<!--pan_doc:

## Comparator tree

**Problem:** All comparators in a flash switch for each sample

A flash makes $2^N - 1$ decisions for $N$ bits, and a binary search makes $N$. With clocked comparators the power is proportional to the number of decisions.

**Solution:** Let each comparator clock one comparator in the next layer

All comparators are connected to the sampled input. Each has its own threshold, and they are placed in a binary tree. The clock is connected to the first comparator only. When it has decided, one of its two outputs goes high, and this output is the clock for one of the two comparators in the next layer [@VanDerPlas08].

One comparator decides in each layer. No DAC, no SAR logic and no fast clock is needed.

![inline](../media/dct_comptree_tikz.pdf)

<sub>Figure 11: Three-bit comparator tree with an input of 0.3 on a range from -1 to 1. The three comparators that switch are red. Redrawn from [@VanDerPlas08]</sub>

**Comments:** The number of comparators is the same as in a flash

Van der Plas used the tree for six bits, and calibrated the threshold of each comparator.

Van der Plas found the MSB with one more comparator in front of the tree, which controlled a capacitive DAC. The same can be done for all bits. $N$ comparators are then connected in a chain. Each of them stores one bit, sets the DAC for that bit, and starts the next comparator after a delay for the DAC to settle.

-->

---

<!--pan_skip: -->

## Comparator tree

![right fit](../media/dct_comptree_tikz.pdf)

<sub>Every comparator in a flash switches</sub>

Each comparator clocks one in the next layer

---

<!--pan_doc:

## Two capacitors

**Problem:** A binary weighted array doubles in size for each bit

**Solution:** Use two equal capacitors N times

$C_1$ is charged to $V_R$ or to ground, depending on the bit, and then connected to $C_2$. The two capacitors share the charge, and the voltage is the mean of the two. This is repeated for each bit, and divides the contribution from the earlier bits by two each time.

With the LSB first, $C_2$ has a binary weighted sum of all the bits after $N$ cycles [@Suarez75].

![inline](../media/dct_twocap_tikz.pdf)

<sub>Figure 12: Serial charge redistribution. For every bit $C_1$ is charged and then shares its charge with $C_2$ (red). Below, $V_o$ for the code 1101 with the LSB first. Redrawn from [@Suarez75]</sub>

**Comments:** As an ADC, the full sequence must be repeated for each bit

In a DAC the bits are applied LSB first. In an ADC the search finds the MSB first, so the sequence must be run again from the start for each new bit.

Wang used a chain of equal capacitors where each pair handles one bit. The bits are pipelined, and the DAC outputs one sample per clock cycle [@Wang89].

-->

---

<!--pan_skip: -->

## Two capacitors

![right fit](../media/dct_twocap_tikz.pdf)

<sub>A binary array doubles for each bit</sub>

Two equal capacitors, N times

---

<!--pan_doc:

## Pipelining

**Problem:** A multi-step search must finish one sample before it can start on the next

In a two-step converter, a coarse flash finds the upper bits, a DAC subtracts them, and a fine flash finds the rest. An 8-bit converter can be made with 31 comparators [@Dingwall85]. The two steps are done after each other, so the conversion time is the sum of the two.

The comparators in the fine flash must have the accuracy of the full converter.

**Solution:** Hold and amplify the residue, and pass it to the next stage

The difference after subtraction is called the residue. It is amplified to full-scale, and stored in the next stage. The first stage can then take a new sample [@Lewis87].

The circuit below is the multiplying DAC. In phase one the input is sampled on two equal capacitors, and the comparators find $D$. In phase two $C_f$ is connected in the feedback and $C_s$ to the reference, and the output settles to

$$ V_{res} = 2 V_{in} - D V_R $$

![inline](../media/dct_mdac_tikz.pdf)

<sub>Figure 13: A 1.5-bit pipeline stage in its two phases. The same two capacitors sample the input, subtract the DAC and amplify by two</sub>

**Comments:** The conversion rate is set by one stage. An accurate residue amplifier is needed

Kyung proposed a pipeline with charge-coupled devices and no amplifiers. A charge packet is moved into a well with the size of the MSB. If the packet is larger than the well, the bit is one, and the excess charge is the residue [@Kyung80].

An error in a late stage is divided by the gain in front of it. The capacitors and the current in the late stages can therefore be scaled down [@Cho95] [@Cline96].

The gain of the first stage must be accurate to the resolution of the remaining bits. For a 12-bit ADC this means a capacitor matching of about 0.05 %, and a loop gain above 70 dB.

Several of the techniques later in this chapter reduce these requirements.

If the same stage is used repeatedly, the converter is a cyclic, or algorithmic, ADC [@Li84].

-->

---

<!--pan_skip: -->

## Pipelining

![right fit](../media/dct_mdac_tikz.pdf)

<sub>One sample must finish before the next</sub>

Amplify the residue, pass it on

---

#[fit] Successive approximation

<!--pan_doc:

A SAR converter makes one decision at a time with one comparator and one DAC. The conversion time is the number of decisions multiplied by the time for the DAC to settle and the comparator to decide. The capacitor array takes charge from the reference in each decision. The techniques in this section reduce the number of decisions, the time for each of them, or the charge.

-->

---

<!--pan_doc:

## Split capacitor array

**Problem:** The charge on a capacitor is lost when its bit is rejected

In a two-bit array the MSB capacitor of $2C$ is first connected to $V_R$. If the bit is rejected, $2C$ is connected to ground, and the next capacitor $C$ is connected to $V_R$. The step takes an energy of $\frac{5}{4} C V_R^2$ from the reference. If the bit is kept, the next step takes $\frac{1}{4} C V_R^2$ [@ginsburg07].

**Solution:** Make the MSB capacitor as a copy of the rest of the array

All capacitors in the copy are connected to $V_R$ for the first decision. If the bit is rejected, the largest capacitor in the copy is connected to ground, and the rest stay at $V_R$. The DAC goes to the same voltage, but one capacitor moves in place of two. Both types of steps take $\frac{1}{4} C V_R^2$ [@ginsburg07].

![inline](../media/dct_splitcap_tikz.pdf)

<sub>Figure 14: The step from $V_R/2$ to $V_R/4$ in a two-bit array. The capacitors that move are red. The sampled input is left out. Redrawn from [@ginsburg07]</sub>

**Comments:** The total capacitance is unchanged. The number of control signals is doubled

For a full-scale sinusoid, Ginsburg calculated 37 % lower energy from the reference.

In the conventional array two capacitors move at the same time. If one control signal is late, the DAC first goes in the wrong direction. This does not happen when one capacitor moves.

The INL is unchanged. The DNL at the MSB transition is lower.

-->

---

<!--pan_skip: -->

## Split capacitor array

![right fit](../media/dct_splitcap_tikz.pdf)

<sub>A rejected bit throws its charge away</sub>

The MSB is a copy of the rest

---

<!--pan_doc:

## Two bits per step

**Problem:** A binary search needs one cycle for each bit

The clock frequency of a SAR is a multiple of the sample rate. Close to the speed limit of the technology the energy per operation increases with the clock frequency [@Cao09].

**Solution:** Compare to three levels at the same time

Cao sampled the input on three capacitor arrays, each with its own comparator. The arrays are set to three different levels in the remaining range. The three decisions select one of four intervals, which is two bits [@Cao09].

Each weight in the array is made of three equal capacitors. The three comparator outputs control one capacitor each, so no encoder is needed inside the loop.

![inline](../media/dct_twobit_tikz.pdf)

<sub>Figure 15: Search for an input of 39.4 LSB with two bits per step. The three tested levels in each step are red. The gray interval is the range for the next step. Inspired by [@Cao09]</sub>

**Comments:** Three arrays and three comparators are needed, and the comparators must have the same offset

With one comparator the offset is the same in all decisions. With three, a difference in offset moves the three levels relative to each other. Cao measured the offsets while the input was sampled, when the comparator inputs were shorted, and corrected them in the next sampling phase.

The converter had two interleaved channels with three comparators each, in place of 63 in a 6-bit flash.

-->

---

<!--pan_skip: -->

## Two bits per step

![right fit](../media/dct_twobit_tikz.pdf)

<sub>One cycle for each bit</sub>

Compare to three levels at once

---

<!--pan_doc:

## One-sided overrange

**Problem:** Redundancy shortens the DAC settling, but adds decisions

In a 6-bit SAR the first DAC step must settle for $6 \ln 2 = 4.2$ time constants. If the ranges after the decision overlap with 1/8 of the range to each side, 1.4 time constants are sufficient. After each decision 5/8 of the range remains, so nine decisions are needed in place of six [@louwsma08].

**Solution:** Add the overlap only on the side the DAC comes from

A DAC with one time constant has no overshoot. If it has not settled, the error always has the same sign. The overlap on the other side is not used, and is removed.

The final value is moved from 1/2 to 9/16 of the range, so that the two remaining ranges are equal. For a falling DAC the levels are mirrored. After each decision 9/16 of the range remains, and Louwsma used seven decisions [@louwsma08].

![inline](../media/dct_onesided_tikz.pdf)

<sub>Figure 16: DAC settling with overrange on both sides (top) and on one side (bottom). An input in the red region gives a correct result with either decision. A and B are the ranges that remain. Redrawn from [@louwsma08]</sub>

**Comments:** The DAC must not overshoot

According to Louwsma the total settling time is 25.2 time constants without overrange, 12.6 with overrange on both sides, and 9.8 with overrange on one side. In the figure the step to 9/16 takes 1.5 time constants, since it is larger than the step to 1/2.

-->

---

<!--pan_skip: -->

## One-sided overrange

![right fit](../media/dct_onesided_tikz.pdf)

<sub>Redundancy adds decisions</sub>

Overlap only on the side the DAC comes from

---

<!--pan_doc:

## Two comparator noise levels

**Problem:** All decisions in a SAR are made with a comparator that has the noise required for the critical ones

Lower thermal noise in the comparator costs a quadratic increase in power [@giannini08]. In a binary search the comparator input is close to zero in one or two decisions. One of them is the last decision.

**Solution:** Use a high-noise comparator first, and a low-noise comparator for the last decision and one extra

Giannini used two clocked comparators with the same inputs and different size. The first $N-1$ decisions use the small one. Its noise is less than half an LSB, so at most one of these decisions is wrong, and the error is one LSB.

The larger comparator makes decision $N$, and one extra decision after it. If the two are different, no error was made earlier. If they are equal, one LSB is added or subtracted in digital [@giannini08].

![inline](../media/dct_twonoise_tikz.pdf)

<sub>Figure 17: Two comparators, and the tested levels for a 4-bit conversion of 11.9 LSB. The first comparator makes an error in decision 2. The last two decisions, with low noise (red), are equal, and the code is corrected from 12 to 11. Inspired by [@giannini08]</sub>

**Comments:** The two comparators must have the same offset

A difference in offset increases the DNL. Giannini calibrated both comparators with capacitor arrays at their outputs.

The noise in a SAR is not removed by averaging many conversions. The distribution of the output codes is not Gaussian, and Yee calculated that the mean has an error that depends on the code and on the noise [@Yee86].

-->

---

<!--pan_skip: -->

## Two comparator noise levels

![right fit](../media/dct_twonoise_tikz.pdf)

<sub>Few decisions need low noise</sub>

A second comparator for the last ones

---

<!--pan_doc:

## Common-mode independent sampling

**Problem:** The common mode of the input appears at the comparator during the search

If the top plates are held at a fixed voltage during sampling, each array stores its own input, including the common mode. The offset of a preamplifier with mismatch depends on the common mode. The offset that was stored during auto-zero is then wrong during the search [@verma07]. The buffer that holds the top plates must also settle in the sampling phase [@Promitzer01].

**Solution:** Connect the two top plates to each other, and to nothing else

The two arrays are then in series between the inputs. The top plates settle at the input common mode, and each array stores half of the differential voltage [@verma07] [@Promitzer01].

In the critical decisions of the search, the comparator inputs are then close to the middle of the reference range, independent of the common mode of the input.

![inline](../media/dct_cmsample_tikz.pdf)

<sub>Figure 18: Sampling phase of a differential SAR, where each array is drawn as one capacitor. The red switch connects the top plates to each other. Redrawn from [@verma07]</sub>

**Comments:** The arrays must be discharged before each sample

The top plates are floating, so charge from the previous conversion would otherwise remain. Both converters have a phase where the arrays are shorted.

Promitzer removed the buffer, and connected the comparator to a mid-level voltage during sampling. Verma made the auto-zero voltage with the two arrays, connected as capacitive dividers, before the input was sampled.

-->

---

<!--pan_skip: -->

## Common-mode independent sampling

![right fit](../media/dct_cmsample_tikz.pdf)

<sub>The input common mode reaches the comparator</sub>

Connect the top plates to each other

---

#[fit] Comparator errors

<!--pan_doc:

A comparator decision can be wrong because of offset, because the input has not settled, or because of metastability.

-->

---

<!--pan_doc:

## Auto-zero

**Problem:** The offset of a comparator is larger than one LSB

The standard deviation of the threshold voltage mismatch is inversely proportional to the square root of the area [@pelgrom89]. Half the offset costs four times the area, and four times the capacitance.

**Solution:** Measure the offset in every cycle, and store it on a capacitor

In $\phi_1$ the inverter is shorted from output to input, and settles at its trip point. The capacitor stores the difference between $V_r$ and the trip point.

In $\phi_2$ the short opens, and the left side of the capacitor is connected to $V_{in}$. The input of the inverter changes by $V_{in} - V_r$ from the trip point, independent of the threshold voltages [@Dingwall79].

![inline](../media/dct_autozero_tikz.pdf)

<sub>Figure 19: Auto-zeroed inverter comparator. When the red switch is closed the inverter is at its trip point, and the capacitor stores the offset</sub>

**Comments:** One clock phase is used for auto-zero, and the switch adds charge injection

When the switch opens, part of its channel charge is injected on the capacitor and gives a new offset. The offset is reduced with a larger capacitor or a differential circuit.

Auto-zero samples the amplifier noise, which folds the wideband noise. It also attenuates flicker noise, since the offset is measured in every cycle.

The same operation in a switched-capacitor circuit, where a stored error is subtracted from the signal, is called correlated double sampling.

-->

---

<!--pan_skip: -->

## Auto-zero

![right fit](../media/dct_autozero_tikz.pdf)

<sub>The offset is larger than one LSB</sub>

Store the offset on a capacitor

---

<!--pan_doc:

## Background auto-zero

**Problem:** There is no time for auto-zero in each clock cycle at a high sample rate

A comparator can be auto-zeroed once, and then used for many samples. If all comparators are auto-zeroed at the same time, the conversion must stop [@Tsukamoto98].

**Solution:** Add one comparator, and auto-zero one comparator at a time

Tsukamoto used 64 comparators for the 63 levels of a 6-bit flash. One comparator is auto-zeroed, and the other 63 convert the input. A selector leaves out the output of the one that is auto-zeroed. Then the next comparator is auto-zeroed to the level of its neighbor, and the free position moves through the array [@Tsukamoto98].

The time for auto-zero does not depend on the clock period.

![inline](../media/dct_bgaz_tikz.pdf)

<sub>Figure 20: Four comparators for three levels. The numbers are the level that each comparator is used for. One comparator at a time is auto-zeroed (AZ, red), and is left out before and after (gray). Inspired by [@Tsukamoto98]</sub>

**Comments:** The output is wrong for a time after the change from auto-zero to comparison

Clock feedthrough disturbs the comparator when the switch opens. Tsukamoto left out the comparator for two clock cycles before and two after the auto-zero. Leakage from the capacitor sets the longest time between two auto-zero phases.

Srinivas did not add a comparator. The comparator that is auto-zeroed gives a random output, and a majority vote with its two neighbors corrects it. If the input is close to its level, the quantization error is larger. The noise would increase by 1.4 dB with continuous auto-zero, and a pause between the rounds reduced this [@srinivas06].

-->

---

<!--pan_skip: -->

## Background auto-zero

![right fit](../media/dct_bgaz_tikz.pdf)

<sub>No time for auto-zero in each cycle</sub>

One spare comparator, moved along the array

---

<!--pan_doc:

## Sign-bit feedback

**Problem:** The offset of the complete converter must be removed without interrupting the conversion

**Solution:** Average the sign bit, and subtract the average from the input

For a signal without DC, such as speech, the sign is positive half of the time. Candy averaged the sign bit with a slow integrator, and subtracted the result from the input [@Candy82].

For a sinusoid with amplitude $A$, and an offset $V_{os}$, the fraction of the time the sign is positive is close to

$$ p \approx \frac{1}{2} + \frac{V_{os}}{\pi A} $$

![inline](../media/dct_signbit_tikz.pdf)

<sub>Figure 21: The average of the sign bit $S$ (red) is subtracted from the input. Below, the ADC input and $S$ without the correction, calculated for $V_{os} = 0.3 A$. The sign is positive for 60 % of the time. Inspired by [@Candy82]</sub>

**Comments:** The loop is a high-pass filter, so DC information is lost

The sensitivity to offset increases when $A$ decreases. Candy reported that an offset of 120 mV could be corrected.

If the input is multiplied by a random $\pm 1$, its DC component is spread out as noise. Any DC at the output is then offset. Multiplication with the same sequence in digital recovers the signal. Jamal used this in an interleaved converter [@Jamal02].

-->

---

<!--pan_skip: -->

## Sign-bit feedback

![right fit](../media/dct_signbit_tikz.pdf)

<sub>Offset of the complete converter</sub>

Average the sign, subtract it from the input

---

<!--pan_doc:

## Coarse and fine comparator

**Problem:** A large voltage on the input pair of a comparator shifts its offset

The threshold voltage of a MOS transistor has hysteresis. When the input pair is stressed by a large differential voltage, the offset shifts by an amount that depends on time.

In a successive approximation converter the first decisions have the largest voltages, and the last decisions need the highest accuracy [@Tan90].

**Solution:** Use one comparator for the first decisions, and another for the last

During the first decisions the fine comparator is not connected to the capacitor array. When the voltage is small, the fine comparator takes over. It is never exposed to more than a few millivolts, and the shift is proportional to the stress.

The coarse comparator can make an error. Two extra decisions with the fine comparator test the coarse code $D$ and $D + 1$. The code is then incremented, decremented or kept [@Tan90].

![inline](../media/dct_twocomp_tikz.pdf)

<sub>Figure 22: SAR with a coarse and a fine comparator (red). Below, the calculated voltage at the comparator input for ten decisions with an input of 0.637 of a 1 V full-scale. Redrawn from [@Tan90]</sub>

**Comments:** Two extra decisions, and the offsets of the two comparators can differ by one coarse LSB

An alternative is p-channel input transistors, with clamp diodes that prevent them from turning off [@Tan90].

De Wit observed residual errors from the same hysteresis in a 12-bit converter with one comparator [@Wit93].

-->

---

<!--pan_skip: -->

## Coarse and fine comparator

![right fit](../media/dct_twocomp_tikz.pdf)

<sub>A large input shifts the offset</sub>

Another comparator for the last bits

---

<!--pan_doc:

## Averaging

**Problem:** Auto-zero needs a clock phase, which is not available at the highest sample rates

An auto-zero phase needs a settled loop, and a capacitor in series with the signal.

**Solution:** Average the offsets of neighbouring preamplifiers with a resistor string

The resistor string between the preamplifiers in Figure 1 also averages offset. The offset at each node is a weighted mean of the offsets nearby.

The offsets are random and independent, so the standard deviation of the mean is lower. The signal is common to all of them.

![inline](../media/dct_average_tikz.pdf)

**Comments:** The preamplifiers at the ends have neighbours on one side only

Bult reported 4 bits improvement in DNL and 2 bits in INL from averaging [@Bult97]. DNL improves more, since two neighbouring nodes share almost the same set of offsets.

At the ends the zero crossings are shifted towards the middle. Dummy preamplifiers outside the range correct this at the cost of power. Scholtens derived a termination that makes the string appear infinitely long [@Scholtens02].

Another method is to make more comparators than needed, measure their thresholds, and select the ones to use [@Donovan02].

-->

---

<!--pan_skip: -->

## Averaging

![right fit](../media/dct_average_tikz.pdf)

<sub>No clock phase for auto-zero</sub>

Resistors average the offsets

---

<!--pan_doc:

## Random swapping of comparator inputs

**Problem:** Comparator offsets in the quantizer of a sigma-delta modulator give distortion

The loop attenuates the errors of the quantizer, but the attenuation is limited by the order and the oversampling ratio. In [@Fogelman00] the standard deviation of the offset was 10 mV with an LSB of 31 mV. The distortion from the offsets was above the requirement.

**Solution:** Swap the two inputs and the two outputs of the comparator at random

When both the inputs and the outputs are swapped, the decision has the same polarity as before, but the offset changes sign. With a random sequence the error from the offset becomes noise in place of distortion. The loop attenuates it like the quantization noise [@Fogelman00].

One random sequence is sufficient for all comparators, since only one of them has an input close to its level in each sample.

![inline](../media/dct_cmpswap_tikz.pdf)

<sub>Figure 23: The inputs and the outputs are swapped (red) with the same random bit. Below, the input voltage where the decision changes. It is $V_{os}$ below or above $V_r$. Inspired by [@Fogelman00]</sub>

**Comments:** The offset is not removed. Its power is spread out in frequency

The error is not completely white, and attenuated tones remain [@Fogelman00].

No input capacitors are needed. Miller used the method in place of auto-zero, since it loads the second integrator with less capacitance. The resistor string for the references must then have a low impedance [@Miller03].

-->

---

<!--pan_skip: -->

## Random swapping of comparator inputs

![right fit](../media/dct_cmpswap_tikz.pdf)

<sub>Offsets in the quantizer give distortion</sub>

Swap inputs and outputs at random

---

<!--pan_doc:

## Redundancy

**Problem:** An error in an early decision can't be corrected by later decisions

In a binary search the steps are 8, 4, 2, 1. With an input of 8.4, and a wrong first decision because the DAC has not settled, the largest result is $4 + 2 + 1 = 7$. The later decisions are correct, but the output is wrong.

In a pipeline, a comparator offset gives a residue outside the range of the next stage.

**Solution:** Use step sizes that overlap

With one extra step of 2, the search is 8, 4, 2, 2, 1. After the same wrong decision the result is $4 + 2 + 2 = 8$, which is correct.

![inline](../media/dct_redundancy_tikz.pdf)

<sub>Figure 24: The same wrong first decision in a binary search (top) and in a search with one redundant step (bottom). The input is 8.4</sub>

In the pipeline a stage has three levels, and is counted as one bit. This is called 1.5 bits per stage. With one comparator the residue is at full-scale at the decision level, and any offset gives an overrange. With two comparators at $\pm V_R/4$, the residue at the decision levels is half of full-scale.

![inline](../media/dct_residue_tikz.pdf)

<sub>Figure 25: Residue of a pipeline stage with comparator offset. A 1-bit stage (top) leaves the range of the next stage (dashed), a 1.5-bit stage (bottom) stays inside. Black is without offset, red is with an offset of 0.12 $V_R$</sub>

**Comments:** Corrects wrong decisions. Does not correct wrong step sizes

With 1.5 bits per stage, a comparator offset up to $V_R/4$ does not change the output [@Lewis92]. For a 1 V reference this is 250 mV, which permits a dynamic comparator without preamplifier.

Ginetti used the same principle in a cyclic converter, under the name redundant signed digit [@Ginetti92].

Bacrania used redundancy in a SAR in 1986. The first eight decisions were made with reduced settling, two extra cycles corrected the result, and the last bits were found with full settling. The conversion time was reduced from 12 $\mu$s to 7 $\mu$s with the same analog circuit [@Bacrania86].

In a SAR the extra step costs one cycle, but the DAC does not have to settle completely in the early cycles, so each of them can be shorter [@Chen06].

If the capacitor with a nominal size of 8 is 8.1, redundancy does not correct the error. That is element mismatch.

-->

---

<!--pan_skip: -->

## Redundancy

![right fit](../media/dct_redundancy_tikz.pdf)

<sub>A wrong early decision stays wrong</sub>

Steps that overlap

---

<!--pan_skip: -->

## Redundancy in a pipeline

![right fit](../media/dct_residue_tikz.pdf)

<sub>An offset takes the residue out of range</sub>

Two comparators, 1.5 bits per stage

---

<!--pan_doc:

## Bubbles and metastability

**Problem:** The comparator output is undefined if the decision takes longer than the clock period

A latch is a positive feedback circuit, where the output grows as $e^{t/\tau}$ from the initial value. The decision time increases when the input decreases. If the latch has not decided at the clock edge, different gates can interpret its output differently, and the output code can have a large error.

The outputs of a flash are ones up to the input level, and zeros above. With timing or offset errors a zero can appear among the ones. This is called a bubble.

**Solution:** Add latches, and use a code where one undecided comparator affects one bit

Each extra latch adds decision time. One latch for each of $2^N - 1$ comparators increases power. Portmann placed the encoder before the extra latches, so that only $N$ latches are needed. One undecided comparator then affects only one bit, provided that the encoder output is a Gray code [@Portmann96].

Bubbles are suppressed with a three-input gate that needs a single one and two zeros to detect a transition. A single bubble does not satisfy the condition [@Joy86].

$$ P_{error} \propto e^{-t/\tau} $$

![inline](../media/dct_bubble_tikz.pdf)

<sub>Figure 26: Calculated latch outputs for three inputs (top). The smallest one (red) is undecided at the clock edge. In a Gray encoder (bottom) it affects only one bit, and the code is 010 or 110, which is 3 or 4. Inspired by [@Portmann96]</sub>

**Comments:** The error probability decreases exponentially with time, but is not zero

Portmann estimated an error rate of $10^{-4}$ per cycle without the extra latches, and measured less than $10^{-12}$ with them [@Portmann96]. At 80 MHz this corresponds to 8000 errors per second, and less than 7 per day.

According to Mangelsdorf, applications with time-domain analysis need error rates down to parts per billion [@Mangelsdorf90].

-->

---

<!--pan_skip: -->

## Bubbles and metastability

![right fit](../media/dct_bubble_tikz.pdf)

<sub>An undecided latch gives a random code</sub>

More latches, and Gray code

---

<!--pan_doc:

## Overdrive recovery

**Problem:** A large input in one sample can give a wrong decision in the next

The output of a preamplifier is far from zero after a large positive input. If the next input is small and negative, the output must pass through zero before the latch starts. If it does not, the decision is the same as the previous one.

**Solution:** Limit the output swing, and use the reset of the latch to push the input the other way

Deguchi used load transistors in the linear region, with a diode-connected transistor in parallel. The diode is off when the output is balanced, and adds no load. When the output is large, the diode conducts and limits the swing [@Deguchi08].

Capacitors are also added from each input to the opposite output of the input pair, as for kickback cancellation, but larger. When the latch is reset, the output that was high goes low. The capacitor moves a charge to the input, with a sign that is opposite to the previous decision.

![inline](../media/dct_overdrive_tikz.pdf)

<sub>Figure 27: Two capacitors (red) from the inputs to the opposite outputs of the input pair. Below, the calculated input of the latch, when a large positive input is followed by a small negative one. Without the capacitors the decision is wrong. Inspired by [@Deguchi08]</sub>

**Comments:** The capacitor must have the correct size

In [@Deguchi08] the capacitor was equal to the gate capacitance of the input transistor. In simulation, half of this was too little to recover. With more than 1.6 times this value the input overshoots, and a small input with the same sign as the previous one can give a wrong decision.

Tsukamoto limited the swing with two diode-connected transistors in an auto-zeroed comparator [@Tsukamoto98].

-->

---

<!--pan_skip: -->

## Overdrive recovery

![right fit](../media/dct_overdrive_tikz.pdf)

<sub>A large input disturbs the next decision</sub>

Clamp the output, push the input back

---

<!--pan_doc:

## Inductive load in the latch

**Problem:** The time constant of the latch limits the sample rate

A latch with a transconductance $g_m$, a load resistance $R$ and a capacitance $C$ has a time constant of

$$ \tau = \frac{C}{g_m - 1/R} $$

**Solution:** Add inductors in series with the load resistors

Park described the resistor and the inductor as an equivalent resistor and capacitor in parallel [@park07]. At the frequency $\omega$ they are

$$ R_{eff} = R + \frac{\omega^2 L^2}{R} \qquad C_{eff} = C - \frac{L}{R^2 + \omega^2 L^2} $$

The resistance is higher and the capacitance is lower, and both reduce the time constant. The inductor also increases the bandwidth when the comparator tracks the input. The current is not changed.

![inline](../media/dct_latchind_tikz.pdf)

<sub>Figure 28: A latch with inductors in series with the load resistors (red), and the calculated output for $g_m R = 3$ and $L = R^2C/2.41$. The time constant decreases from 0.50 $RC$ to 0.40 $RC$. Redrawn from [@park07]</sub>

**Comments:** The inductor takes area, and gives ringing if it is too large

The time constant decreases with increasing $L$. In the reset phase the load rings if $L$ is larger than $R^2C/2.41$, and this delays the next decision.

The resistance of the inductor is in series with $R$, and can be a part of it. The inductor can therefore be made of narrow metal. Park used one differential inductor of 32 $\mu$m by 32 $\mu$m in each comparator, in a 4-bit flash.

The transistors were small, and had a large offset. It was corrected with a trimming DAC in each comparator, and with two comparators for each level, where one was selected.

-->

---

<!--pan_skip: -->

## Inductive load in the latch

![right fit](../media/dct_latchind_tikz.pdf)

<sub>The latch time constant limits the rate</sub>

Inductors in series with the load

---

<!--pan_doc:

## Time-domain comparator

**Problem:** A low-power SAR needs a comparator with a sensitivity below 1 mV and a current below 1 $\mu$A

**Solution:** Convert the two voltages to two times, and detect which one is shorter

Agnes used two equal circuits, one for the input and one for a fixed voltage $V_B$ [@agnes08]. A capacitor is charged to the supply. When the clock goes high, it is discharged with a current that is set by the voltage. The output of each side changes when the capacitor voltage passes a threshold. A flip-flop detects which side is first.

![inline](../media/dct_timecomp_tikz.pdf)

<sub>Figure 29: Time-domain comparator. The input side is red. The higher voltage gives the larger current and the shorter time. Redrawn from [@agnes08]</sub>

**Comments:** The decision takes time, and the maximum clock frequency is low

With a voltage $V$ across the resistor $R$, and a voltage change $\Delta V$ on the capacitor, the time is $T = RC \Delta V/V$. A longer time gives a larger time difference for the same input difference.

The flip-flop needed 130 ps between the edges. This corresponds to 73 $\mu$V at the input. The thermal noise from charging and discharging the two capacitors of 0.8 pF was 0.1 mV each. The discharge took 0.27 $\mu$s, and the clock was 1.4 MHz.

A difference between the two sides gives an offset. The current is only drawn while a capacitor is charged or discharged.

-->

---

<!--pan_skip: -->

## Time-domain comparator

![right fit](../media/dct_timecomp_tikz.pdf)

<sub>1 mV and less than 1 $\mu$A</sub>

Compare two delays

---

<!--pan_doc:

## Twin encoders

**Problem:** Substrate noise can select two rows in the encoder of a flash converter

The encoder is a ROM where the comparators select one row. If noise corrupts the comparator outputs, two rows can be selected. An AND-type ROM then gives the bitwise AND of the two codes. For the codes 11000 (24) and 10110 (22), the output is 10000 (16). The error is 7 LSB, although both codes are close to the correct value [@Ito94].

**Solution:** Encode with an AND-type and an OR-type ROM, and use the mean

The OR-type ROM gives the bitwise OR of the two codes, which is 11110 (30). One output is too low and the other is too high by the same amount. An adder forms the sum, and the last bit is dropped. The result is 23 [@Ito94].

The errors are equal in size, because the bitwise AND plus the bitwise OR of two numbers is the sum of the numbers.

![inline](../media/dct_twinenc_tikz.pdf)

<sub>Figure 30: Two encoders for the same comparators. The second ROM and the averaging are red. The numbers are the example in [@Ito94]</sub>

**Comments:** Reduces the error of a corrupted decision, but does not remove it

In a calculation with a noise of 0.5 LSB, the largest error with a probability above 0.05 ppm was 3 LSB. For a Gray encoder it was 6 LSB.

The transistors of the OR-type ROM were placed in the empty positions of the AND-type ROM, and did not increase the area. The adder is extra [@Ito94].

-->

---

<!--pan_skip: -->

## Twin encoders

![right fit](../media/dct_twinenc_tikz.pdf)

<sub>Noise selects two rows in the ROM</sub>

The mean of an AND and an OR encoder

---

#[fit] Drift and flicker noise

<!--pan_doc:

Auto-zeroing leaves a residual offset from charge injection and noise folding. The offset also drifts with temperature, and the transistors have $1/f$ noise. The techniques in this section reduce offset, drift and $1/f$ noise in converters for low-frequency signals, such as weighing scales and temperature sensors.

-->

---

<!--pan_doc:

## Chopping

**Problem:** The offset and the $1/f$ noise of the amplifier are at the same frequency as the signal

**Solution:** Modulate the signal to a higher frequency before the amplifier, and demodulate it after

The input is multiplied by a square wave of plus and minus one, which in a differential circuit is four switches that swap the two wires. The signal passes through the amplifier at the chopping frequency. A second multiplication moves the signal back to DC. The offset and the $1/f$ noise are multiplied once, and end up at the chopping frequency.

Del Signore used chopping in the first integrator of a 20-bit converter [@Signore90], and Yang in an audio converter [@YuQing03]. The errors of the later integrators are divided by the gain of the first.

![inline](../media/dct_chop_tikz.pdf)

<sub>Figure 31: Chopping. The signal (blue) is moved to the chopping frequency and back, while the offset and flicker noise (gray) are moved away from DC. The two choppers are red</sub>

**Comments:** Does not fold noise. The modulated offset is a ripple that must be filtered

In a sigma-delta modulator the ripple is removed by the decimation filter.

The charge injection of the switches gives a residual offset that is proportional to the chopping frequency. The chopping frequency must be higher than the corner frequency of the $1/f$ noise.

-->

---

<!--pan_skip: -->

## Chopping

![right fit](../media/dct_chop_tikz.pdf)

<sub>Offset and $1/f$ noise in the signal band</sub>

Move the signal while it is amplified

---

<!--pan_doc:

## System-level chopping

**Problem:** The chopping switches have a residual offset

**Solution:** Swap the input wires of the converter, and invert the output bits

According to McCartney, chopping of the amplifier only gives an offset drift in the order of 500 nV/$^\circ$C, because of charge injection. With chopping of the complete signal chain in addition, the drift was 10 nV/$^\circ$C [@McCartney97].

The two input wires are swapped at the input of the chip, at a lower rate than the modulator clock. The bit stream is inverted at the same rate by an XOR gate. The offset of all circuits in between is removed: buffer, amplifier and modulator, including offset from digital coupling.

![inline](../media/dct_syschop_tikz.pdf)

<sub>Figure 32: Chopping of a complete converter. The input swap and the XOR gate are red</sub>

**Comments:** The digital filter must settle after each swap

After each swap the filter contains samples with both polarities, and those outputs are discarded. In [@McCartney97] one of three filter outputs is used.

Gulati used the same method in a pipeline [@Gulati01].

-->

---

<!--pan_skip: -->

## System-level chopping

![right fit](../media/dct_syschop_tikz.pdf)

<sub>The chopping switches have an offset</sub>

Swap the input wires, invert the bits

---

<!--pan_doc:

## Fractal chopping

**Problem:** With two or more integrators, an alternating chopping sequence leaves a residual offset

**Solution:** Use a sequence where each half is the inverse of the other half

An incremental converter is a sigma-delta modulator that is reset, runs for a fixed number of cycles, and stops. With one integrator, the offset adds up as $+1 -1 = 0$ with alternating polarity.

With two integrators, the second one accumulates the output of the first, which is $1, 0, 1, 0$, and the sum grows. Quiquempoix used a sequence where each new part is the inverse of the whole previous part [@Quiquempoix06].

| Integrators | Sequence of offset polarity |
|:---|:---|
| 1 | $+-$ |
| 2 | $+--+$ |
| 3 | $+--+-++-$ |

With these sequences the output of the last integrator is zero at the end of the sequence.

![inline](../media/dct_fractal_tikz.pdf)

<sub>Figure 33: The offset accumulated by two integrators, for two sequences of the polarity $p$. With alternating polarity (black) $V_2$ grows. With the fractal sequence (red), where the second half is the inverse of the first, it returns to zero. Inspired by [@Quiquempoix06]</sub>

**Comments:** The offset must be constant during the sequence

The sequence is known in mathematics as the Thue-Morse sequence. The measured offset in [@Quiquempoix06] was 2 $\mu$V, in a 22-bit converter.

-->

---

<!--pan_skip: -->

## Fractal chopping

![right fit](../media/dct_fractal_tikz.pdf)

<sub>Alternating signs leave an offset</sub>

Each half is the inverse of the other

---

<!--pan_doc:

## Noise-shaped chopping clock

**Problem:** The chopping clock and the tones of the modulator intermodulate to DC

**Solution:** Use a chopping clock without discrete tones

A sigma-delta modulator can have tones close to half the sampling frequency. If the chopping frequency is also half the sampling frequency, coupling between the two gives intermodulation products in the signal band.

Wang used the output of a digital sigma-delta modulator with zero input as chopping clock [@Wang01]. The clock is plus or minus one, with a noise-shaped spectrum. Since the power at low frequency is small, the offset and the $1/f$ noise are still moved out of the signal band.

![inline](../media/dct_chopclock_tikz.pdf)

<sub>Figure 34: Spectrum of a square wave chopper clock (blue) and a noise-shaped one (red)</sub>

**Comments:** The offset is converted to noise

The offset is spread out with the spectrum of the clock. The part that is in the signal band adds to the thermal noise.

-->

---

<!--pan_skip: -->

## Noise-shaped chopping clock

![right fit](../media/dct_chopclock_tikz.pdf)

<sub>The chopping clock mixes tones to DC</sub>

A chopping clock without tones

---

#[fit] Element mismatch

<!--pan_doc:

The linearity of an ADC is limited by the linearity of its DAC, and a DAC is a sum of nominally equal elements.

Mismatch can be reduced with area, and gradients with layout. Bastos reported 12 bits [@Bastos98], and Van der Plas 14 bits on 13 mm$^2$ [@vanderPlas99], without calibration.

The techniques in this section reduce the effect of mismatch by other means than area.

-->

---

<!--pan_doc:

## Segmentation

**Problem:** At a major code transition in a binary DAC, all elements change state

At the transition from 0111 to 1000 one large element is turned on, and all the smaller ones are turned off. If the large element is more than one LSB too small, the output decreases when the code increases. In a control loop, this changes the sign of the gain at that code.

**Solution:** Use equal elements for the upper bits, and only add elements when the code increases

The upper bits are equal currents. The next current in the sequence is divided by a binary DAC to give the lower bits. When the code passes the end of the segment, the divided current is moved to the output, and the next current is connected to the divider [@Schoeff79].

![inline](../media/dct_segment_tikz.pdf)

<sub>Figure 35: Segmented DAC with the third segment selected (red). Segments below go to the output, the selected one is divided, and the rest are dumped. Redrawn from [@Schoeff79]</sub>

**Comments:** The DAC is monotonic independent of matching. INL still depends on matching

Schoeff used eight segments, which reduced the matching requirement by a factor of eight. The 12-bit DAC used diffused resistors without trimming.

The number of segmented bits is a trade-off between decoder size and matching [@Bastos98].

-->

---

<!--pan_skip: -->

## Segmentation

![right fit](../media/dct_segment_tikz.pdf)

<sub>All elements change at once</sub>

Equal elements for the upper bits

---

<!--pan_doc:

## Cascaded resistor strings

**Problem:** A resistor string is monotonic, but needs a resistor and a switch for each code

The voltage increases from tap to tap along the string, so the output can't decrease when the code increases. With 14 bits the string has 16 384 taps.

**Solution:** Divide one segment of a coarse string with a second, fine string

Every second tap of the coarse string has a switch to the bus $V_1$, and the others have a switch to $V_2$. The fine string is connected between the two buses [@Post83].

To go to the next segment, only one of the two bus connections moves. The end of the fine string that was the top is now the bottom, so the fine bits are inverted. Both segments include the voltage at the tap that did not move, and the DAC is monotonic also at the transition.

![inline](../media/dct_dacstring_tikz.pdf)

<sub>Figure 36: Two resistor strings with two bits each. In the transition to the next coarse segment, one switch opens and one closes (red), and $V_1$ does not change. Redrawn from [@Post83]</sub>

**Comments:** The fine string draws current from the coarse string. INL still depends on matching

The current in the fine string flows through the coarse switches. Post removed one of the 128 fine resistors, and designed the two switches to have the same total resistance.

Pelgrom connected a fine string with 1024 resistors in parallel with a coarse string of 16 large resistors. The coarse string determines the INL, and current flows between the strings only when they are unequal [@Pelgrom90].

-->

---

<!--pan_skip: -->

## Cascaded resistor strings

![right fit](../media/dct_dacstring_tikz.pdf)

<sub>One resistor and switch for each code</sub>

Divide one segment with a second string

---

<!--pan_doc:

## Interpolation with a constant number of cycles

**Problem:** The offset of a switched-capacitor integrator adds an error in each clock cycle

A DAC can count charge packets into an integrator, but needs $2^N$ cycles. With two integrators in cascade, the first makes a voltage from the upper bits, and the second adds it several times.

The offset of the second integrator is also added in each cycle. If the number of cycles depends on the code, the DAC can be non-monotonic.

**Solution:** Use the same number of cycles in the second integrator for all codes

The first integrator makes a voltage proportional to the upper bits $M$. The second adds it $2^p - L$ times, where $L$ is the value of the $p$ lower bits. The first integrator then gets one more packet, and the second adds the new voltage $L$ times [@Pelgrom88].

$$ V_o \propto (2^p - L)M + L(M + 1) = 2^p M + L $$

![inline](../media/dct_dacinterp_tikz.pdf)

<sub>Figure 37: Calculated voltages for a 7-bit DAC and the code 90. The output (red) is interpolated between 80 and 96. The second integrator always has 16 cycles. Redrawn from [@Pelgrom88]</sub>

**Comments:** Mismatch of the capacitors changes the gain, not the linearity

The offset is added $2^p$ times for all codes, and is constant.

The finite gain of the first amplifier gives an error that increases with the square of the number of cycles. Pelgrom used an amplifier gain of 80 dB for 15 bits in three sections. The output returns to zero for each sample, so a sample-and-hold is needed.

-->

---

<!--pan_skip: -->

## Interpolation with a constant number of cycles

![right fit](../media/dct_dacinterp_tikz.pdf)

<sub>Offset is added in each cycle</sub>

The same number of cycles for all codes

---

<!--pan_doc:

## MOS transistor ladder

**Problem:** An R-2R ladder needs accurate resistors, which are not available in all CMOS processes

A ladder with a low current needs large resistors. If the polysilicon is silicided, the resistance is low, and the resistors are large.

**Solution:** Replace the resistors with equal transistors, and divide the current

At each node in the ladder the current has two paths with the same equivalent $W/L$. Half goes down to the bit switch, and half continues to the next node. The transistors have the same gate voltage. The current divides equally if their curves are equal. The curves do not have to be linear [@Hammerschmied98].

The bit switches are part of the ladder. The high level of the bits is the gate voltage of the other transistors, and a slice of the ladder consists of four equal transistors.

![inline](../media/dct_dacr2r_tikz.pdf)

<sub>Figure 38: Two bits of an R-2R ladder with equal MOS transistors. The current (red) is halved at each node. Redrawn from [@Hammerschmied98]</sub>

**Comments:** The two output rails must have the same voltage

An offset between the output rails gives an error that depends on the code. With 10 mV of offset, Hammerschmied measured a distortion corresponding to 8 to 9 bits in a 10-bit ADC.

Velocity saturation makes the effective length depend on the position in the ladder. A long channel reduces the error, and increases the settling time.

-->

---

<!--pan_skip: -->

## MOS transistor ladder

![right fit](../media/dct_dacr2r_tikz.pdf)

<sub>No accurate resistors</sub>

Equal transistors divide the current

---

<!--pan_doc:

## Switching order

**Problem:** Gradients across the die give a systematic error that accumulates with the code

Oxide thickness, implant dose, supply voltage drop and temperature vary slowly across the die. If the elements are turned on from left to right, the errors add up and give INL.

**Solution:** Turn on the elements in an order where the errors cancel

Start in the middle, and alternate between the right and the left side. A linear gradient then cancels for each pair. Miki called it symmetrical switching [@Miki86].

![inline](../media/dct_gradient_tikz.pdf)

<sub>Figure 39: INL of 32 equal elements with a gradient of $\pm$ 2 % across the row, for two switching orders</sub>

**Comments:** Corrects the systematic part of the mismatch only

A quadratic gradient needs a different sequence. Van der Plas used a sequence that corrects both linear and quadratic gradients in two dimensions, and randomizes the residual error [@vanderPlas99].

The random part of the mismatch is reduced with area [@pelgrom89].

-->

---

<!--pan_skip: -->

## Switching order

![right fit](../media/dct_gradient_tikz.pdf)

<sub>A gradient accumulates with the code</sub>

An order where the errors cancel

---

<!--pan_doc:

## Geometric averaging

**Problem:** A linear gradient across the current sources gives second-harmonic distortion

If each of $N$ sources is a fraction $\alpha$ larger than the one before, the sum of the first $m$ sources has an error that is a parabola in $m$. For a full-scale sine, the second harmonic is $\alpha N/8$ of the signal [@Schouwenaars88].

**Solution:** Turn on the sources from one end for half of the sample period, and from the other end for the other half

In the first half of the period the output is the sum of the first $m$ sources. In the second half it is the sum of the last $m$. The errors have the same size and opposite sign, and the mean over the sample period has no error from the gradient [@Schouwenaars88].

The decoder is not changed. In the second half the upper bits are inverted, and the output line and the dump line are exchanged.

![inline](../media/dct_dacgeo_tikz.pdf)

<sub>Figure 40: Modelled DAC with 16 sources and a gradient of $\pm$ 15 %. (a) Six sources from the left. (b) Six sources from the right (red). (c) INL in units of one source. The mean is zero. After [@Schouwenaars88]</sub>

**Comments:** The switches operate at twice the rate, and the output must be filtered

The difference between the two halves is a ripple, which was removed by the $RC$ filter of the output amplifier.

The method corrects a linear gradient. In the 64 sources on the test chips, a linear gradient dominated in more than half of the samples.

-->

---

<!--pan_skip: -->

## Geometric averaging

![right fit](../media/dct_dacgeo_tikz.pdf)

<sub>A gradient gives second harmonic</sub>

Half the period from each end

---

<!--pan_doc:

## Trimming

**Problem:** The mismatch is constant, but limits every conversion

**Solution:** Measure the error in production test, and store a correction on the chip

Brokaw used laser-trimmed thin-film resistors [@Brokaw78].

Other methods are high current pulses that change the resistance of polysilicon [@Kato84], polysilicon fuses that store a digital code for a correction DAC [@Wit93], an on-chip EPROM [@Mercer96], and charge on a floating gate in the current source [@Hyde03].

![inline](../media/dct_trim_tikz.pdf)

<sub>Figure 41: A laser cut (red) in a thin-film resistor, with calculated current lines and resistance (top). A correction DAC with a memory that is written in the production test (bottom). Inspired by [@Brokaw78] and [@Wit93]</sub>

**Comments:** Adds test time. Stress and temperature change the elements after trimming

Packaging changes the mechanical stress on the die, which changes the resistance. If the trimming is done on the wafer, this error is not corrected.

-->

---

<!--pan_skip: -->

## Trimming

![right fit](../media/dct_trim_tikz.pdf)

<sub>Constant mismatch</sub>

Measure in test, store on the chip

---

<!--pan_doc:

## Dynamic element matching of currents

**Problem:** The two halves of a divided current are not equal

**Solution:** Exchange the two halves periodically, and filter the result

A current $2I$ is divided in $I + \Delta I$ and $I - \Delta I$. The two are exchanged every half clock period, so each output has each of them half of the time. The average is $I$. Van de Plassche called it dynamic element matching [@Plassche76].

![inline](../media/dct_swap_tikz.pdf)

<sub>Figure 42: Dynamic element matching of a current divider. The switches (red) swap the two halves, so the mismatch becomes a ripple at the clock frequency. Redrawn from [@Plassche76]</sub>

**Comments:** The error is the product of the mismatch and the duty cycle error. The ripple must be filtered

The residual error is the mismatch multiplied by the duty cycle error of the clock

$$ \frac{\Delta I_{out}}{I_{out}} = \frac{\Delta t}{t} \frac{\Delta I}{I} $$

With 5 % mismatch and 0.1 % duty cycle error, the residual error is $5 \times 10^{-5}$.

Dividers in a chain give binary weighted currents. This was used in a 14-bit SAR [@Plassche82].

In [@Plassche76] each bit used an external capacitor to filter the ripple.

-->

---

<!--pan_skip: -->

## Dynamic element matching of currents

![right fit](../media/dct_swap_tikz.pdf)

<sub>The two halves are not equal</sub>

Exchange them, and filter

---

<!--pan_doc:

## Element rotation

**Problem:** The same elements are used for the same code, which gives distortion

In a DAC with eight unit elements and a fixed selection, code 3 always turns on elements 1, 2 and 3. The mismatch of those elements is an error that depends on the signal.

**Solution:** Let the code select which elements to use, in rotation

In data weighted averaging, each sample starts at the element after the last one used [@baird95]. All elements are used equally often. The sum of the mismatch errors is zero for each full rotation, so the error is first-order noise-shaped.

![inline](../media/dct_dwa_tikz.pdf)

<sub>Figure 43: Eight unit elements over six samples. (a) A fixed selection always uses the first elements. (b) Data weighted averaging starts where the previous sample stopped</sub>

**Comments:** Needs oversampling, since the mismatch error is moved to high frequency

In a multi-bit sigma-delta modulator the errors of the feedback DAC are added at the input, and are not shaped by the loop. A 1-bit DAC has two levels and is inherently linear, while a multi-bit DAC is not. Nys reported 19 bits of resolution with element rotation [@Nys97].

With a constant input the rotation is periodic, which gives tones. Randomization and second-order mismatch shaping [@Yasuda98] reduce the tones.

-->

---

<!--pan_skip: -->

## Element rotation

![right fit](../media/dct_dwa_tikz.pdf)

<sub>The same code uses the same elements</sub>

Start where the last code stopped

---

<!--pan_doc:

## Element rotation with two pointers

**Problem:** With one pointer the rotation of the elements is periodic, and gives tones that depend on the signal

**Solution:** Use two independent pointers

In bidirectional rotation the odd samples rotate to the right, and the even samples to the left. Each direction has its own pointer [@Fujimori00]. The jump between the two pointers is almost random, which breaks the periodic pattern.

In partitioned rotation the DAC is divided in two halves. The code is split in two equal parts, and each half has its own pointer [@Vleugels01].

![inline](../media/dct_bidwa_tikz.pdf)

<sub>Figure 44: Selection of eight elements over six samples. Red is the first element of each sample. Redrawn from [@Fujimori00] and [@Vleugels01]</sub>

**Comments:** The noise in the signal band is higher than with one pointer

Fujimori explains the higher noise with a less efficient rotation. In the partitioned DAC, a difference between the mean of the two halves gives white noise.

Kuo used one pointer and 16 elements for a 4-bit DAC, instead of 15. The additional element moves the tones out of the signal band [@Tai-Haur02].

The selection adds delay in the feedback loop. Miller calculated the pointer from the previous samples, outside the loop. A 6-bit DAC then had a delay of seven transmission gates [@Miller03].

-->

---

<!--pan_skip: -->

## Element rotation with two pointers

![right fit](../media/dct_bidwa_tikz.pdf)

<sub>One pointer gives tones</sub>

Two independent pointers

---

<!--pan_doc:

## Noise-shaped segmentation

**Problem:** A multi-bit DAC with element rotation needs one element for each level

With 6 bits there are 64 elements and a large rotation circuit. If the word is split in upper and lower bits, with one DAC for each part, the number of elements is smaller. Each part then contains distortion and noise that is not shaped. They cancel in the sum only if the gain ratio of the two DACs is exact.

**Solution:** Split the word with a sigma-delta modulator, so that the smaller part contains only shaped noise

A first-order digital modulator reduces the 6-bit word $A$ to the 4-bit word $B$. The difference $C = A - B$ is the quantization noise of this modulator, shaped to high frequency. Each word has its own element rotation and its own DAC [@Adams98].

If the gain of the second DAC is wrong by a fraction $\varepsilon$, the output is

$$ B + (1 + \varepsilon)C = A + \varepsilon C $$

The error is shaped noise, and has no signal component.

![inline](../media/dct_dacseg_tikz.pdf)

<sub>Figure 45: Noise-shaped segmentation. The word $C$ (red) is the difference between the input and the output of a modulator. Redrawn from [@Adams98]</sub>

**Comments:** The gain error can be up to 1 %. Needs oversampling

In simulation, 1 % of gain error gave an SNR of 110 dB. A modulator of higher order gives a larger $C$, and more elements in the second DAC.

Nguyen split an 8-bit word in three parts, with weights of 16, 4 and 1 [@nguyen08].

-->

---

<!--pan_skip: -->

## Noise-shaped segmentation

![right fit](../media/dct_dacseg_tikz.pdf)

<sub>One element for each level</sub>

The small part has only shaped noise

---

<!--pan_doc:

## Sign-magnitude currents

**Problem:** At zero signal, half of the current sources are connected to the output

In a DAC with offset binary code, zero signal is the middle of the range. The sources that generate the mid-range current add noise and glitches, but do not contribute to a small signal.

**Solution:** Use sources for the positive signal, and sinks for the negative signal

The sign of the code selects the type, and the magnitude selects the number of elements. At zero signal all elements are disconnected from the output, and a small signal uses at most one [@Schouwenaars91].

![inline](../media/dct_signmag_tikz.pdf)

<sub>Figure 46: Three sources and three sinks, with the switches for the code +2 (red). Below the output current is the number of connected elements, with sign-magnitude (red) and with offset binary code. Inspired by [@Schouwenaars91]</sub>

**Comments:** A difference between the sources and the sinks gives second-harmonic distortion

Schouwenaars used 15 sources and 15 sinks, with one extra of each. The difference between the two extra currents was integrated, and the integrator adjusted the reference of the sinks.

The element then has the three levels +1, 0 and -1. Nguyen rotated elements with three levels in a sigma-delta DAC [@nguyen08]. The rotation shapes the mismatch between the elements. It does not shape the mismatch between +1 and -1 in one element.

This mismatch changes the common mode of a differential output, and cancels in the difference. A fast common-mode feedback circuit removed it from the single-ended outputs.

-->

---

<!--pan_skip: -->

## Sign-magnitude currents

![right fit](../media/dct_signmag_tikz.pdf)

<sub>Half of the sources are on at zero</sub>

Sources for plus, sinks for minus

---

<!--pan_doc:

## Current copying

**Problem:** Matched current sources need area

**Solution:** Copy one reference current into each source, one at a time

During calibration the reference current flows into $M_1$ with gate and drain connected. The gate voltage settles to the value where the transistor carries $I_{ref}$, independent of mismatch in $V_{TH}$ and $W/L$.

When the gate switch opens, the gate capacitance holds the voltage, and the transistor sinks $I_{ref}$ from the output [@Groeneveld89].

![inline](../media/dct_curcal_tikz.pdf)

<sub>Figure 47: A current source that calibrates itself. The gate capacitance stores the gate voltage needed for the reference current. Redrawn from [@Groeneveld89]</sub>

**Comments:** Charge injection and leakage at the gate limit the accuracy

The switch injects charge on the gate when it opens, and the gate voltage changes with leakage. Groeneveld placed a fixed source with about 90 % of the current in parallel. $M_1$ carries the remaining 10 %, which reduces the effect of an error on its gate.

A source can't be calibrated and used at the same time. With $N+1$ sources, one is calibrated while $N$ are in use. The same method was later used for stages in a pipeline [@Ingino98].

-->

---

<!--pan_skip: -->

## Current copying

![right fit](../media/dct_curcal_tikz.pdf)

<sub>Matching needs area</sub>

Copy one reference into each source

---

<!--pan_doc:

## Trimming a source in use

**Problem:** A current source is disconnected from the output while it is calibrated

In [Current copying](#current-copying) a spare source replaces the one that is calibrated. The sources are switched in and out at the calibration rate. If they are unequal in dynamic behavior, this gives tones at the output.

**Solution:** Measure the current on the supply side of the source

The current that goes into the ground is the same as the current at the output. Bugeja placed a switch and two equal resistors between the source and ground [@Bugeja00].

One resistor is common for all the sources. One source at a time is connected to it, and a sigma-delta modulator measures the voltage. A calibration DAC then adjusts a trim transistor with 5 to 10 % of the current. The gate voltage is held on a capacitor.

![inline](../media/dct_dactrim_tikz.pdf)

<sub>Figure 48: A current source that is measured while it is in use. The red switch connects it to the common resistor $R_M$ or to the dummy resistor $R_D$. Redrawn from [@Bugeja00]</sub>

**Comments:** The resistors need headroom, and the measurement must be more accurate than the DAC

The voltage across the resistor was 175 mV. The two resistors must be equal, so that the output current does not change when the switch moves.

The reference was the sum of the currents of the lower bits, measured with the same resistor and the same modulator. The offset of the modulator then cancels.

-->

---

<!--pan_skip: -->

## Trimming a source in use

![right fit](../media/dct_dactrim_tikz.pdf)

<sub>Calibration disconnects the source</sub>

Measure on the supply side

---

<!--pan_doc:

## Semi-digital filter

**Problem:** A 1-bit DAC is linear, but has a large out-of-band quantization noise

A 1-bit DAC has two levels, and is inherently linear. The quantization noise at high frequency must be removed by an analog filter.

**Solution:** Make the reconstruction filter from 1-bit DACs

The bit stream goes through a shift register, and each tap switches a current. The sum of the currents is the bit stream filtered by an FIR filter, where the currents are the coefficients [@Su93].

![inline](../media/dct_semidigital_tikz.pdf)

<sub>Figure 49: Semi-digital filter. Each current source (red) is a filter coefficient and a 1-bit DAC. Redrawn from [@Su93]</sub>

**Comments:** Mismatch changes the filter response, not the linearity

Each current source is switched by the same signal with a different delay. An error in a current is an error in a filter coefficient, which changes the stop band attenuation.

-->

---

<!--pan_skip: -->

## Semi-digital filter

![right fit](../media/dct_semidigital_tikz.pdf)

<sub>A 1-bit DAC has large noise out of band</sub>

Build the filter from 1-bit DACs

---

<!--pan_doc:

## Time and capacitor multiplexing

**Problem:** Mismatch between the capacitors of a multi-bit DAC gives distortion

**Solution:** Use the same sampling capacitor for all the elements, one after the other

The conversion period is divided in $N+1$ subintervals. In subinterval $k$, the holding capacitor $C_k$ is connected in the feedback of the amplifier. A charge packet from the sampling capacitor $C_0$ is moved to it. The packet is $V_R C_0$ if $k$ is smaller than or equal to the code, and otherwise zero.

In the last subinterval all the holding capacitors are connected in parallel, and the charges are added [@Peicheng95].

![inline](../media/dct_dactcm_tikz.pdf)

<sub>Figure 50: (a) The circuit in one subinterval. All packets come from $C_0$ (red). (b) The packets for the code 3 with four holding capacitors. Redrawn from [@Peicheng95]</sub>

**Comments:** The error is the mismatch divided by the gain of the amplifier

With finite gain $A_0$, a small part of each packet stays on $C_0$

$$ Q_k = V_R C_0 \left(1 - \frac{C_0}{A_0 C_k}\right) $$

The size of $C_k$ only matters in this error term. A mismatch of 1 % and a gain of 60 dB is sufficient for 16 bits of linearity. The output must be used as a charge, to avoid the voltage coefficient of the holding capacitors.

The amplifier must settle $N$ times in each conversion period. The paper reports a DAC with five levels.

-->

---

<!--pan_skip: -->

## Time and capacitor multiplexing

![right fit](../media/dct_dactcm_tikz.pdf)

<sub>Capacitor mismatch gives distortion</sub>

One capacitor makes all the packets

---

<!--pan_doc:

## Pulse-width output

**Problem:** A modulator output with several levels needs a DAC with matched elements

**Solution:** Convert the level to the width of a pulse, and use a 1-bit DAC

A ROM converts the code from the modulator to a bit pattern, which is sent out in series. The bits form a pulse with a width proportional to the code. A flip-flop retimes the pulse and drives a CMOS inverter and a low-pass filter [@Matsuya89].

The levels are given by time from one clock, and not by matched elements. Matsuya used pulses with seven levels after a modulator with an oversampling ratio of 64.

![inline](../media/dct_pwmdac_tikz.pdf)

<sub>Figure 51: The code is converted to a pulse (red) with a width of $D$ clock periods, and an inverter is the 1-bit DAC. The dashed line is the average of each pulse. Inspired by [@Matsuya89]</sub>

**Comments:** Needs a faster clock, and unequal transistors in the inverter give distortion

The time resolution of the pulse must be a fraction of the sample period of the modulator.

If the on-resistances of the PMOS and the NMOS are different, the output has a second harmonic. Matsuya used two inverters with complementary signals. The second harmonic and the DC component cancel in the difference, and noise from the supply is reduced.

-->

---

<!--pan_skip: -->

## Pulse-width output

![right fit](../media/dct_pwmdac_tikz.pdf)

<sub>Several levels need matched elements</sub>

The level is the width of a pulse

---

<!--pan_doc:

## Digital calibration

**Problem:** Analog accuracy does not improve with technology scaling

**Solution:** Measure the weight of each element, and correct the sum in digital

The output of a SAR or a pipeline is the sum

$$ D_{out} = \sum_i w_i D_i $$

where the weights are nominally $w_i = 2^i$. The actual weights are given by the capacitors and the amplifiers. If the actual weights are known and used in the sum, the output is correct.

Lee measured the capacitors in a SAR at start-up, and corrected the ratio errors in a 15-bit converter [@Lee84]. Maio calibrated a DAC in 1981. A capacitor and a current source generated a ramp with a linearity of 17 bits as reference, and the errors of the DAC were stored in a RAM [@Maio81].

Karanicolas calibrated a pipeline. The decision was forced both ways at the same input, and the later stages measured the size of the step [@Karanicolas93].

![inline](../media/dct_calib_tikz.pdf)

<sub>Figure 52: Integral non-linearity of a modelled 12-bit pipeline where the gain of the three first stages is 1.98 and not 2. The analog circuit is the same in both plots, only the weights in the sum differ</sub>

**Comments:** Corrects wrong weights. Does not correct information lost by overrange

If the stage gain is too high, the residue exceeds the range of the next stage, and the information is lost. Karanicolas used a nominal gain of 1.93 to avoid this, and added stages to recover the resolution.

Calibration at start-up does not follow later changes in temperature and supply.

-->

---

<!--pan_skip: -->

## Digital calibration

![right fit](../media/dct_calib_tikz.pdf)

<sub>The weights are not accurate</sub>

Measure them, correct in digital

---

<!--pan_doc:

## Split ADC

**Problem:** The weights drift, and the conversion can't be interrupted for calibration

Background calibration estimates the error while an unknown signal is converted. Earlier methods added a pseudo-random signal, and correlated for it at the output [@Ming01] [@Siragusa04]. The input is noise in the correlation, which gives a long averaging time.

**Solution:** Split the ADC in two halves that convert the same input, and compare the outputs

The mean of the two halves is the output. The difference is zero if the weights are correct [@McNeill05].

The input is common to both halves, and cancels in the difference.

![inline](../media/dct_split_tikz.pdf)

<sub>Figure 53: Split ADC. The difference between the two halves is free of the input signal, and drives the calibration (red)</sub>

**Comments:** The two halves must make different decisions for the same input

Each half has half the capacitance, half the current and twice the noise power. The noise of the mean equals the noise of the unsplit converter.

The calibration in [@McNeill05] converged in about 10 000 conversions.

If the two halves make the same decisions, they have the same error, and the difference does not show it.

-->

---

<!--pan_skip: -->

## Split ADC

![right fit](../media/dct_split_tikz.pdf)

<sub>No time to calibrate</sub>

Two halves convert the same input

---

<!--pan_doc:

## Self-configured capacitors

**Problem:** Trimming a multi-bit DAC needs a trim network for each element

**Solution:** Split each capacitor into smaller parts, and search for the grouping with the smallest mismatch

The mismatch of the parts is random. In some groupings, parts that are too large end up together with parts that are too small, and the sums are close to equal. The errors of the parts are used as the correction.

Ray made four DAC capacitors from 32 parts. A digital circuit generated a pseudo-random grouping. The later stages of the pipeline measured the mismatch between the four groups, and the grouping was stored if the spread was smaller than the previous minimum [@ray07].

![inline](../media/dct_selfcap_tikz.pdf)

<sub>Figure 54: Two capacitors made from six parts, with the error of each part in 0.01 %. The three red parts are $C_1$, and the errors in each capacitor add to zero. Below, a calculated random search with 32 parts in four capacitors. Inspired by [@ray07]</sub>

**Comments:** Runs before normal operation. Each part needs switches and an address

In simulation, most of the improvement came in the first 500 to 1000 trials. With 0.1 % mismatch in the capacitors, a matching of 13 to 14 bits was estimated.

The search was done for the last calibrated stage first, because the later stages are used in the measurement of the earlier ones.

The correction does not follow changes after the search. Ray assumed that capacitor errors change little with time and temperature [@ray07].

-->

---

<!--pan_skip: -->

## Self-configured capacitors

![right fit](../media/dct_selfcap_tikz.pdf)

<sub>A trim network for each element</sub>

Search for the grouping that matches

---

<!--pan_doc:

## Mismatch noise cancellation

**Problem:** Dynamic element matching converts mismatch to noise, and the noise is in the signal band

In an oversampled converter the noise from the element matching can be shaped out of the signal band. In a Nyquist rate pipeline all frequencies are used, and the noise reduces the signal-to-noise ratio.

**Solution:** The selection pattern is known, so estimate the noise with correlation and subtract it

The elements in the DAC of the first stages are selected with pseudo-random sequences $s_k[n]$ with zero mean. The noise from the mismatch is then

$$ e[n] = \sum_k \Delta_k s_k[n] $$

where the constants $\Delta_k$ are given by the mismatch. The later stages digitize the residue, which contains the noise. A digital circuit multiplies this code by each sequence and averages the result, which gives an estimate of $\Delta_k$. The noise is calculated from the estimates, and subtracted from the output [@Siragusa04].

![inline](../media/dct_mnc_tikz.pdf)

<sub>Figure 55: The digitized residue is correlated with the sequence $s_k$, and the estimated noise is subtracted (red). Below, the calculated estimate for $\Delta_k = 0.2$ against the number of samples. The gray curves are the standard deviation. Inspired by [@Siragusa04]</sub>

**Comments:** Runs during normal operation, and has a long averaging time

The input signal is noise in the correlation. The accuracy depends on the number of samples in the average.

Yu included the feedback capacitor in the random selection. The mismatch between the feedback capacitor and the DAC capacitors is then also converted to noise and cancelled, which removes the gain error from capacitor mismatch [@yu01].

-->

---

<!--pan_skip: -->

## Mismatch noise cancellation

![right fit](../media/dct_mnc_tikz.pdf)

<sub>Element matching gives noise in the band</sub>

The pattern is known, subtract the noise

---

#[fit] Calibration during conversion

<!--pan_doc:

A calibration measures the errors of the converter with a known signal. The input signal must be sampled at a constant rate at the same time.

The techniques in this section make time for the calibration, move the measurement to a second converter, or add the test signal to the input. The [split ADC](#split-adc) solves the same problem with two equal halves.

-->

---

<!--pan_doc:

## Calibration queue

**Problem:** There is no free time for calibration when the input is converted continuously

**Solution:** Run the converter faster than the sampling, and store samples in a queue

The input is sampled at a constant rate $f_s$ by a chain of sample-and-hold circuits. The converter takes the oldest sample each time it is ready. The conversion rate is higher than $f_s$, so the number of stored samples decreases. When the queue is empty, the converter has time for a calibration. The input samples that arrive in this time wait in the queue [@Erdogan99].

![inline](../media/dct_queue_tikz.pdf)

<sub>Figure 56: Calibration queue with two sample-and-hold circuits. A conversion takes 0.75 periods and a calibration (red) takes 1.5 periods. After six samples the queue is empty and there is time for a new calibration. Redrawn from [@Erdogan99]</sub>

**Comments:** Each sample-and-hold in the queue adds noise

With two circuits in the queue the calibration can take up to two sampling periods. Erdogan estimated that the second circuit increases the input-referred noise power by a factor between 1 and 1.5 [@Erdogan99].

Blecker used one circuit in the queue. The calibration must then finish within one sampling period, and each measurement is less accurate. A small step in the adaptation averages many measurements [@Blecker03].

-->

---

<!--pan_skip: -->

## Calibration queue

![right fit](../media/dct_queue_tikz.pdf)

<sub>No free time for calibration</sub>

Convert faster, store the samples

---

<!--pan_doc:

## Skip-and-fill

**Problem:** There is no free time for calibration, and extra sampling circuits add noise

**Solution:** Skip one input sample, use the time for calibration, and calculate the missing sample

A conversion is chosen at random and skipped. In that period the converter measures one step of the calibration with a known voltage, usually the reference. The missing output is calculated from the samples before and after with nonlinear interpolation.

Kwak measured 30 segment errors for each of the two first 5-bit stages in a pipeline. One error is measured for each skipped sample, so a full calibration is spread over a long time [@Kwak97].

![inline](../media/dct_skipfill_tikz.pdf)

<sub>Figure 57: One sample is skipped, and the ADC converts the reference in that period. The missing value (red) is calculated from the three samples before and the three samples after. Inspired by [@Kwak97]</sub>

**Comments:** The input can't use the full Nyquist band

With 22 coefficients the interpolation is accurate to 16 bits for inputs up to 2/3 of the Nyquist frequency. A higher bandwidth needs a polynomial of higher order [@Erdogan99].

The method can be used for any type of converter. In [@Kwak97] the memory and arithmetic for the calibration were outside the chip.

A [calibration queue](#calibration-queue) needs no interpolation, but has extra sample-and-hold circuits in the signal path.

-->

---

<!--pan_skip: -->

## Skip-and-fill

![right fit](../media/dct_skipfill_tikz.pdf)

<sub>No free time for calibration</sub>

Skip a sample, calculate it afterwards

---

<!--pan_doc:

## Slow reference ADC

**Problem:** A fast converter has errors, and an accurate converter is slow

**Solution:** Let a slow and accurate converter digitize a few of the same samples

The fast converter digitizes all samples. The slow one digitizes one of every $M$. When both have converted the same sample, the difference is the error of the fast converter. An adaptive digital filter adjusts the weights of the fast converter until the mean-squared error is at the minimum.

Wang used a cyclic converter as the slow one, for a pipeline with 13 stages. Seven parameters were adjusted: the gain of the five first stages, the gain of the rest, and an offset [@Xiaoyue04].

![inline](../media/dct_refadc_tikz.pdf)

<sub>Figure 58: The slow ADC converts one of every $M$ samples. The difference between the two converters adjusts the weights of the fast ADC (red). Below, the samples for $M = 5$. Inspired by [@Xiaoyue04]</sub>

**Comments:** The linearity after calibration is limited by the slow converter

The slow converter is not in the signal path. It can be stopped and calibrated at any time, without an effect on the output. The calibration is then nested: a known voltage calibrates the cyclic converter, and the cyclic converter calibrates the pipeline.

The noise of the slow converter is averaged in the adaptation, so it can have a low power. One sample-and-hold amplifier in front of both converters gives them the same sample [@Xiaoyue04].

-->

---

<!--pan_skip: -->

## Slow reference ADC

![right fit](../media/dct_refadc_tikz.pdf)

<sub>Fast is not accurate</sub>

A slow, accurate ADC checks some samples

---

<!--pan_doc:

## Signal-dependent dither

**Problem:** A test signal added to the input takes signal range, and a small one needs a long averaging time

The stage gain can be measured with a pseudo-random dither, added to the input and found again with correlation. The measurement error is proportional to the input divided by the dither, and one more bit of accuracy needs four times as many samples. The sum of input and dither must stay within the range of the stage.

**Solution:** Select the dither from the input level, so that a large dither always fits

Two comparators divide the range in three. In the middle, the dither is $\pm 2/3$. Above, it is $0$ or $-4/3$, and below it is $4/3$ or $0$. The difference between the two choices is the same for all inputs, and the sum stays within the range [@shu08].

![inline](../media/dct_sigdither_tikz.pdf)

<sub>Figure 59: Input plus dither for the two values of the pseudo-random bit (red and blue). A fixed dither (a) reduces the input range. A signal-dependent dither (b) is larger, and allows the full range. Redrawn from [@shu08]</sub>

**Comments:** Two more comparators in each calibrated stage

Compared to a fixed dither of 1/4, Shu calculated 3 bits higher accuracy for the same number of samples.

The prototype did not add dither for large inputs. The calibration time of the first stage then depends on the input signal [@shu08].

-->

---

<!--pan_skip: -->

## Signal-dependent dither

![right fit](../media/dct_sigdither_tikz.pdf)

<sub>Dither takes signal range</sub>

The input level selects the dither

---

#[fit] DAC switching errors

<!--pan_doc:

Static matching determines the output of a DAC after settling. In applications where the complete waveform is used, such as transmitters, audio and the feedback of a continuous-time sigma-delta modulator, errors during the transitions also matter.

-->

---

<!--pan_doc:

## Switch driver crossing point

**Problem:** If both switches in a current cell are off during a transition, the current source leaves saturation

A current steering DAC directs each current to one of two outputs with a differential pair. If both transistors are off during the transition, the current discharges the common source node, and the current source leaves saturation. When a transistor turns on, the node is charged from the output, which gives a glitch.

**Solution:** Set the crossing point of the gate signals so that both switches are on during the transition

![inline](../media/dct_crossing_tikz.pdf)

<sub>Figure 60: Current cell and gate signals (red). (a) The gates cross below the turn-on voltage, and node X falls. (b) They cross above it, and node X stays</sub>

**Comments:** The glitch depends on the code, and gives distortion

Wu used different rise and fall times to set the crossing point [@Tien-Yu-Wu95]. Bastos used the delay in the latch, and adjusted the crossing point with the supply of the latch [@Bastos98]. A lower gate swing reduces the coupling through the gate-drain capacitance.

-->

---

<!--pan_skip: -->

## Switch driver crossing point

![right fit](../media/dct_crossing_tikz.pdf)

<sub>Both switches off</sub>

Cross where both are on

---

<!--pan_doc:

## Sampled drive signals

**Problem:** The two drive signals of a current switch do not change at the same time

The true and the complement output of a latch have different delays, and the level shifters after the latch add more. The skew was 1 to 2 ns for each. The timing error is different for each bit, and gives a glitch that depends on the code [@Mercer94].

**Solution:** Sample the drive signals on capacitors, and hold them while the data changes

Mercer placed a switch in series with each drive signal, and used the gate capacitance of the next stage to hold the voltage. The switches open before the latches change, and close when all the signals have settled. All drive signals then change at the edge of one hold signal [@Mercer94].

![inline](../media/dct_sampdrive_tikz.pdf)

<sub>Figure 61: Current switch where the drive signals are sampled on capacitors. The switches (red) are off while $V_1$ and $V_2$ change, and both base voltages then change at the same time. Redrawn from [@Mercer94]</sub>

**Comments:** The hold signal must have low jitter, and its charge injection reaches the output

The switches injected charge on both drive signals, and gave a common shift of 150 mV during the hold pulse. This couples to the output as one positive and one negative spike with the same area, for all codes.

-->

---

<!--pan_skip: -->

## Sampled drive signals

![right fit](../media/dct_sampdrive_tikz.pdf)

<sub>The two gate signals are skewed</sub>

Hold them while the data changes

---

<!--pan_doc:

## Data multiplexing

**Problem:** Decoders and latches limit the sample rate, and skew between the bits gives glitches

In a segmented DAC the upper bits go through a decoder. The outputs of the decoder change at different times, and are wrong until the slowest path has settled.

**Solution:** Use two decoders at half the rate, and switch between them when the data has settled

The input is two data streams at half of the sample rate, with half a data period of offset. A switch in front of the current switches selects the decoder that has settled, while the other decoder changes [@Maio85].

The output changes at both edges of the clock. The clock determines the timing of all the bits, so no latches are needed to align the data.

![inline](../media/dct_dacmux_tikz.pdf)

<sub>Figure 62: Data multiplexing. The decoders are wrong in the gray intervals, and the switch (red) selects the other decoder. Redrawn from [@Maio85]</sub>

**Comments:** The clock must have a duty cycle of 50 %

An error in the duty cycle is a timing error for every second sample. Nojima generated the clock with a divide-by-two circuit for this reason [@Nojima90].

Watanabe used the method with two memories at half the rate for a display with a color map [@Watanabe88].

Two complete DACs with a switch at the output also double the rate. The gains of the two DACs must then be equal, and the switching noise is at the output [@Maio85].

-->

---

<!--pan_skip: -->

## Data multiplexing

![right fit](../media/dct_dacmux_tikz.pdf)

<sub>Skew in the decoder gives glitches</sub>

Two decoders, use the settled one

---

<!--pan_doc:

## Cascoded current source

**Problem:** The output impedance of the DAC depends on the code

Each current source connected to the output has an output impedance $Z_0$ in parallel with the load $R_L$. The total impedance depends on the number of sources that are on, which gives nonlinearity.

**Solution:** Increase the output impedance of each current cell with a cascode

$$ INL \approx \frac{R_L N^2}{4 Z_0} \text{ LSB} $$

Here $N$ is the number of unit sources. With $R_L$ = 50 $\Omega$, $N$ = 1024 and an INL of 0.5 LSB, $Z_0$ must be 26 M$\Omega$.

![inline](../media/dct_cascode_tikz.pdf)

<sub>Figure 63: Current cell with a cascode (red), and the calculated output impedance with and without it. The dashed line is the requirement of 6.5 M$\Omega$ in the text. Inspired by [@vanderBosh01]</sub>

**Comments:** The output impedance decreases with frequency because of capacitance

The capacitance at the internal nodes of the cell reduces the impedance at high frequency. Van den Bosch calculated that a 10-bit converter with 60 dB distance to the second harmonic needs 6.5 M$\Omega$ in each cell, up to the highest signal frequency [@vanderBosh01].

A differential output cancels the second harmonic.

-->

---

<!--pan_skip: -->

## Cascoded current source

![right fit](../media/dct_cascode_tikz.pdf)

<sub>Output impedance depends on the code</sub>

A cascode in each cell

---

<!--pan_doc:

## Return to zero

**Problem:** With unequal rise and fall times, the area of a pulse depends on the previous bit

If the waveform is held for the full period, a run of three ones has one rising edge, while three isolated ones have three. With unequal edges, the area for each one then depends on the neighbouring bits. This is called intersymbol interference, and gives distortion and noise.

**Solution:** Return to zero between samples

Each one then has one rising and one falling edge, independent of the neighbouring bits. The error is the same for each one, and gives no distortion.

Bugeja used a switch at the output of the DAC, which connects the output after the DAC has settled, and disconnects it before the next change [@Bugeja99]. The transients during the update are not visible at the output. Choe used return to zero at 1.6 GS/s [@Choe05].

![inline](../media/dct_rtz_tikz.pdf)

<sub>Figure 64: Two switches (red) connect and discharge the output. Below, the output for the same bits without (NRZ) and with (RZ) return to zero, with the area of each pulse in clock periods. The error from the slow rising edge is red. Inspired by [@Bugeja99]</sub>

**Comments:** The signal is halved, and the step size increases

The output is on for half of the period, so the signal is 6 dB lower. There are two edges for each one, which increases the sensitivity to jitter.

The shorter pulse gives a sinc response with the first zero at $2 f_s$, so the attenuation in the second Nyquist band is lower. Choe used the second band as output.

-->

---

<!--pan_skip: -->

## Return to zero

![right fit](../media/dct_rtz_tikz.pdf)

<sub>The pulse depends on the previous bit</sub>

Go to zero between samples

---

<!--pan_doc:

## Dual return to zero

**Problem:** Return to zero has large steps at the output

**Solution:** Add two return-to-zero waveforms with half a period offset

Adams used two return-to-zero DACs with the same data, and delayed one of them by half a clock period [@Adams98]. One is on while the other is at zero, and the sum is close to a continuous waveform.

Neither of the two waveforms has intersymbol interference, so the sum has none.

![inline](../media/dct_rz_tikz.pdf)

<sub>Figure 65: The same bits with slow rising and fast falling edges. Top: hold for the full period. Middle: return to zero. Bottom: the sum of two return-to-zero waveforms (red), half a period apart</sub>

**Comments:** Needs twice the number of current sources

With unequal edges the sum has a notch between two equal bits. The area of the notch is the same for all bits, so the area for each one is independent of the neighbouring bits.

Nguyen used return to zero in the first integrator of a continuous-time sigma-delta modulator to remove intersymbol interference [@Nguyen05].

-->

---

<!--pan_skip: -->

## Dual return to zero

![right fit](../media/dct_rz_tikz.pdf)

<sub>Large steps at the output</sub>

Two waveforms, half a period apart

---

<!--pan_doc:

## Hold during the transition

**Problem:** Return to zero removes intersymbol interference, but the output has large steps

**Solution:** Disconnect the current sources during the transition, and hold the output on capacitors

The current cells go to an amplifier with a resistor and a capacitor in the feedback. A hold pulse starts at each clock edge. Two switches disconnect the cells from the amplifier, and a third connects the two summing lines to each other. The data changes during the hold pulse [@nguyen08].

The current into the amplifier returns to zero in each period, so the edges of the data do not affect the output. The voltage does not return to zero, because the capacitors hold it.

![inline](../media/dct_dachold_tikz.pdf)

<sub>Figure 66: One current cell and the output stage in the conversion phase. The switches $S_1$ and $S_2$ open and $S_3$ closes (red) while the data changes. Redrawn from [@nguyen08]</sub>

**Comments:** The hold pulse must be longer than the transition

The length of the hold pulse is not critical, as long as the transients settle before it ends. The output amplifier needs less bandwidth and slew rate than with a return to zero of the voltage.

Bugeja did not disconnect the DAC. Three transistors short the outputs in the first half of each period, and the output is attenuated while the sources settle. This halves the signal, as in return to zero [@Bugeja00].

-->

---

<!--pan_skip: -->

## Hold during the transition

![right fit](../media/dct_dachold_tikz.pdf)

<sub>The data edges reach the output</sub>

Disconnect, and hold on capacitors

---

<!--pan_doc:

## Oscillating current pulse

**Problem:** Clock jitter changes the charge delivered by the DAC

The charge error is $\Delta Q = \Delta I \times \Delta t$, where $\Delta I$ is the step and $\Delta t$ the timing error. In [Continuous-time loops](#continuous-time-loops) the current at the edge is reduced with a switched-capacitor DAC. Another method is to reduce $\Delta I$ with a multi-bit DAC. Adams used 6 bits to reach the noise specification with 100 ps of jitter [@Adams98]. Yan used 5 bits without return to zero [@Yan04].

**Solution:** Use an oscillating current, and change the data when the current is zero

Luschas modulated the current source with a sine wave [@Luschas04]. The data changes when the current is zero, which reduces the charge error from timing errors.

![inline](../media/dct_pulse_tikz.pdf)

<sub>Figure 67: Three modelled current pulses with the same charge, and a clock edge that is 6 % of a period late. The extra charge (red) is 6 % for the constant current, 0.01 % for the capacitor and 0.1 % for the sine</sub>

**Comments:** The oscillation must be locked to the data clock

The oscillation moves the signal up in frequency, so the DAC also has the function of a mixer. With a clock of 514 MHz, the output was at 942 MHz.

The phase noise of the oscillation is added to the output.

-->

---

<!--pan_skip: -->

## Oscillating current pulse

![right fit](../media/dct_pulse_tikz.pdf)

<sub>Jitter changes the charge</sub>

Change the data when the current is zero

---

<!--pan_doc:

## Asynchronous sample clock

**Problem:** The clock that comes with the data has jitter, and sets the timing of the DAC

An oversampled DAC needs a clock at a multiple of the sample rate. The clock is often recovered from the data stream with a phase-locked loop, and its jitter is an error at the DAC output.

**Solution:** Run the DAC from a separate clock with low jitter, and change the sample rate in digital

A digital phase-locked loop measures the rate of the input samples, and generates a clock at 128 times this rate from the master clock. The interpolation filter runs from the generated clock. A digital hold register then repeats the data at the rate of the master clock, and the modulator and the DAC are clocked from the master clock [@Kwan96].

The loop filters the jitter of the input clock. The rate of the DAC does not change with the rate of the input.

![inline](../media/dct_asrc_tikz.pdf)

<sub>Figure 68: The hold register, the modulator and the DAC run from the master clock (red). Below, the generated clock for a ratio of 4.39. Its edges are on the edges of the master clock, and the dashed lines are the ideal times. Inspired by [@Kwan96]</sub>

**Comments:** The generated clock has large jitter, which is an error in the data

The edges of the generated clock are on the edges of the master clock. With a master clock of 27 MHz the time error is up to 37 ns.

Kwan controlled the period with a second-order digital sigma-delta modulator, which shapes the jitter to high frequency. The error in the data from the jitter is then also at high frequency, outside the audio band.

-->

---

<!--pan_skip: -->

## Asynchronous sample clock

![right fit](../media/dct_asrc_tikz.pdf)

<sub>The data clock has jitter</sub>

A clean clock, and a sample-rate converter

---

<!--pan_doc:

## Parallel-path DAC

**Problem:** The image at $f_s - f$ is close to the signal when $f$ is close to $f_s/2$

The output of a DAC contains images around multiples of the clock frequency. For $f$ close to $f_s/2$, the first image has almost the same amplitude and frequency as the signal, and a filter can't separate them.

**Solution:** Cancel the image with a second DAC, with half a period offset

A second DAC runs at the same clock frequency with half a period offset, and converts samples of the signal at those times [@Deveugele04]. In the sum, the images around $f_s$ have opposite signs and cancel. The remaining images are around $2 f_s$.

![inline](../media/dct_image_tikz.pdf)

<sub>Figure 69: Output spectrum of a DAC with the signal (blue) at 0.39 times the clock. The images are red. With two DACs half a period apart, the ones around the clock cancel</sub>

**Comments:** Mismatch in gain and timing limits the cancellation

A single DAC at twice the clock frequency gives the same sample rate, but has half the time to settle.

Zhou used 16 delayed clocks, which approximates linear interpolation between the samples, and doubles the attenuation of the images in dB [@Yijun03].

-->

---

<!--pan_skip: -->

## Parallel-path DAC

![right fit](../media/dct_image_tikz.pdf)

<sub>The image is close to the signal</sub>

A second DAC, half a period later

---

<!--pan_doc:

## Nonlinear DAC for a sine

**Problem:** A direct digital synthesizer needs a table with the values of the sine

A direct digital synthesizer has a phase accumulator, a ROM that converts phase to amplitude, and a DAC. The ROM uses power [@Jiandong02], and its access time limits the clock frequency [@Vankka97].

**Solution:** Make the sine in the DAC, with unequal current sources

The phase is decoded to a thermometer code, and controls one current source for each phase step. The size of a source is the difference between two samples of the sine in succession, rounded to an integer number of LSB. The sum of the sources that are on follows the sine [@Jiandong02].

The sources cover a quarter of the period. The other quadrants are made by inverting the phase, and with a second set of sources of opposite sign.

![inline](../media/dct_dacsine_tikz.pdf)

<sub>Figure 70: The ROM is replaced by a DAC with unequal currents (red). Below, the sources and the output for a quarter of a sine, calculated for 16 phase steps and an amplitude of 63 LSB. After [@Jiandong02]</sub>

**Comments:** The number of sources doubles for each bit of phase

Jiang divided the DAC in a coarse and several fine DACs, where each fine DAC is used for several segments of the sine. The approximation gives an amplitude error. With 12 bits of phase the number of cells was reduced by more than a factor of five.

The DAC can only generate a sine. A linear DAC is needed for other waveforms.

-->

---

<!--pan_skip: -->

## Nonlinear DAC for a sine

![right fit](../media/dct_dacsine_tikz.pdf)

<sub>A table with the sine</sub>

Current sources sized as the sine

---

#[fit] Supply and ground resistance

<!--pan_doc:

The current sources of a DAC share a supply and a ground line. The lines have resistance, so the voltage depends on the position on the die and on the code.

An error that depends on the position is a mismatch. An error that depends on the code gives distortion, also if all the elements are equal.

-->

---

<!--pan_doc:

## Local current references

**Problem:** With one bias voltage for all sources, the current depends on the local threshold and ground

The current of a source is

$$ I = K \left(V_{bias} - V_{gnd} - V_{TH}\right)^2 $$

The ground voltage changes across the die, because of the resistance in the ground line. Letham reported that $V_{TH}$ varied by up to 100 mV for transistors more than 300 $\mu$m apart [@Letham87].

**Solution:** Distribute a current, and convert it to a bias voltage near the sources

A reference current is sent to each DAC and copied to each row of current sources. In the row, the current goes through a transistor that generates the bias voltage for the sources beside it. The two have almost the same threshold and ground voltage.

With a threshold difference of 5 mV the current error was 0.77 %. With 100 mV it was 15 % [@Letham87].

![inline](../media/dct_localref_tikz.pdf)

<sub>Figure 71: Two rows of current sources. Each row gets a reference current, and a transistor beside the sources converts it to the bias voltage of the row, red. Inspired by [@Letham87]</sub>

**Comments:** The conversion is repeated for each row, and the transistors in the conversion must match

A wire with a current is also less sensitive to coupling from the digital lines than a wire with a voltage.

Chin placed the conversion inside each current source. The gate voltage came from a small diode-connected transistor with its source at a reference voltage. The gate voltage then follows the threshold voltage of the cell [@Shu-Yuan94].

-->

---

<!--pan_skip: -->

## Local current references

![right fit](../media/dct_localref_tikz.pdf)

<sub>Threshold and ground vary on the die</sub>

Distribute a current, make the voltage locally

---

<!--pan_doc:

## Ground current cancellation

**Problem:** The current in the ground of a ladder depends on the code

The ground current of an R-2R ladder flows through the bond wire and the board. The voltage drop is an offset that depends on the code. In the 16-bit DAC of Guy, it could be 0.36 mV, where an LSB was 0.15 mV [@Guy82].

**Solution:** Make the ground current constant with a second ladder, and supply it from a current source

Each cell current goes to the ladder or to a second, complementary ladder with the same ground. The sum of the two outputs is one cell current. With $N$ cells, the current from the common ground is $(N-1)I$ for all codes.

A copy of the cell current, multiplied by $N-1$, is supplied to the ground node. The current in the bond wire is then zero [@Guy82].

![inline](../media/dct_dacgnd_tikz.pdf)

<sub>Figure 72: Two ladders with a common ground node G, and the current source (red) that supplies the ground current. Redrawn from [@Guy82]</sub>

**Comments:** Needs a second ladder, and a current source that follows the cell current

Guy used $N$ = 13, and a ground current of 3 mA. The current source was a mirror of the cell current, so it followed changes in temperature and reference voltage.

Naylor used a second ladder without the current source. The variation of the ground current was reduced by a factor of 16, and the power on the die was constant [@Naylor83].

-->

---

<!--pan_skip: -->

## Ground current cancellation

![right fit](../media/dct_dacgnd_tikz.pdf)

<sub>The ground current depends on the code</sub>

A second ladder makes it constant

---

#[fit] DAC output stage

<!--pan_doc:

The output of a DAC is often a filter and a buffer. In a switched-capacitor circuit, only the final value at the end of the clock phase is important. At the output to a continuous-time filter the complete waveform is important, and slewing in an amplifier gives distortion.

-->

---

<!--pan_doc:

## Direct charge transfer

**Problem:** The amplifier in a switched-capacitor DAC must supply the signal charge

Low $kT/C$ noise needs large capacitors. In a normal integrator the amplifier charges the integration capacitor with the charge from the sampling capacitors, so the current increases with the capacitor size. If the amplifier slews, the output has distortion.

**Solution:** Connect the sampling capacitors in parallel with the integration capacitor

In the sample phase each unit capacitor $C$ is charged to $V_R$ or to 0, depending on the data. In the transfer phase all of them are connected between the virtual ground and the output, in parallel with $C_F$. The charge is shared between the capacitors through the switches [@Fujimori98].

$$ V_o[n] = \frac{C_F V_o[n-1] + m C V_R}{C_F + N C} $$

Here $m$ of the $N$ unit capacitors were charged to $V_R$. The circuit is also a first-order low-pass filter.

![inline](../media/dct_dacdct_tikz.pdf)

<sub>Figure 73: Direct charge transfer with three unit capacitors (red). (a) They are charged to the data. (b) They are connected in parallel with $C_F$. Redrawn from [@Fujimori98]</sub>

**Comments:** The amplifier only supplies the charge of the parasitic capacitance and the load

The gain is one or lower. In [@Fujimori98] the supply was the reference, so noise on the supply went directly to the output.

Annovazzi used the same input in a third-order filter, where the noise of the input capacitors and the first amplifier has unity gain [@Annovazzi02]. Colonna added delayed copies of the data on more capacitors. This gives an FIR filter with the same amplifier [@Colonna05].

-->

---

<!--pan_skip: -->

## Direct charge transfer

![right fit](../media/dct_dacdct_tikz.pdf)

<sub>The amplifier supplies the signal charge</sub>

Connect the capacitors in parallel

---

<!--pan_doc:

## DAC output inside the loop

**Problem:** Each stage after the DAC adds noise and distortion

A 1-bit DAC is followed by a switched-capacitor filter, a continuous-time filter and a buffer. The interface between the switched-capacitor filter and the continuous-time filter gives distortion, because the settling waveform depends on the signal.

**Solution:** Sample the analog output, and compare it with the digital input in an integrator

The circuit is the first integrator of a sigma-delta ADC with the two inputs exchanged. The 1-bit data controls the charge from the reference, and the other input samples the output voltage. The integrator adds the difference, and drives the filters and the buffer [@Thomsen99].

The loop makes the output equal to the data at low frequency. The errors of the filters and the buffer are divided by the loop gain. The noise and distortion are limited by the integrator and the sampling of the output.

![inline](../media/dct_dacloop_tikz.pdf)

<sub>Figure 74: The output voltage is sampled and subtracted from the data at the input of the first integrator, red. The errors of the filters and the buffer come after the integrator. Redrawn from [@Thomsen99]</sub>

**Comments:** The loop must be stable, and the feedback signal must be filtered before it is sampled

The error in the settling waveform is repeated in each clock period, and has images around the clock frequency. Without a filter before the sampling switch, the images alias to low frequency, and the loop corrects for the wrong error.

Fujimoto placed the output power switches of a class-D amplifier inside a sigma-delta loop. The noise and distortion of the switches are then shaped in the same way as the quantization noise. The loop had to be stable with up to half a clock period of delay in the switches [@Fujimoto05].

-->

---

<!--pan_skip: -->

## DAC output inside the loop

![right fit](../media/dct_dacloop_tikz.pdf)

<sub>Each stage adds distortion</sub>

Compare the output with the data

---

#[fit] Capacitor non-idealities

<!--pan_doc:

Switched-capacitor converters assume capacitors that match, that are linear, and that have no memory. The techniques in this section address deviations from this.

-->

---

<!--pan_doc:

## Bridge capacitor

**Problem:** The largest capacitor in a binary array is $2^{N-1}$ times the smallest

A 10-bit array has 1024 unit capacitors. The unit size is often set by the minimum size in the technology, not by noise or matching.

**Solution:** Split the array in two, with a coupling capacitor between the parts

$$ C_B = \frac{2^L}{2^L - 1} C $$

![inline](../media/dct_bridge_tikz.pdf)

<sub>Figure 75: A 6-bit array with a bridge capacitor (red). The largest capacitor is 4 C instead of 32 C</sub>

**Comments:** The coupling capacitor is not a whole number of units, and parasitic capacitance changes the weights

The three low bits have an array with a total of $2^L = 8$ units. In series with the bridge, the array is equivalent to one unit seen from the other side [@Yee79].

A bridge of 8/7 units does not match the unit capacitors. Parasitic capacitance on the side of the low bits changes their weight. Yee used an amplifier with a virtual ground, so that parasitic capacitance on the side of the high bits has no effect. The weights can also be corrected with digital calibration.

The matching requirement for the large capacitors is not reduced. The total capacitance is.

-->

---

<!--pan_skip: -->

## Bridge capacitor

![right fit](../media/dct_bridge_tikz.pdf)

<sub>The largest capacitor is $2^{N-1}$ units</sub>

Two arrays and a coupling capacitor

---

<!--pan_doc:

## Voltage coefficient cancellation

**Problem:** The capacitance depends on the voltage

$$ C(V) = C_0 (1 + \alpha_1 V + \alpha_2 V^2) $$

**Solution:** Differential sampling cancels $\alpha_1$. A correction circuit cancels $\alpha_2$

In a differential circuit the two sides have opposite voltages, and the error from the linear term cancels. The error from the quadratic term does not.

Hester calculated the quadratic error with analog squaring circuits and multipliers from the input and the reference, and subtracted it during the conversion [@Hester90]. Tan measured the coefficient on the chip as a part of the self-calibration [@Tan90].

![inline](../media/dct_voltcoef_tikz.pdf)

<sub>Figure 76: Error of a charge redistribution ADC with a single-ended array (top) and a differential array (bottom). The correction for $\alpha_2$ is red. Calculated with the coefficients in [@Hester90]</sub>

**Comments:** The INL from $\alpha_2$ is about 0.25 LSB at 16 bits for 10 ppm/V$^2$ and a 5 V reference

The error increases with the square of the voltage, so it is reduced when the supply is reduced.

Hester also sampled the common mode of the input on the top plates, which removes the input common mode from the comparator input.

-->

---

<!--pan_skip: -->

## Voltage coefficient cancellation

![right fit](../media/dct_voltcoef_tikz.pdf)

<sub>The capacitance depends on the voltage</sub>

Differential, plus a small correction

---

<!--pan_doc:

## Series-compensated MOS capacitors

**Problem:** A digital process has no linear capacitor

**Solution:** Connect two MOS gate capacitors in series, gate to gate

The gate capacitance of a MOS transistor depends on the voltage. With two devices connected gate to gate, the voltage increases on one device and decreases on the other. The change in capacitance cancels to first order.

Tille made a sigma-delta modulator with only MOS transistors with this method [@Tille01]. Sauerbrey made one for a supply of 0.7 V [@Sauerbrey02].

![inline](../media/dct_mosonly_tikz.pdf)

<sub>Figure 77: Two MOS capacitors with joined gates (red). The capacitance of each (blue) depends on the voltage, while the series connection (red) is almost constant</sub>

**Comments:** The capacitance density is one quarter of a single device

The area is doubled, and the capacitance is halved. The gate node is floating, and needs a high resistance to define its voltage. The well has a parasitic capacitance to the substrate.

-->

---

<!--pan_skip: -->

## Series-compensated MOS capacitors

![right fit](../media/dct_mosonly_tikz.pdf)

<sub>No linear capacitor</sub>

Two gate capacitors, gate to gate

---

<!--pan_doc:

## Dielectric relaxation

**Problem:** The capacitor voltage depends on earlier samples

If a capacitor is charged for a long time, shorted for a short time, and then left open, a voltage reappears. The cause is slow polarization in the dielectric. It is called dielectric relaxation, or dielectric absorption.

In a converter this adds a fraction of the previous sample to the next. Zanchi measured gaps of 8 LSB in the INL of a 14-bit pipeline [@Zanchi03].

**Solution:** Use a dielectric with lower relaxation

![inline](../media/dct_relax_tikz.pdf)

<sub>Figure 78: Model of a capacitor with slow branches, red, and the voltage that reappears after a short. Calculated with the model parameters in [@Fattaruso90]</sub>

**Comments:** The error is not reduced by dynamic element matching

The capacitors in [@Zanchi03] had a silicon nitride dielectric. With silicon oxide capacitors the gaps were removed.

The relaxation has a wide range of time constants. Dynamic element matching does not reduce the error, since all the capacitors have the same memory. Fattaruso modelled the effect with RC branches in parallel with the capacitor, and found agreement between simulation and measurement [@Fattaruso90].

-->

---

<!--pan_skip: -->

## Dielectric relaxation

![right fit](../media/dct_relax_tikz.pdf)

<sub>The capacitor remembers earlier samples</sub>

Another dielectric

---

#[fit] Processes without linear capacitors

<!--pan_doc:

A switched-capacitor circuit needs capacitors that do not change with voltage. A digital process may not have them. The techniques in this section store the signal as a current or as a charge packet, and use the capacitors that a transistor has.

-->

---

<!--pan_doc:

## Switched-current memory

**Problem:** A switched-capacitor integrator needs linear capacitors

If the capacitance depends on the voltage, the charge transfer is not linear. A digital CMOS process has gate capacitors, which are nonlinear.

**Solution:** Store the signal as a current in a transistor

During the first phase the signal current plus a bias current flow into a transistor with gate and drain connected. The gate voltage settles to the value that carries this current. Then the gate is disconnected, and the gate capacitance holds the voltage. In the next phase the same transistor delivers the same current to the next cell, with opposite sign [@Daubert92].

The circuit is similar to [Current copying](#current-copying), but here the stored current is the signal. The gate voltage is a nonlinear function of the current. The same transistor converts the voltage back, so the nonlinearity cancels.

An integrator has two cells that pass the sum back and forth.

![inline](../media/dct_simem_tikz.pdf)

<sub>Figure 79: Two memory cells in series. The gate switch and the gate capacitance store the current, red. In phase 2 the second cell gets the current with opposite sign. Redrawn from [@Daubert92]</sub>

**Comments:** Limited by charge injection, output resistance and noise

A switch with channel charge $Q$ changes the gate voltage by a part of $Q/C_g$, and the current by $g_m$ times this. The settling time is $C_g/g_m$. A faster cell is therefore more sensitive to charge injection [@Macq94].

The charge injection has a constant part and a part that depends on the signal. Macq used an algorithm with redundancy, which is not sensitive to the constant part [@Macq94].

Nairn used current mirrors in an algorithmic converter, without capacitors to store the signal [@Nairn90].

-->

---

<!--pan_skip: -->

## Switched-current memory

![right fit](../media/dct_simem_tikz.pdf)

<sub>No linear capacitors</sub>

Store the signal as a current

---

<!--pan_doc:

## Two-step current memory

**Problem:** Charge injection and finite output resistance give an error in a stored current

When the switch at the gate of a current memory opens, a part of its charge goes to the gate. The charge depends on the gate voltage, and thereby on the signal. In a pipeline the error changes the residue, and can give missing codes [@Bracey96].

**Solution:** Store the error in a second transistor

The input phase is divided in two. First $N_1$ stores the input current, while $P_1$ is a constant current source. When the switch at $N_1$ opens, its current gets an error.

The input is still connected. $P_1$ now has gate and drain connected, and takes the difference between the input and the current in $N_1$. The error is stored in $P_1$. In the output phase the two errors cancel [@Bracey96].

![inline](../media/dct_twostepmem_tikz.pdf)

<sub>Figure 80: Two-step current memory. $N_1$ stores the signal, and $P_1$ (red) stores the error. Redrawn from [@Bracey96]</sub>

**Comments:** The input must be constant during both steps

The second transistor also has charge injection. The voltage swing on its gate is small, so the error depends little on the signal.

Moeneclaey added a common-gate transistor at the input, which reduced the voltage swing on the input node. Moeneclaey also placed the input switch inside the feedback loop, and matched it to the output switch [@Moeneclaey97].

De la Rosa did not use the method in a bandpass modulator, where the signal changes during the sampling phase. The modulator had a cell with local feedback instead [@delaRosa00].

-->

---

<!--pan_skip: -->

## Two-step current memory

![right fit](../media/dct_twostepmem_tikz.pdf)

<sub>The stored current has an error</sub>

Store the error in a second transistor

---

<!--pan_doc:

## Charge-domain conversion

**Problem:** Each conversion of a charge packet to a voltage adds noise and nonlinearity

In a charge-coupled device (CCD) the signal is a packet of charge under a gate. The usual readout converts the packet to a voltage, buffers it, samples it again, and then converts it to digital [@Paul96].

**Solution:** Do a successive approximation with the charge packets

A CCD can delay, add and split packets accurately. Subtraction is less accurate. Paul used only the accurate operations.

The two halves of a differential signal are two packets, $s^+$ and $s^-$. The reference is a packet $g$ on each side. In each stage the reference packets are split in two equal parts. A comparator finds the smaller signal packet, and half of the reference is added to that side. Adding to one side has the same effect on the difference as subtracting from the other.

$$ s^{\pm}[m+1] = s^{\pm}[m] + d^{\pm}[m]\, 2^{-m} g $$

Here $d^{\pm}$ is one for the smaller packet, and zero for the other [@Paul96].

![inline](../media/dct_ccdsar_tikz.pdf)

<sub>Figure 81: Charge packets through four stages. The reference packet, red, is split in two equal parts in each stage, and one part is added to the smaller signal packet. The signal packets start at $0.8g$ and $0.2g$. Inspired by [@Paul96]</sub>

**Comments:** The common-mode charge grows in each stage

The sum of the packets increases with each addition, and must fit in the wells. The packets are sensed by an amplifier in the charge domain, which increases the difference and reduces the common-mode before the comparator.

The accuracy of the split is the main source of error. In the split the total charge is conserved, so what is missing in one half is in the other [@Paul96].

-->

---

<!--pan_skip: -->

## Charge-domain conversion

![right fit](../media/dct_ccdsar_tikz.pdf)

<sub>Each charge to voltage step adds noise</sub>

Search with the charge packets

---

#[fit] Gain-of-two accuracy

<!--pan_doc:

The pipeline and the cyclic converter multiply the residue by two. In a switched-capacitor circuit the gain is $1 + C_s/C_f$, so the accuracy is given by the matching of two capacitors.

The techniques in this section give a gain of two that does not depend on the matching of two capacitors to first order.

-->

---

<!--pan_doc:

## Transformer

**Problem:** The gain of two must be exact

**Solution:** Use the turns ratio of a transformer

The gain of a transformer is given by the number of turns, which are integers. Hornak used six wires twisted together and wound on a core, in a 12-bit converter. The secondary has a center tap at $V_R$, which performs the subtraction [@Hornak75].

$$ V_{i+1} = V_R - 2 \vert V_i \vert $$

![inline](../media/dct_transformer_tikz.pdf)

<sub>Figure 82: One step of a cyclic converter with a transformer (red). The comparator selects the end of the winding that gives $V_R - 2\vert V_i \vert$. Redrawn from [@Hornak75]</sub>

**Comments:** Does not pass DC, and is not available in a CMOS process

Each voltage was sent through the transformer twice, with opposite polarity.

-->

---

<!--pan_skip: -->

## Transformer

![right fit](../media/dct_transformer_tikz.pdf)

<sub>The gain must be two</sub>

Count the turns

---

<!--pan_doc:

## Reference refreshing

**Problem:** The gain error in a cyclic converter accumulates for each cycle

A cyclic converter sends the residue through the same amplifier for each bit. After ten cycles, the gain error has been multiplied ten times.

**Solution:** Send the reference through the same loop as the signal

The output is the ratio between the signal and the reference. If both have passed through the same gain the same number of times, the gain error cancels [@Shih86].

![inline](../media/dct_refrefresh_tikz.pdf)

<sub>Figure 83: A cyclic converter where the residue and the reference go through the same amplifier. The path of the reference is red. After $k$ cycles both have the same gain error. Inspired by [@Shih86]</sub>

**Comments:** Errors that depend on the signal are only partly cancelled

The method cancels gain errors from both capacitor mismatch and finite amplifier gain. A conventional 12-bit cyclic converter needs more than 84 dB of amplifier gain. Shih reported a converter that was monotonic to 13 bits with a lower gain [@Shih86].

The reference needs extra clock cycles in the loop. Amplifier nonlinearity is an example of an error that depends on the signal.

-->

---

<!--pan_skip: -->

## Reference refreshing

![right fit](../media/dct_refrefresh_tikz.pdf)

<sub>The gain error grows in each cycle</sub>

The reference goes through the same loop

---

<!--pan_doc:

## Error averaging

**Problem:** The gain of two needs two equal capacitors

The gain of the pipeline stage is $1 + C_s/C_f$. With a mismatch of 0.1 %, the error in the residue is about 0.05 %, which gives missing codes in a 12-bit ADC.

**Solution:** Amplify twice with the capacitors exchanged, and average the results

First $C_1$ is in the feedback, then $C_2$. The error of the two outputs has the same magnitude and opposite sign, and cancels to first order in the mean [@Bang-Sup88].

![inline](../media/dct_erravg_tikz.pdf)

<sub>Figure 84: Capacitor error averaging. The two capacitors swap places, and the mean of the two outputs has no first-order mismatch error. Redrawn from [@Bang-Sup88]</sub>

**Comments:** Needs one more clock phase. The amplifier gain requirement is not reduced

With a mismatch of $\alpha$, the residual error is in the order of $\alpha^2$. For 0.1 % mismatch it is 1 ppm. The original circuit used a second amplifier for the averaging.

Li removed the dependence on the capacitor ratio by transferring the same charge twice [@Li84]. Chiu did the averaging passively, when the next stage samples [@Yun04].

These methods do not measure the error. The cancellation is done for each sample, and follows changes in temperature.

-->

---

<!--pan_skip: -->

## Error averaging

![right fit](../media/dct_erravg_tikz.pdf)

<sub>Two capacitors must be equal</sub>

Exchange them, take the mean

---

<!--pan_doc:

## Commutated feedback capacitor

**Problem:** Capacitor mismatch gives missing codes at the decision levels of a pipeline stage

In a 1-bit stage the residue falls when the decision changes from zero to one. The step must equal the full range of the next stage. With $C_1$ in feedback the step is $V_R C_2/C_1$, so a 12-bit converter without missing codes needs 12-bit matching [@Yu96].

**Solution:** Let the decision select which of the two capacitors is in the feedback

For $D = 0$ the feedback capacitor is $C_1$, and for $D = 1$ it is $C_2$. The slope is then too low on one side of the decision level and too high on the other. The errors cancel to first order in the step [@Yu96].

![inline](../media/dct_commutated_tikz.pdf)

<sub>Figure 85: Residue with $C_1 = 1.2 C_2$. With a fixed feedback capacitor the step is $0.83 V_R$. When the decision selects the capacitor (red), it is $1.02 V_R$. Redrawn from [@Yu96]</sub>

**Comments:** Reduces the differential error. The integral error is not reduced

A 12-bit differential linearity needs 6 to 7 bits of matching [@Yu96]. Opris used the method in a 14-bit converter [@Opris00].

The integral error is an even function of the input. Shabra inverted the input and the output for every second sample. This moves the error to half the sampling frequency. In an oversampled converter it is removed by the digital filter [@Shabra02].

-->

---

<!--pan_skip: -->

## Commutated feedback capacitor

![right fit](../media/dct_commutated_tikz.pdf)

<sub>Mismatch gives missing codes</sub>

The decision selects the capacitor

---

<!--pan_doc:

## Reference feedforward

**Problem:** Unequal steps in the DAC and an error in the stage gain give missing codes

The next stage expects a residue between zero and the reference. If a DAC segment is too small, the residue does not reach the reference, and the upper codes of the next stage are not used. If the segment is too large, the next stage saturates.

**Solution:** Amplify the selected segment of the DAC, and use it as reference for the next stage

The largest residue in a segment is the segment voltage times the gain. Sutarja amplified the voltage across the selected segment with the same amplifier as the residue, and stored it as the reference of the next stage. The range of the next stage then ends where the residue ends [@Sutarja88].

A gain error scales the residue and the reference equally, and cancels.

![inline](../media/dct_refff_tikz.pdf)

<sub>Figure 86: Residue of a 2-bit stage with unequal DAC segments. The reference of the next stage (red) follows the peak of the residue in each segment. Redrawn from [@Sutarja88]</sub>

**Comments:** Removes missing codes. The integral linearity is still given by the DAC

A wrong decision in the first stage selects the wrong reference. The comparators were given an intentional offset, so that the direction of the error is known and the decision can be corrected. The method needs one extra sample-and-hold [@Sutarja88].

-->

---

<!--pan_skip: -->

## Reference feedforward

![right fit](../media/dct_refff_tikz.pdf)

<sub>Unequal DAC steps give missing codes</sub>

The step is the next reference

---

#[fit] Amplifier power and gain

<!--pan_doc:

The residue amplifiers are a large part of the power in a pipeline ADC. The intrinsic gain of the transistor and the supply voltage decrease with technology scaling, which limits the use of cascodes.

The output of a residue amplifier only has to be accurate at the moment the next stage samples. Several of the techniques below use this.

-->

---

<!--pan_doc:

## Amplifier sharing

**Problem:** The residue amplifier is only used in one of two clock phases

In a pipeline stage the amplifier is used in one phase. In the other phase the stage samples, and the amplifier is idle. The next stage has the opposite phases.

**Solution:** Use one amplifier for two stages

The amplifier is moved between two neighbouring stages with switches. Nagaraj made an 8-bit pipeline with three amplifiers instead of seven [@Nagarai97].

![inline](../media/dct_ampshare_tikz.pdf)

<sub>Figure 87: One amplifier, red, is connected to the capacitors of stage $n$ in phase 2, and to the capacitors of stage $n+1$ in phase 1. The sampling switches are not drawn. Redrawn from [@Nagarai97]</sub>

**Comments:** The previous sample leaks to the next through the input capacitance of the amplifier

There is no phase available for reset of the amplifier input. With finite gain, a part of the previous sample remains, and adds to the next. The switches also add resistance and capacitance at the virtual ground.

Ryu shared only the bias current. The amplifier has two input pairs, one for each stage, and the one that is not in use is reset [@ryu06].

-->

---

<!--pan_skip: -->

## Amplifier sharing

![right fit](../media/dct_ampshare_tikz.pdf)

<sub>The amplifier is idle half the time</sub>

One amplifier, two stages

---

<!--pan_doc:

## Signal polarity inversion

**Problem:** A shared amplifier is never reset, so its offset and a part of the previous sample add to the residue

The amplifier works for one stage in one phase and for the next stage in the other phase. Offset, $1/f$ noise and the finite-gain error from the previous sample give an error $V_{err}$ at the output. After two stages with a gain of two, the output is

$$ V_{res} = 4V_{in} - 2 D_1 V_R - D_2 V_R + 2V_{err} + V_{err} $$

The error is three times $V_{err}$.

**Solution:** Swap the two sides of the differential signal between the two stages

The first residue is sampled with opposite polarity on the capacitors of the second stage. In the next phase these capacitors are connected around the same amplifier. The signal has changed sign relative to the amplifier, and the error has not. The two errors are then subtracted, and the magnitude is reduced from $3V_{err}$ to $V_{err}$ [@Byung-Moo03].

![inline](../media/dct_polinv_tikz.pdf)

<sub>Figure 88: The same amplifier in the two phases. The outputs cross, red, before the capacitors of the next stage, so the signal changes sign and the error of the amplifier does not. Redrawn from [@Byung-Moo03]</sub>

**Comments:** Assumes that the error is equal in the two phases

Min assumed equal errors because the error is at low frequencies compared to the clock [@Byung-Moo03].

Lee added a discharge phase where the shared amplifier and the feedback capacitors are reset. The hold phase was then about 30 % shorter than in a separate sample-and-hold [@leebg08].

-->

---

<!--pan_skip: -->

## Signal polarity inversion

![right fit](../media/dct_polinv_tikz.pdf)

<sub>A shared amplifier keeps its error</sub>

Swap the signal between the stages

---

<!--pan_doc:

## Correlated level shifting

**Problem:** Low amplifier gain, and lower gain when the output is close to the supplies

With loop gain $T$, the relative error at the output is about $1/T$. For a loop gain of 30 dB this is 3 %. Close to the supplies the output transistors leave saturation and the gain drops, so the error depends on the signal.

**Solution:** Amplify twice, and store the first result on a capacitor in series with the output

In the first phase the output is stored on $C_{CLS}$, with an error of 3 %.

In the second phase $C_{CLS}$ is connected in series with the amplifier output. The amplifier only has to supply the remaining 3 %, again with a relative error of 3 % [@gregoire08].

$$ T_{eq} = T(2 + T) \approx T^2 $$

![inline](../media/dct_cls_tikz.pdf)

<sub>Figure 89: Correlated level shifting. The capacitor (red) stores the first estimate, and shifts the amplifier output back to the middle of the supply. Redrawn from [@gregoire08]</sub>

**Comments:** The effective loop gain is approximately squared. An extra clock phase is needed

The amplifier output returns to the middle of the supply in the second phase, while the load can have a rail-to-rail swing.

Correlated double sampling stores the error at the input of the amplifier [@Jipeng04]. Correlated level shifting stores the signal at the output.

-->

---

<!--pan_skip: -->

## Correlated level shifting

![right fit](../media/dct_cls_tikz.pdf)

<sub>Low gain close to the supply</sub>

Store the first estimate, amplify again

---

<!--pan_doc:

## Auto-zeroed integrator

**Problem:** Finite amplifier gain makes the integrator leak, and quantization noise is not removed at DC

The input of the amplifier is at $-V_o/A$, and not at zero. A part of the charge stays on the input capacitor, and the pole of the integrator moves from $z = 1$ to $z = 1 - \beta$, where $\beta$ is proportional to $1/A$.

**Solution:** Store the input voltage of the amplifier on the input capacitor before the integration

After the integration, a holding capacitor is switched in as the feedback, and keeps the output at the same voltage. The voltage at the amplifier input is then the same as during the integration, and is stored on the input capacitor. In the next integration this voltage cancels the error [@Rebeschini90].

The pole error is proportional to $1/A^2$. For the same noise, the required amplifier gain was 41 dB with the circuit, and 72 dB without.

![inline](../media/dct_azint_tikz.pdf)

<sub>Figure 90: An integrator with a holding capacitor $C_H$, red, and the output for an input that is 1 V for 10 periods and then zero. Calculated for an amplifier gain of 20. Redrawn from [@Rebeschini90]</sub>

**Comments:** The output must be almost constant from one phase to the next, and more capacitors add noise

Dummy capacitors with opposite charge keep the output constant when the input capacitor is connected to the new sample. Hurst used three input capacitors for signals that change from one sample to the next, such as the feedback [@Hurst93].

The offset and the $1/f$ noise of the amplifier are cancelled in the same way as in [auto-zero](#auto-zero).

A signal at $f_s/4$ is a repeating sequence of four samples. Cheung used the earlier samples to predict the error in a bandpass modulator [@Cheung02].

-->

---

<!--pan_skip: -->

## Auto-zeroed integrator

![right fit](../media/dct_azint_tikz.pdf)

<sub>Finite gain makes the integrator leak</sub>

Store the input voltage first

---

<!--pan_doc:

## Open-loop amplifiers

**Problem:** Feedback needs loop gain and settling time, which cost power

**Solution:** Use an amplifier without feedback, and correct the errors in digital

A differential pair with resistive load has high bandwidth for its current. The gain is not accurate, and is compressed at large signals.

Murmann used an open-loop residue amplifier in the first stage of a 12-bit pipeline. A digital background calibration estimated the gain and the third-order term, and corrected both [@Murmann03]. The power of the residue amplifier was reduced by 60 %.

$$ V_{res} \approx a_1 V_x - a_3 V_x^3 $$

![inline](../media/dct_openloop_tikz.pdf)

<sub>Figure 91: A differential pair with resistive load, and the transfer curve. The red line is the result after the digital correction of the third-order term. Inspired by [@Murmann03]</sub>

**Comments:** The nonlinearity depends on temperature, so the calibration must run continuously

If the calibration includes the gain, the amplifier does not have to settle completely, provided that the settling time is constant. Iroaga used this, and reduced the amplifier power by a further 60 % [@iroaga07]. Hu used a dynamic source follower as residue amplifier, which charges the load without a large bias current [@hu09].

-->

---

<!--pan_skip: -->

## Open-loop amplifiers

![right fit](../media/dct_openloop_tikz.pdf)

<sub>Feedback costs power</sub>

No feedback, correct in digital

---

<!--pan_doc:

## Comparator-based circuits

**Problem:** Forcing a virtual ground with feedback needs gain, bandwidth and stability

**Solution:** Detect the virtual ground with a comparator, and stop a current source

The amplifier is replaced by a current source and a comparator. The current source ramps the output, and $V_x$ follows through the capacitors. When $V_x$ passes the common mode, the charge on the capacitors is the same as with an ideal amplifier. The comparator then opens the sampling switch of the load [@fiorenza06].

![inline](../media/dct_cbsc_tikz.pdf)

<sub>Figure 92: Comparator-based charge transfer. The current source ramps the output until the comparator sees the virtual ground. The delay gives an overshoot. Redrawn from [@fiorenza06]</sub>

**Comments:** The comparator delay gives an overshoot

With a comparator delay $t_d$ the output overshoots by

$$ V_{ov} = \frac{I_x}{C} t_d $$

A constant overshoot is an offset. The current source has a finite output resistance, so $I_x$ depends on the output voltage, and the overshoot has a part that depends on the signal. Fiorenza used a fast ramp followed by a slow ramp in the opposite direction to reduce the overshoot.

Brooks replaced the comparator with a dynamic zero-crossing detector without static current, in a converter at 200 MS/s [@brooks07a].

Wulff reported 2.5 effective bits without compensation of the comparator delay, and 7.05 with, for a converter in 90 nm [@wulff10].

-->

---

<!--pan_skip: -->

## Comparator-based circuits

![right fit](../media/dct_cbsc_tikz.pdf)

<sub>A virtual ground needs gain</sub>

Detect it, and stop a current

---

<!--pan_doc:

## Inverters and ring amplifiers

**Problem:** At a supply of 1 V there is not enough headroom for a differential pair with tail current and cascodes

**Solution:** Use inverters as amplifiers

An inverter is a push-pull amplifier, where both transistors contribute transconductance with the same current. The output swing is close to rail-to-rail. The trip point varies with process, which is corrected with auto-zero. Chae made sigma-delta modulators with inverters as the only amplifiers [@chae09].

The gain of one inverter is low. Three in series have higher gain, but are a ring oscillator with feedback. In a ring amplifier the second stage is split in two paths with an offset between them [@hershberg12]. Far from the final value the output slews. Close to the final value both output transistors turn off, and the oscillation is damped.

![inline](../media/dct_ringamp_tikz.pdf)

<sub>Figure 93: Ring amplifier. The offsets (red) make a dead zone where both output transistors are off, and that stops the ring oscillator</sub>

**Comments:** Low power supply rejection. The current depends on process, voltage and temperature

A regulated supply or a bias loop is used to control the current.

If the dead zone of the ring amplifier is too small, it oscillates. If it is too large, the output stops with an error.

-->

---

<!--pan_skip: -->

## Inverters and ring amplifiers

![right fit](../media/dct_ringamp_tikz.pdf)

<sub>No headroom at 1 V</sub>

Inverters as amplifiers

---

<!--pan_doc:

## Pseudo-differential amplifiers

**Problem:** The tail current source limits the slew rate and uses voltage headroom

**Solution:** Use two single-ended amplifiers with opposite signals

Miyazaki used pseudo-differential amplifiers in a pipelined ADC [@Miyazaki03]. Each half is a single-ended amplifier without tail current source.

![inline](../media/dct_pseudodiff_tikz.pdf)

<sub>Figure 94: An amplifier with a tail current source, and a pseudo-differential amplifier with the sources at ground, red. The bars show the common mode error after each stage with a gain of two. Inspired by [@Miyazaki03]</sub>

**Comments:** The common mode is amplified by the same gain as the signal

Without a tail current source, a common mode error is amplified by two in each stage. After six stages an error of 10 mV is 640 mV.

Miyazaki used fully differential amplifiers in two of the stages to suppress the common mode error.

-->

---

<!--pan_skip: -->

## Pseudo-differential amplifiers

![right fit](../media/dct_pseudodiff_tikz.pdf)

<sub>The tail source limits the slewing</sub>

Remove it

---

<!--pan_doc:

## Dynamic biasing

**Problem:** Slewing, settling and holding need different bias currents

**Solution:** Change the bias current within the clock period

Kasha used four times the settling current during the first 3/8 of the integration phase, for slewing. During the hold phase the current was reduced to one quarter of the settling current [@Kasha99].

![inline](../media/dct_dynbias_tikz.pdf)

<sub>Figure 95: The bias current and the output voltage within a clock period. The dynamic bias, red, is $4I$ while the amplifier slews, $I$ while it settles, and $I/4$ in the hold phase. Calculated with the bias profile in [@Kasha99]</sub>

**Comments:** The change in bias must settle within the clock phase

The estimated power saving was 40 % from the slewing phase and 30 % from the hold phase.

In a class AB amplifier the signal controls the current. Here the clock does, so the current is independent of the signal.

-->

---

<!--pan_skip: -->

## Dynamic biasing

![right fit](../media/dct_dynbias_tikz.pdf)

<sub>Slewing needs more current than holding</sub>

Change the current in the period

---

<!--pan_doc:

## Bias current from the clock

**Problem:** A constant bias current must cover the largest capacitance and the highest clock frequency

The time an amplifier needs to slew is $CV/I$. The capacitance varies with process, and the available time varies with the clock. With a resistor as current reference, Klemmer estimated a spread of 50 % in the term that sets the settling error [@klemmer06].

**Solution:** Make the bias current from a capacitor and the clock

Andersen used a capacitor that is switched between a bandgap voltage $V_{BG}$ and ground at the conversion rate $f_s$. The average current is copied to every stage [@Andersen05].

$$ I = C f_s V_{BG} $$

Klemmer used a delay-locked loop. Each delay cell is a current source that charges a capacitor to a reference voltage. The loop sets the current so that the delay is a fixed part of the clock period. The same current biases the amplifiers, and the slewing takes a fixed part of the period [@klemmer06].

![inline](../media/dct_clkbias_tikz.pdf)

<sub>Figure 96: A capacitor $C_B$ is charged to the bandgap voltage and discharged in each clock period, red. The average current is copied to the amplifiers of the pipeline stages. Redrawn from [@Andersen05]</sub>

**Comments:** The slew rate follows the clock. The bandwidth does not follow in the same way

The power of the converter was close to proportional to the clock frequency, and it operated from 20 to 140 MS/s. At low clock frequencies the bandwidth of the amplifiers is larger than necessary [@Andersen05].

The switched capacitor gives a ripple, which is removed with a low-pass filter in front of the current mirrors.

-->

---

<!--pan_skip: -->

## Bias current from the clock

![right fit](../media/dct_clkbias_tikz.pdf)

<sub>Constant bias covers the worst case</sub>

A capacitor and the clock set the current

---

<!--pan_doc:

## Range scaling

**Problem:** The residue amplifier must have the same output swing as the input range of the converter

An amplifier needs more voltage headroom than a sampling network, and limits the input range. In a converter limited by thermal noise, half the range requires four times the capacitance for the same signal-to-noise ratio [@stroeble04].

**Solution:** Use half of the input range for the residue

Stroeble added two comparators at $\pm 3V_R/4$ to a 1.5-bit stage. For inputs outside these levels, the stage subtracts $2V_R$ instead of $V_R$. The gain is still two, and the residue stays within $\pm V_R/2$ [@stroeble04].

The other method is to halve the gain. Limotyrakis used a gain of two in a stage that resolves two bits [@Limotyrakis05]. Van de Vel added a feedback capacitor in the first stage. The input swing was 1.6 V and the residue 0.8 V, with a supply of 1.2 V [@VenDeVel09].

![inline](../media/dct_rangedouble_tikz.pdf)

<sub>Figure 97: Residue of a 1.5-bit stage with two comparators (dashed) and with four comparators (red). With four, the output stays within half of the reference. Redrawn from [@stroeble04]</sub>

**Comments:** Needs more comparators, or gives a lower gain in front of the next stage

With four comparators the shift in range is corrected in digital. With lower gain, the noise of the next stage is larger when it is referred to the input.

-->

---

<!--pan_skip: -->

## Range scaling

![right fit](../media/dct_rangedouble_tikz.pdf)

<sub>The amplifier needs the full input swing</sub>

Half the range for the residue

---

#[fit] Switch non-idealities

<!--pan_doc:

A MOS switch has a finite on-resistance that depends on the signal, and injects charge when it turns off.

When the supply is less than $V_{THN} + \vert V_{THP}\vert$, there is a range of voltages around mid-supply where neither the NMOS nor the PMOS in a transmission gate turns on [@Ahn05].

-->

---

<!--pan_doc:

## Bottom plate sampling

**Problem:** The charge injected by the sampling switch depends on the signal

When a transistor turns off, a part of the channel charge is injected on the sampling capacitor. The charge depends on $V_{GS}$, which depends on the input.

**Solution:** Open a switch to ground on the other side of the capacitor first

The switch from the other side of the capacitor to ground opens before the input switch. Its source and drain are at ground, so the injected charge is independent of the input, and is an offset.

After that, the right side of the capacitor is floating. When the input switch opens, its charge does not change the charge on the capacitor. The first switch to open determines the sample [@fiorenza06].

![inline](../media/dct_bottomplate_tikz.pdf)

<sub>Figure 98: Bottom plate sampling. The switch to ground (red) opens first, and determines the sampled value</sub>

**Comments:** Needs one more clock phase. The clock of the first switch determines the sampling instant

In a differential circuit the constant offset cancels to first order [@Li84].

The jitter on $\phi_{1a}$ is the sampling jitter.

-->

---

<!--pan_skip: -->

## Bottom plate sampling

![right fit](../media/dct_bottomplate_tikz.pdf)

<sub>The injected charge depends on the signal</sub>

Open the grounded switch first

---

<!--pan_doc:

## Bootstrapping

**Problem:** The on-resistance of the sampling switch depends on the signal

The resistance and the sampling capacitor give a delay that depends on the signal, which gives distortion that increases with input frequency.

**Solution:** Keep the gate-source voltage constant with a capacitor

A capacitor is charged to $V_{DD}$ while the switch is off. To turn the switch on, the capacitor is connected between the input and the gate. The gate is then at $V_{in} + V_{DD}$, and $V_{GS}$ is $V_{DD}$ independent of the input [@Abo99].

![inline](../media/l5_sw2_tikz.pdf)

<sub>Figure 99: Two switch circuits. Left: a transmission gate where the bulks are switched. Right: the bootstrapped switch, where the capacitor is charged to the supply when the switch is off, and connected between input and gate when it is on</sub>

**Comments:** The gate is above the supply, but no transistor has more than $V_{DD}$ between two terminals

Earlier circuits doubled the clock voltage [@Cho95], which gives more than $V_{DD}$ across the gate oxide.

The circuit uses about ten transistors and one capacitor for each switch.

The body effect is not cancelled. The threshold voltage changes with the input, so the resistance is not completely constant.

-->

---

<!--pan_skip: -->

## Bootstrapping

![right fit](../media/l5_sw2_tikz.pdf)

<sub>On-resistance depends on the signal</sub>

Constant gate-source voltage

---

<!--pan_doc:

## Replica switch bridge

**Problem:** The on-resistance of the sampling switch changes with the input, also with a bootstrapped gate

A bootstrapped switch has a constant $V_{GS}$, but the threshold voltage changes with the voltage between source and body. The gate of the switch also takes a part of the charge from the bootstrap capacitor, which must be large.

**Solution:** Control the gate voltage with a loop that keeps the resistance of a replica equal to a resistor

$M_0$ is a replica of the sampling switch $M_1$, in a bridge with three resistors. An amplifier compares the two midpoints, and drives the gate of $M_0$ until the bridge is in balance. The on-resistance of $M_0$ is then equal to $R_1$.

The same gate voltage is connected to $M_1$ during sampling [@Gupta02].

![inline](../media/dct_replicabridge_tikz.pdf)

<sub>Figure 100: Replica switch bridge. The loop with the amplifier and the replica (red) keeps the on-resistance of $M_0$ equal to $R_1$, and $M_1$ has the same gate voltage. Redrawn from [@Gupta02]</sub>

**Comments:** The loop must be faster than the input signal

The amplifier had a typical bandwidth of 400 MHz for a signal band of 1.1 MHz. In simulation the distortion decreased by 30 dB at 1.1 MHz, compared to a sampling network with transmission gates [@Gupta02].

A larger drain-source voltage across $M_0$ gives more loop gain. A smaller one gives better matching between $M_0$ and $M_1$.

-->

---

<!--pan_skip: -->

## Replica switch bridge

![right fit](../media/dct_replicabridge_tikz.pdf)

<sub>On-resistance still changes</sub>

A loop holds a replica equal to a resistor

---

<!--pan_doc:

## Switched-opamp

**Problem:** The switch at the output of an amplifier must conduct for the full signal range

Most switches in a switched-capacitor circuit connect to ground or a reference, which can be chosen so that the switch has sufficient overdrive. The switch at the output of an amplifier is connected to the signal.

**Solution:** Remove the switch, and turn off the amplifier

The function of that switch is to disconnect the amplifier while the capacitor is discharged to ground. If the output of the amplifier is high-impedance, the switch is not needed. The amplifier is turned off, and a transistor pulls the output to ground. Peluso reported operation at 0.9 V [@Peluso98].

![inline](../media/dct_swopamp_tikz.pdf)

<sub>Figure 101: The floating switch S sees the full output swing (a). In the switched-opamp (b) the amplifier is turned off instead, and only a switch to ground remains</sub>

**Comments:** The amplifier needs time to turn on. Does not solve the first sampling switch

The amplifier is active half of the time, so two integrators can't share one clock phase, and the topology must be adapted.

[Opamp reset](#opamp-reset) avoids the turn-on time.

The input signal of the converter has no amplifier that can be turned off.

-->

---

<!--pan_skip: -->

## Switched-opamp

![right fit](../media/dct_swopamp_tikz.pdf)

<sub>The output switch does not conduct</sub>

Turn off the amplifier instead

---

<!--pan_doc:

## Switched-RC

**Problem:** The first sampling switch must conduct for the full signal range

**Solution:** Replace the switch with a resistor

A resistor connects the input to the sampling capacitor. The resistor is linear, and independent of the supply.

During charge transfer, a transistor pulls the node between the resistor and the capacitor to ground. The source of the transistor is at ground, so the overdrive is constant. Ahn used this in an audio ADC with a supply of 0.6 V [@Ahn05].

![inline](../media/dct_switchedrc_tikz.pdf)

<sub>Figure 102: Switched-RC sampling. The floating input switch is replaced by a resistor (red), and the only switch on the signal side goes to ground</sub>

**Comments:** The input is not disconnected during charge transfer

During charge transfer the resistor and the on-resistance of the transistor are a voltage divider, so a fraction of the input leaks through. The resistor must be much larger than the on-resistance, which limits the sampling bandwidth.

-->

---

<!--pan_skip: -->

## Switched-RC

![right fit](../media/dct_switchedrc_tikz.pdf)

<sub>The input switch does not conduct</sub>

A resistor instead of the switch

---

<!--pan_doc:

## Bias current at the virtual ground

**Problem:** At 1 V supply, the amplifier can't have its input at half the supply

In an inverting amplifier with resistors the input, the output and the virtual ground have the same quiescent voltage. The input and output need $V_{DD}/2$ for the largest swing. A PMOS input pair does not work at $V_{DD}/2$ when the threshold voltage is above 0.5 V [@Mortezapour00].

**Solution:** Draw a constant current from the virtual ground

The positive input of the amplifier is connected to $V_x$, one $V_{DSsat}$ above ground. A current source at the virtual ground gives a voltage drop across both resistors, from $V_{DD}/2$ to $V_x$. The current is

$$ I_1 = \left(\frac{V_{DD}}{2} - V_x\right)\left(\frac{1}{R_1} + \frac{1}{R_2}\right) $$

The switches are placed at the virtual ground. They only see the low voltage $V_x$, and NMOS switches have sufficient overdrive [@Mortezapour00].

![inline](../media/dct_vgbias_tikz.pdf)

<sub>Figure 103: Inverting amplifier with the virtual ground close to the negative supply. The bias current is red. Redrawn from [@Mortezapour00]</sub>

**Comments:** The current source adds noise, and must follow the resistors

If $V_x$ is closer to ground, the noise from the current source increases. The current was planned to come from a bias circuit with matched resistors. In the test chip it was set with external resistors.

The minimum supply is reduced by approximately one threshold voltage. The same current was used at the input of the DAC amplifiers. The comparator also had resistors at its input, and compared currents [@Mortezapour00].

-->

---

<!--pan_skip: -->

## Bias current at the virtual ground

![right fit](../media/dct_vgbias_tikz.pdf)

<sub>No input at half of 1 V</sub>

A current moves the virtual ground

---

<!--pan_doc:

## Opamp reset

**Problem:** The turn-on time of a switched-opamp limits the clock frequency

**Solution:** Keep the amplifier on, and connect it in unity gain feedback during reset

In a switched-opamp the amplifier is turned off during reset, and needs time to turn on again.

Keskin [@Keskin02] and Chang [@Dong-Young03] kept the amplifier on, with unity gain feedback during reset. The output is then at a known voltage, and the next sampling capacitor is reset by the amplifier. No switch is needed between them.

![inline](../media/dct_opreset_tikz.pdf)

<sub>Figure 104: Two integrators where the amplifiers are in unity gain feedback during reset, red, and the calculated outputs. There is no switch between $V_1$ and $C_1$. Redrawn from [@Keskin02]</sub>

**Comments:** The output must slew to the reset voltage and back in each clock period

Chang reported a pipeline at 25 MS/s from a 1.4 V supply, in a technology with thresholds of 0.7 V and 0.9 V.

-->

---

<!--pan_skip: -->

## Opamp reset

![right fit](../media/dct_opreset_tikz.pdf)

<sub>The amplifier is slow to turn on</sub>

Keep it on, reset in unity gain

---

#[fit] Sampling front end

<!--pan_doc:

The first sampling circuit of a converter sees the full input swing, with no gain in front of it. Its noise, distortion and settling error add directly to the input.

The techniques in this section remove the amplifier in the first sample-and-hold, or reduce the requirements on it.

-->

---

<!--pan_doc:

## Matched sampling paths

**Problem:** A sample-and-hold amplifier in front of a pipeline adds noise, distortion and power

Without the amplifier, the comparators and the residue circuit in the first stage both sample a moving input. A delay difference $\Delta t$ gives a difference in the sampled voltage of up to

$$ V_{err} = 2\pi f_{in} A \Delta t $$

for a sine wave with amplitude $A$.

**Solution:** Sample with the comparators and the residue circuit at the same time, through equal networks

Mehr gave the two sampling networks the same topology and time constant [@Mehr00]. The remaining error is an error in the comparator decision, and is corrected by the redundancy of the stage.

Ali used one clock for both networks. Each of the eight comparator networks has the bandwidth of one of the eight capacitors in the residue circuit [@ali06]. Bardsley added a variable resistor at the comparator input, which was adjusted in a factory calibration [@bardsley06].

![inline](../media/dct_matchedpath_tikz.pdf)

<sub>Figure 105: The residue circuit and the comparators, red, sample the input at the same time through networks with the same time constant. A time difference $\Delta t$ gives a voltage difference $V_{err}$. Redrawn from [@Mehr00]</sub>

**Comments:** The error must be less than the redundancy. The comparators use a part of the settling time

For an input of 2 V peak-to-peak at 500 MHz, the total timing difference must be less than 20 ps [@ali06].

The comparators can't start before the sample is taken. At 125 MS/s the first residue amplifier had about 2 ns to settle, compared to 3.5 ns with a sample-and-hold amplifier [@ali06].

-->

---

<!--pan_skip: -->

## Matched sampling paths

![right fit](../media/dct_matchedpath_tikz.pdf)

<sub>The sample-and-hold adds noise</sub>

Two equal sampling networks

---

<!--pan_doc:

## Comparison on the held sample

**Problem:** Two separate sampling networks must match in bandwidth and timing

**Solution:** Hold the sample with the residue amplifier, and connect the comparators to the output

The input is sampled on $C_1$ and $C_2$. At the start of the second phase only $C_2$ is connected, from the output to the input of the amplifier. The left plate of $C_1$ is open. The output then goes to the sampled input voltage, and the comparators decide.

After a delay $C_1$ is connected to $D V_R$, and the output settles to $2V_{in} - D V_R$. The comparators and the residue use the same sample, so the timing difference is gone [@li08] [@ahmed08].

![inline](../media/dct_heldcmp_tikz.pdf)

<sub>Figure 106: First pipeline stage without a front-end sample-and-hold. The comparators (red) see the held sample at the output of the amplifier. Redrawn from [@li08] and [@ahmed08]</sub>

**Comments:** The amplifier must be faster, because it settles twice

The first settling only has to be accurate to the redundancy of the stage. For a stage that resolves $B_1$ bits, Li found a minimum time of $(B_1+1)\ln 2 \cdot C_L/G_m$ [@li08].

Lee merged the sample-and-hold with the first stage in another way. The input is sampled on a separate capacitor while the amplifier finishes the previous residue. The sample is then transferred to the feedback capacitors, and the comparators decide during this transfer [@leebg08].

-->

---

<!--pan_skip: -->

## Comparison on the held sample

![right fit](../media/dct_heldcmp_tikz.pdf)

<sub>Two networks must match</sub>

Compare the held output

---

<!--pan_doc:

## Precharged sample-and-hold

**Problem:** The amplifier in a sample-and-hold must drive the load from zero to the full signal in half a period

**Solution:** Charge the output from the input during sampling, and let the amplifier supply the difference

During sampling the input charges the sampling capacitor $C_i$, the load $C_L$ and a coupling capacitor $C_o$. The output of the amplifier is held at a fixed voltage.

In the hold phase the amplifier drives the output through $C_o$. The output is already close to the final value, so the amplifier output moves by the remaining difference [@lee07a]. With the voltages $V_{co}$ and $V_{cl}$ on $C_o$ and $C_L$ after sampling, and an amplifier gain $A_0$, the output is

$$ V_o \approx V_i\left[1 + \frac{1}{A_0}\left(\frac{V_{co}}{V_i} - 1\right) + \frac{1}{A_0}\frac{C_L}{C_o}\left(\frac{V_{cl}}{V_i} - 1\right)\right] $$

![inline](../media/dct_precharge_tikz.pdf)

<sub>Figure 107: Precharged sample-and-hold, one half of the differential circuit. The wire from the input to the output and the coupling capacitor are red. Redrawn from [@lee07a]</sub>

**Comments:** The input must drive the load

The input network has a different bandwidth if the load changes. Lee used the circuit in front of two interleaved channels, where a mismatch between the two loads gives a tone. Two unity-gain buffers between the input and the load removed the dependence on the load. An error in a buffer only makes the precharge less accurate [@lee07a].

-->

---

<!--pan_skip: -->

## Precharged sample-and-hold

![right fit](../media/dct_precharge_tikz.pdf)

<sub>The amplifier charges the full load</sub>

The input charges it first

---

<!--pan_doc:

## Input common-mode cancellation

**Problem:** A pseudo-differential integrator integrates the common mode of the input

Without a tail current source the common mode is amplified in the same way as the signal. A variation in the input common mode uses a part of the output swing.

**Solution:** Sample both inputs onto each summing node, with opposite sign

One capacitor is connected between $V_{i+}$ and the summing node in $\phi_1$. The charge $C V_{i+}$ goes into the node. A second capacitor samples $V_{i-}$ in $\phi_1$, with the right plate at ground, and is connected to the same node in $\phi_2$. The charge is then $-C V_{i-}$. The sum is

$$ Q = C(V_{i+} - V_{i-}) $$

The common mode cancels, and the differential signal adds [@cao07].

![inline](../media/dct_cmcancel_tikz.pdf)

<sub>Figure 108: Sampling network that removes the input common mode, for one of the two summing nodes. The branch with opposite sign is red. The feedback DAC is not drawn. Redrawn from [@cao07]</sub>

**Comments:** The cancellation depends on the matching of the two capacitors

The differential circuit needs four copies of the sampling branch. The input can have a rail-to-rail common mode, or be driven single-ended.

The amplifier charges half of the sampling capacitance in each clock phase. In a conventional integrator it charges all of it in one phase. Cao estimated a power saving of 30 % from the more even load [@cao07].

-->

---

<!--pan_skip: -->

## Input common-mode cancellation

![right fit](../media/dct_cmcancel_tikz.pdf)

<sub>The common mode is integrated</sub>

Sample both inputs, opposite sign

---

<!--pan_doc:

## Charge reset

**Problem:** The sampling capacitor remembers the previous sample

At the start of the tracking phase the capacitor still has the charge from the previous conversion. The input settles with the time constant $\tau = (R_s + R_{on}) C_s$, where $R_s$ is the output resistance of the driver. After a tracking time $t$, a fraction $e^{-t/\tau}$ of the initial error remains.

In the circuit of Van de Vel, a part of the charge moves to a feedback capacitor during amplification, and this part is a nonlinear function of the sample. The remaining error is then distortion [@VenDeVel09].

**Solution:** Discharge the capacitor before it is connected to the input

A switch connects the input side of each sampling capacitor to a fixed voltage, in a short reset phase in front of the tracking phase. The settling error is then independent of the previous sample [@VenDeVel09].

![inline](../media/dct_chargereset_tikz.pdf)

<sub>Figure 109: A switch, red, discharges the sampling capacitor before the tracking phase. The capacitor voltage is calculated for two different previous samples, with and without reset. Redrawn from [@VenDeVel09]</sub>

**Comments:** The reset takes a part of the tracking time

The resistance of the driver is not in the reset path. It was typically 50 $\Omega$, compared to a few ohm for the switches, so the reset phase can be short [@VenDeVel09].

Varzaghani had no time for a reset at 1.2 GS/s. In the pipeline the sign of the previous residue is known, and a small capacitor injected a charge of opposite sign. The memory error decreased from 4 % to 2 % of the swing [@Varzaghani09].

-->

---

<!--pan_skip: -->

## Charge reset

![right fit](../media/dct_chargereset_tikz.pdf)

<sub>The capacitor keeps the last sample</sub>

Discharge it first

---

#[fit] Quantization noise

<!--pan_doc:

Feedback around a quantizer shapes the quantization noise out of the signal band. Van de Plassche used this principle in a five-digit converter in 1977 [@Plassche77]. The theory is in [Oversampling and Sigma-Delta ADCs](https://analogicus.com/aic2027/oversampling_and_sigma-delta_adcs).

-->

---

<!--pan_doc:

## Cascading (MASH)

**Problem:** High-order single loops are conditionally stable

A higher order gives more noise-shaping. A third-order loop with a 1-bit quantizer needs a reduced noise transfer function gain to be stable, which reduces the resolution.

**Solution:** Use several low-order loops, where each converts the quantization error of the previous

The quantization error $E_1$ of the first loop is converted by a second loop. The digital representation of $E_1$ is filtered with the noise transfer function of the first loop, and subtracted from the output [@Matsuya87].

The output has the quantization noise of the second loop only, shaped by both loops. A second-order loop followed by a first-order loop gives third-order shaping, with the stability of the low-order loops [@Ribner91].

![inline](../media/dct_mash_tikz.pdf)

<sub>Figure 110: A 2-1 cascade. The second loop converts the quantization error of the first, and the digital filters (red) cancel it at the output</sub>

**Comments:** The digital filter must match the analog filter

The cancellation assumes that the noise transfer function of the first loop is known. Finite integrator gain and capacitor mismatch make the analog filter different from the digital. A part of $E_1$ then leaks to the output, with only the shaping of the first loop.

A cascade is therefore more sensitive to amplifier gain than a single loop. Breems calibrated the digital filter to follow the analog circuit [@Breems04].

-->

---

<!--pan_skip: -->

## Cascading (MASH)

![right fit](../media/dct_mash_tikz.pdf)

<sub>High-order loops are unstable</sub>

Convert the error of the first loop

---

<!--pan_doc:

## Multibit quantizer in the last stage

**Problem:** The error of a multibit feedback DAC is added at the input of the loop

A 4-bit quantizer increases the dynamic range by almost 24 dB compared to one bit [@Brandt91a]. The error of the feedback DAC is added to the input signal, and is not shaped.

**Solution:** Use one bit in the first stage of a cascade, and several bits in the last stage

Brandt used a second-order loop with one bit, followed by a first-order loop with several bits [@Brandt91a]. The 1-bit DAC has two levels, and is linear.

The output of the second loop is multiplied with $(1-z^{-1})^2$ in digital, to cancel the quantization error of the first loop. The error $E_D$ of the multibit DAC is multiplied with the same factor

$$ Y = z^{-2}X + z^{-1}(1-z^{-1})^2 E_D - (1-z^{-1})^3 E_2 $$

where $E_2$ is the quantization error of the second loop.

![inline](../media/dct_mashmb_tikz.pdf)

<sub>Figure 111: A cascade with a 1-bit quantizer in the first loop and an $N$-bit quantizer in the second. The error $E_D$ of the multibit DAC, red, is multiplied by $(1-z^{-1})^2$. Redrawn from [@Brandt91a]</sub>

**Comments:** The large error of the 1-bit quantizer must be cancelled in digital

In a simulation of a third-order modulator with 12-bit dynamic range, the cascade needed a DAC with a linearity of 6 bits, and a single loop more than 10 bits [@Brandt91a].

At low oversampling ratios Vleugels used several bits in the first stage, to reduce the quantization error that leaks to the output [@Vleugels01], and Fujimori used four bits in all the stages [@Fujimori00]. Both used [element rotation](#element-rotation) in the first DAC.

-->

---

<!--pan_skip: -->

## Multibit quantizer in the last stage

![right fit](../media/dct_mashmb_tikz.pdf)

<sub>Multibit DAC errors add to the input</sub>

One bit first, several bits last

---

<!--pan_doc:

## Pipeline outside the loop

**Problem:** A pipelined quantizer has a latency of several clock cycles, which reduces the stability of a sigma-delta loop

The quantizer is inside the feedback loop. A flash ADC has a short delay, but the number of comparators doubles for each bit.

**Solution:** Use a flash ADC in the loop, and convert its quantization error with a pipeline after the loop

The difference between the input of the flash and the output of the DAC is the quantization error. A pipeline converts it, and a digital filter with the same transfer function as the noise transfer function of the loop shapes the result. The output of the flash is delayed by the latency of the pipeline, and the two are added [@Brooks97].

The quantization error of the flash cancels. The error of the pipeline is left, with the noise-shaping of the loop.

![inline](../media/dct_sdpipe_tikz.pdf)

<sub>Figure 112: Sigma-delta modulator followed by a pipeline. The pipeline and its digital filter (red) are outside the loop, so the latency does not affect the stability. Redrawn from [@Brooks97]</sub>

**Comments:** Errors in the analog loop filter leak the quantization error of the flash to the output

Brooks used a second-order loop with a 5-bit flash, and a 12-bit pipeline. The flash was at the same time the first stage of the pipeline [@Brooks97].

The digital filter is fixed, and the noise transfer function depends on the capacitors and the amplifiers. More bits in the flash reduce the error that leaks. Dynamic element matching was used in the 5-bit feedback DAC.

-->

---

<!--pan_skip: -->

## Pipeline outside the loop

![right fit](../media/dct_sdpipe_tikz.pdf)

<sub>Latency in the loop</sub>

A pipeline converts the error outside

---

<!--pan_doc:

## Truncation of the feedback word

**Problem:** The number of elements in the feedback DAC doubles for each bit in the quantizer

The elements must match. The logic for dynamic element matching increases with the number of elements.

**Solution:** Reduce the word length in front of the DAC with a digital sigma-delta modulator, and cancel the truncation error in digital

A digital sigma-delta modulator truncates the output of the ADC to a few levels. This adds the truncation error $E_T$ to the feedback, shaped with $1-z^{-1}$. After one integrator the error is $-z^{-1}E_T$.

$E_T$ is the result of a logic operation, so its value is known. It is multiplied with $z^{-1}$ in digital, and added at the output of the ADC [@Yu05].

![inline](../media/dct_truncshape_tikz.pdf)

<sub>Figure 113: Truncation error shaping and cancellation in a loop with one integrator. The digital path for the truncation error is red. Redrawn from [@Yu05]</sub>

**Comments:** The cancellation needs an analog integrator that is equal to the digital model. The truncation error increases the swing

Yu used a second-order loop with a 16-level ADC. The DAC at the first integrator had three levels, and the DAC at the second had five. Dynamic element matching was not used [@Yu05].

A mismatch between the integrator and the digital model leaves a part of $E_T$, which is noise-shaped by the digital modulator. The truncation adds noise at high frequency to the output of the integrators.

In an earlier method described in [@Brooks97], one bit is fed back, and the lower bits are combined with the output in digital to cancel the truncation error.

-->

---

<!--pan_skip: -->

## Truncation of the feedback word

![right fit](../media/dct_truncshape_tikz.pdf)

<sub>DAC elements double for each bit</sub>

Fewer bits back, cancel the difference

---

<!--pan_doc:

## Noise coupling

**Problem:** One more order of noise-shaping needs one more integrator

**Solution:** Add the delayed quantization error of one modulator to the quantizer input of a second modulator

Lee divided a modulator in two halves with the same input, and averaged the two outputs [@Lee08a]. The quantization error is the difference between the output and the input of the quantizer. The error of each modulator is delayed by one clock cycle, and subtracted at the quantizer input of the other:

$$ V_1 = U + NTF(Q_1 - z^{-1}Q_2) $$

$$ V_2 = U + NTF(Q_2 - z^{-1}Q_1) $$

The average is

$$ V = U + NTF(1-z^{-1})\frac{Q_1+Q_2}{2} $$

which has one more order of noise-shaping.

![inline](../media/dct_noisecpl_tikz.pdf)

<sub>Figure 114: Two modulators that share quantization noise. The coupling paths are red, and cross without a connection. Redrawn from [@Lee08a]</sub>

**Comments:** Needs an adder at the quantizer input

A modulator with [input feedforward](#input-feedforward) already has this adder, and no additional amplifier was needed [@Lee08a]. Errors in the coupling paths are shaped by the loop filter.

The error from the other modulator is not correlated with the signals in the loop, and acts as dither.

Lee also operated the two modulators in opposite clock phases. The delay in the coupling is then half a clock cycle.

-->

---

<!--pan_skip: -->

## Noise coupling

![right fit](../media/dct_noisecpl_tikz.pdf)

<sub>One more order needs one more integrator</sub>

Add the noise of the other modulator

---

<!--pan_doc:

## Continuous-time loops

**Problem:** Switched-capacitor integrators must settle in each clock cycle, and the input needs an anti-alias filter

The settling requirement sets the bandwidth, and thereby the power, of the amplifier. The sampling at the input folds noise and interferers.

**Solution:** Use a continuous-time loop filter, and sample at the quantizer

The loop filter is made with resistors and capacitors. The only clocked element is the quantizer, which is placed after the gain of the loop filter. Sampling errors are shaped together with the quantization noise. Signals close to the sampling frequency are attenuated by the loop filter before they are sampled, which gives anti-alias filtering.

![inline](../media/dct_ctsd_tikz.pdf)

<sub>Figure 115: Continuous-time sigma-delta modulator. The sampling happens in the quantizer. Below, the feedback pulse for a current DAC and for a switched-capacitor DAC, with jitter on the falling edge</sub>

**Comments:** Jitter on the feedback DAC is not shaped. The RC product must be tuned

The feedback charge is current times time, so jitter on the clock edge changes the charge. The DAC is connected to the input, and its error is not shaped. A switched-capacitor DAC delivers most of the charge early in the period, so the current at the clock edge is small [@vanVeldhoven03]. A multi-bit DAC has smaller steps, which also reduces the error [@Paton04].

The RC time constant can vary by 20 % or more over process corners. The delay in the quantizer and the DAC reduces the phase margin of the loop.

-->

---

<!--pan_skip: -->

## Continuous-time loops

![right fit](../media/dct_ctsd_tikz.pdf)

<sub>Each integrator must settle</sub>

Sample at the quantizer

---

<!--pan_doc:

## Capacitor DAC with switched resistor

**Problem:** A switched-capacitor DAC reduces the effect of jitter, but has a high peak current

The error from jitter on the falling edge is $\Delta Q = I(t_{edge}) \Delta t$. The current from a capacitor discharged through a resistor decays, and is small at the edge. To deliver the same charge in the same time, the peak current must be higher. The amplifier in the first integrator must handle the peak without slewing.

**Solution:** Reduce the resistor in steps while the capacitor discharges

The current is the capacitor voltage divided by the resistance. If the resistance falls at the same rate as the voltage, the current is constant. In the last part of the pulse the resistance is kept constant, and the current decays.

Anderson used switched resistors. In each step the current decays, and goes back to the start value when the resistance is reduced [@Anderson09].

![inline](../media/dct_scsr_tikz.pdf)

<sub>Figure 116: Feedback pulses with the same charge, calculated with the equations in [@Anderson09]. The red area is the error from a time error at the falling edge. The switched resistor gives half the peak current of the fixed resistor</sub>

**Comments:** The switching instants are not evenly spaced, and need a clock phase each

For 20 to 40 dB reduction of the jitter noise, the peak current is 2 to 4 times lower than with a fixed resistor. Three to five steps are enough in the examples in [@Anderson09].

A longer time with constant current reduces the peak, but gives less time for the final decay.

-->

---

<!--pan_skip: -->

## Capacitor DAC with switched resistor

![right fit](../media/dct_scsr_tikz.pdf)

<sub>High peak current</sub>

Lower the resistance in steps

---

<!--pan_doc:

## Pulse-width modulated feedback

**Problem:** Unequal rise and fall times in a 1-bit DAC give an error that depends on the bit pattern

The bit patterns 0101 and 0110 have the same average, but not the same number of edges. If the rising and falling edges are different, the feedback charge is different for the two patterns [@kulchycki08].

**Solution:** Use a pulse-width modulator as the quantizer, with one rising and one falling edge in each period

Leopold compared the output of the integrator to a ramp with a frequency of 1 kHz [@Leopold91]. The feedback is switched to the higher of two references while the integrator output is above the ramp, and to the lower for the rest of the period.

The comparator output is sampled with a 1 MHz clock, so the pulse is a whole number of clock cycles. A counter adds the cycles. The feedback DAC has two levels, and the quantizer has 1000 steps in time.

![inline](../media/dct_pwm_tikz.pdf)

<sub>Figure 117: Pulse-width modulated feedback (red), and calculated waveforms. The input goes from 0.3 to 0.7 of the reference after two periods. The number of edges in each period is constant. Redrawn from [@Leopold91]</sub>

**Comments:** The clock must be $2^N$ times faster than the ramp for $N$ bits in the quantizer

The time difference between the rising and the falling edge gives an offset. A difference of 10 ns was measured in the circuit. For an error below 1 ppm with a 1 ns difference, the period must be at least 1 ms. The converter used one second for a 20-bit result [@Leopold91].

-->

---

<!--pan_skip: -->

## Pulse-width modulated feedback

![right fit](../media/dct_pwm_tikz.pdf)

<sub>Charge depends on the bit pattern</sub>

One pulse in each period

---

<!--pan_doc:

## Passive loop filter

**Problem:** The integrators use a large part of the power in a sigma-delta modulator

**Solution:** Use a loop filter with only switches and capacitors

A passive filter has no gain. The gain in the loop is given by the comparator, which amplifies a small input to a full logic level [@Chen97].

![inline](../media/dct_passivesd_tikz.pdf)

<sub>Figure 118: A sigma-delta modulator with a loop filter of switches and capacitors, red. The plot is the calculated gain of the filter for $C_1 = 20\,C_{R1}$ and $C_2 = 20\,C_{R2}$, compared to two active integrators. Redrawn from [@Chen97]</sub>

**Comments:** The comparator noise is not attenuated by gain in front of it

In a modulator with active integrators, the comparator noise is divided by the gain of the first integrator. In the passive modulator the signal at the comparator is attenuated, and the comparator noise referred to the input is larger.

Chen reported 13 bits with 0.25 mW in 1997. The input switches were also used as a mixer.

Song used a combination of active and passive integrators [@song08].

-->

---

<!--pan_skip: -->

## Passive loop filter

![right fit](../media/dct_passivesd_tikz.pdf)

<sub>Integrators use the power</sub>

Only switches and capacitors

---

<!--pan_doc:

## Incremental and extended counting

**Problem:** A free running sigma-delta modulator has memory of earlier samples, and idle tones

Sensor applications often need one independent conversion result for each measurement.

**Solution:** Reset the modulator, run it for a fixed number of cycles, and filter the output

The integrator is reset, the modulator runs for $2^N$ cycles, and the ones are counted. Each conversion is independent of the previous. The operation is similar to a dual-slope converter where the two slopes are interleaved. Robert reported an accuracy of 16 bits in 1987 [@Robert87].

A second integrator reduces the number of cycles [@Robert88].

At the end of the conversion the quantization error is stored on the integrator. In extended counting the same amplifier and capacitors are reused as a cyclic converter to find the remaining bits [@Rombouts01].

![inline](../media/dct_increment_tikz.pdf)

<sub>Figure 119: A first-order modulator that is reset before each conversion, red. The integrator output is calculated for two conversions of 16 cycles, with inputs of $0.34\,V_R$ and $0.72\,V_R$. Inspired by [@Robert87]</sub>

**Comments:** The first-order version needs $2^N$ cycles for N bits

The upper bits are found by the sigma-delta modulator, which does not depend on capacitor matching. The lower bits are found by the cyclic converter, where the matching requirement is lower.

In a zoom ADC the order is opposite. A SAR finds the upper bits, and a sigma-delta modulator converts a small range around the result [@chae13].

Robert removed the offset by swapping the input for half of the conversion [@Robert87].

-->

---

<!--pan_skip: -->

## Incremental and extended counting

![right fit](../media/dct_increment_tikz.pdf)

<sub>The modulator remembers</sub>

Reset, count, and convert the rest

---

<!--pan_doc:

## Bandpass

**Problem:** The signal is a narrow band around a carrier, and a lowpass modulator converts everything from DC

**Solution:** Move the zeros of the noise transfer function to the carrier frequency

The noise transfer function of a lowpass modulator has zeros at DC, where the gain of the integrators is infinite. If each integrator is replaced with a resonator, the zeros are at the resonance frequency. The transformation from $z^{-1}$ to $-z^{-2}$ gives a bandpass modulator at a quarter of the sample rate, with the same stability as the lowpass prototype [@Jantzi93].

$$ z^{-1} \rightarrow -z^{-2} $$

![inline](../media/dct_bandpass_tikz.pdf)

<sub>Figure 120: The zeros and the magnitude of the noise transfer function for a lowpass modulator of second order, black, and the bandpass modulator after the transformation, red. Calculated. Inspired by [@Jantzi93]</sub>

**Comments:** Needs a sample rate of four times the carrier, and an accurate resonance frequency

The mixing with sine and cosine at $f_s/4$ is done after the ADC, as a multiplication with 1, 0, -1 and 0. There is no mismatch between the two paths, and DC offset and flicker noise are outside the signal band.

An error in the resonance frequency reduces the resolution [@Chen97].

If the signal is mixed down before the loop, two lowpass modulators can be used, or one complex modulator with a zero on one side of DC only [@breems07].

-->

---

<!--pan_skip: -->

## Bandpass

![right fit](../media/dct_bandpass_tikz.pdf)

<sub>The signal is around a carrier</sub>

Move the noise zeros to the carrier

---

<!--pan_doc:

## Quadrature sigma-delta

**Problem:** Two real bandpass modulators for $I$ and $Q$ use half of the noise-shaping at negative frequencies, where there is no signal

After an image-reject mixer the signal is complex, with the wanted band at a positive frequency only. The response of a real filter is symmetric around DC. Half of the zeros in the noise transfer function are at the negative frequency.

**Solution:** Couple the $I$ and $Q$ integrators to make complex poles

The output of each integrator goes to the input of the integrator in the other path, with opposite signs [@Jantzi97]. The transfer function

$$ H(z) = \frac{1}{z - 1 - d - jc} $$

has one pole, and it is not mirrored around DC. All the zeros of the noise transfer function can be placed in the signal band.

![inline](../media/dct_quadsd_tikz.pdf)

<sub>Figure 121: Complex integrator with cross-coupling (red), and calculated noise transfer functions for two real bandpass modulators (blue) and a quadrature modulator (red) with the same number of integrators. Redrawn from [@Jantzi97]</sub>

**Comments:** Mismatch between $I$ and $Q$ folds quantization noise from the image band

The noise transfer function is not zero at the image frequency. If the two paths are different, a part of that noise is moved to the signal band. Jantzi placed one of the four zeros in the image band to reduce this error [@Jantzi97], and so did Schreier [@schreier06].

Henkel made a continuous-time version, with resistors between two active-RC integrators [@Henkel02].

-->

---

<!--pan_skip: -->

## Quadrature sigma-delta

![right fit](../media/dct_quadsd_tikz.pdf)

<sub>Half of the zeros are at $-f$</sub>

Couple I and Q

---

<!--pan_doc:

## Data-dependent DAC exchange

**Problem:** Mismatch between the feedback DACs in $I$ and $Q$ gives an image of the signal

With a gain mismatch $\Delta$, the output is approximately $(I + jQ) + \Delta(I - jQ)$. The second term is mirrored around DC.

If the two DACs are exchanged with a fixed clock or at random, the exchange is multiplied with the quantization noise at high frequency, and moves noise into the signal band.

**Solution:** Exchange the two DACs only when the two output bits are equal

Breems used the exclusive-or of the two bits to control the exchange [@Breems01]. The sign of the mismatch error is then the product of the bits. With bits that are $\pm 1$, $I^2 = Q^2 = 1$, and

$$ \Delta (I - jQ) I Q = -j\Delta (I + jQ) $$

The error has the same spectrum as the signal, with a phase shift of 270 degrees, and the image is gone. No quantization noise is moved.

![inline](../media/dct_dacswap_tikz.pdf)

<sub>Figure 122: Top: the two feedback DACs of a complex modulator are exchanged when the two output bits are equal. Bottom: simulated output spectrum with 20 % difference between the DACs. The exchange and the image are red. Redrawn from [@Breems01]</sub>

**Comments:** Corrects the feedback DACs, but not the input resistors and the mixers

With 20 % intentional mismatch the image rejection increased from 20 dB to 60 dB. The remaining image came from the switches, the input resistors, the mixers and the oscillator signals [@Breems01].

The calculation is valid for 1-bit outputs. The exchange operates during conversion, and follows changes in temperature and supply.

-->

---

<!--pan_skip: -->

## Data-dependent DAC exchange

![right fit](../media/dct_dacswap_tikz.pdf)

<sub>I and Q mismatch gives an image</sub>

Exchange the DACs when the bits are equal

---

<!--pan_doc:

## Double-delay resonator

**Problem:** Capacitor mismatch moves the resonance frequency of a resonator made from two integrators

The resonance frequency is given by capacitor ratios. For an oversampling ratio of 150, the error must be below 0.1 % to limit the increase of the in-band noise to 1 dB [@Salo02].

**Solution:** Store each sample for two clock periods, and invert it

The amplifier has two integration capacitors, which are used in alternate clock periods. When a capacitor is used again, it holds the sample from two periods earlier. In the differential circuit it is then connected to the opposite side of the amplifier, which gives the sign inversion [@Salo02]. The transfer function is

$$ H(z) = -\frac{C_s}{C_i}\frac{z^{-1}}{1 + z^{-2}} $$

The poles are at $f_s/4$, and are set by the clock sequence.

![inline](../media/dct_ddres_tikz.pdf)

<sub>Figure 123: Double-delay resonator with one amplifier, drawn single ended. The polarity (red) of each capacitor is reversed every second time it is used. Redrawn from [@Salo02]</sub>

**Comments:** The center frequency is fixed at $f_s/4$. Mismatch between the two capacitors gives an image

Low amplifier gain reduces the depth of the notch, but does not move it.

The two capacitors handle every second sample. If they are different, the output has an attenuated copy of the signal, mirrored around $f_s/4$.

The amplifier is active in one clock phase only. Salo later used it for two resonators, so that a fourth-order modulator needed one amplifier [@Salo03]. Liu used double sampling in a related circuit with one amplifier [@Schen-Iuan00].

-->

---

<!--pan_skip: -->

## Double-delay resonator

![right fit](../media/dct_ddres_tikz.pdf)

<sub>Mismatch moves the resonance</sub>

Store two periods, and invert

---

<!--pan_doc:

## Resonator tuned as an oscillator

**Problem:** The resonance frequency of an LC or RC resonator varies with the process

The inductors used by Schreier had a tolerance of 10 % [@Scheier02]. The zeros of the noise transfer function move with the resonance frequency, out of the signal band.

**Solution:** Turn the resonator into an oscillator, measure the frequency, and trim the capacitors

In the tuning mode the LC tank is connected to a circuit with negative transconductance, and it oscillates. The frequency is compared to a divided clock, and the result controls a successive approximation search for the 9-bit code of a capacitor array [@Scheier02]. The tank was tuned to within 1 %.

An active-RC resonator oscillates if a small positive feedback is added. The frequency was measured by counting the number of periods in a fixed number of clock cycles [@schreier06].

![inline](../media/dct_lctune_tikz.pdf)

<sub>Figure 124: Top: an LC resonator with trim capacitors. A negative transconductance makes it oscillate, and the measured frequency controls a search for the trim code (red). Bottom: calculated frequency in each step. Redrawn from [@Scheier02]</sub>

**Comments:** The tuning is done at power-up, and not during conversion

A switched-capacitor resonator also needs tuning if the requirement is high. Colonna found that a capacitor mismatch of 0.5 %, or an amplifier gain below 80 dB, reduced the dynamic range. The circuit first increased the quality factor of the resonator, and then centered the notch [@Colonna04].

-->

---

<!--pan_skip: -->

## Resonator tuned as an oscillator

![right fit](../media/dct_lctune_tikz.pdf)

<sub>The resonance varies with process</sub>

Let it oscillate, count, and trim

---

<!--pan_doc:

## Flux quantum feedback

**Problem:** In a bandpass sigma-delta at GHz, the comparator is slow, the inductors are lossy, and the feedback pulses vary

The noise shaping depends on the quality factor of the resonator. The clock rate is limited by the decision time of the comparator. The feedback pulses must be equal, since an error in a pulse adds directly to the input [@Bulzacchelli02].

**Solution:** Use Josephson junctions and a superconducting transmission line

A Josephson junction is two superconductors with a thin insulator between them. When the current exceeds a critical value, the junction gives a voltage pulse. The area of the pulse is always one magnetic flux quantum

$$ \int V\,dt = \Phi_0 = 2.07 \text{ mV ps} $$

The resonator is a superconducting microstrip line with a loaded quality factor above 5000. The current from the line goes to a comparator with two junctions. A sampling pulse switches one or the other, depending on the current. The output pulse also goes back into the line, and is the feedback of the modulator. There is no separate DAC [@Bulzacchelli02].

![inline](../media/dct_fluxq_tikz.pdf)

<sub>Figure 125: Top: a superconducting bandpass sigma-delta modulator. The Josephson junctions are drawn as crosses. Bottom: calculated current and voltage of $J_2$. Each output pulse has the area of one flux quantum, and is also the feedback (red). Redrawn from [@Bulzacchelli02]</sub>

**Comments:** Works at 4.2 K

The sampling rate was 42.6 GHz, with a center frequency of 2.23 GHz. The line has several resonances, and they all affect the noise shaping.

There is no superconducting circuit with high linear gain, equivalent to an opamp. A modulator with more than one resonator in the loop is therefore difficult to make [@Bulzacchelli02].

-->

---

<!--pan_skip: -->

## Flux quantum feedback

![right fit](../media/dct_fluxq_tikz.pdf)

<sub>At GHz the pulses are not equal</sub>

Each pulse is one flux quantum

---

<!--pan_doc:

## Noise-shaped SAR

**Problem:** The comparator noise limits the resolution of a SAR

**Solution:** Filter the residue on the capacitor array, and add it to the next sample

After the last decision, the voltage on the top plate of the capacitor array is the quantization error and the comparator noise.

The residue is filtered, and added to the next sample. The converter is then a sigma-delta modulator with a SAR as quantizer [@fredenburg12]. The comparator noise is also shaped.

![inline](../media/l06/nssar_arch_tikz.pdf)

<sub>Figure 126: Noise-shaping SAR ADC. The loop filter takes the residue from the capacitor array. Redrawn from [@garvik19]</sub>

**Comments:** The mismatch of the capacitor array is not shaped

Garvik used two OTAs in the loop filter, and used the noise-shaping to calibrate the capacitor array [@garvik19].

Calibration or element rotation is used to correct the mismatch.

-->

---

<!--pan_skip: -->

## Noise-shaped SAR

![right fit](../media/l06/nssar_arch_tikz.pdf)

<sub>Comparator noise limits the SAR</sub>

Filter the residue, add it next time

---

<!--pan_doc:

## Multistage comb filter

**Problem:** A decimation filter for the full sample rate and a large decimation factor needs long words

The filter must attenuate the quantization noise, and the signals that fold to the signal band when the sample rate is reduced. Fujimori needed 110 dB attenuation. With one comb filter for a decimation by 64, this gives order 11 at the full sample rate [@Fujimori97].

**Solution:** Decimate in several stages, with a low filter order at the high sample rate

A comb filter is an accumulator at the high rate, followed by a difference at the low rate. Fujimori used five accumulators and decimation by 16. The orders that were needed to attenuate signals outside the band were added at 8 and 4 times the output rate, with factors of $1+z^{-1}$. An FIR filter did the last decimation by two, and corrected the droop in the passband [@Fujimori97].

Maulik used comb filters of order 4, 5, 7 and 9, with the highest order at the lowest rate [@Maulik00].

![inline](../media/dct_comb_tikz.pdf)

<sub>Figure 127: Two comb filters for decimation by 64. Each block is in the row of its sample rate. The accumulators at the full sample rate are red. Below each filter is the calculated growth of the word length. Redrawn from [@Fujimori97]</sub>

**Comments:** The digital filter injects noise in the substrate

Fujimori avoided digital circuits at half the modulator clock frequency, since noise at that frequency moves quantization noise into the passband. The filter had short logic paths, so that the substrate could settle before the analog sampling instant.

The output rate and the filter can be different for different signals. Naus used one type of modulator in a CD player, for data with 6 bits in 1.5 MHz, and for control signals with 12 bits in 8 kHz [@Naus91].

-->

---

<!--pan_skip: -->

## Multistage comb filter

![right fit](../media/dct_comb_tikz.pdf)

<sub>Long words at the full rate</sub>

Decimate in steps

---

#[fit] Sigma-delta stability and tones

<!--pan_doc:

The linear model of a sigma-delta modulator treats the quantization error as white noise. The quantizer is nonlinear, so a real modulator can also have tones, overload and instability.

-->

---

<!--pan_doc:

## Input feedforward

**Problem:** The integrators must handle the signal in addition to the quantization noise

**Solution:** Add the input directly at the quantizer

The output then contains the input, and the difference at the input of the loop is only quantization noise. The integrators do not process the signal.

The swing is reduced, and distortion in the amplifiers acts on quantization noise instead of the signal. Roh reported a modulator at 0.9 V [@roh08], and Park at 0.7 V [@Park09].

![inline](../media/dct_ffwd_tikz.pdf)

<sub>Figure 128: Second-order modulator with input feedforward (red). The integrators only see quantization noise</sub>

**Comments:** Adds a summing node in front of the quantizer, with less time for the quantizer and the DAC

The input is sampled at the first summing node and at the quantizer at the same time, which leaves little time for the quantizer and the DAC. Park delayed the feedforward path to relax the timing.

With a multi-bit quantizer the quantization noise is smaller, and the swing is reduced further than with a 1-bit quantizer.

-->

---

<!--pan_skip: -->

## Input feedforward

![right fit](../media/dct_ffwd_tikz.pdf)

<sub>The integrators carry the signal</sub>

Add the input at the quantizer

---

<!--pan_doc:

## Loop delay compensation

**Problem:** The delay in the quantizer and the DAC reduces the stability of a continuous-time loop

The loop filter is designed for a given delay between the sampling instant and the DAC output. The comparators and the logic add delay. The delay of a comparator also depends on its input.

**Solution:** Set the delay to a fixed value with a latch, and add a second feedback path to the quantizer input

![inline](../media/dct_eld_tikz.pdf)

<sub>Figure 129: Compensation of loop delay. The latch makes the delay known, and the second DAC (red) goes around the loop filter</sub>

**Comments:** The quantizer has up to half a clock period or more to decide. The summing node must be fast

The latch makes the delay the same for each decision. The effect of the delay on the loop filter output is known, and a second DAC at the input of the quantizer corrects it [@Yan04]. The noise transfer function is then the same as without delay.

Mitteregger used this at a clock frequency of 640 MHz [@mitteregger06a].

-->

---

<!--pan_skip: -->

## Loop delay compensation

![right fit](../media/dct_eld_tikz.pdf)

<sub>Delay makes the loop unstable</sub>

A second path to the quantizer

---

<!--pan_doc:

## Local overload feedback

**Problem:** A large input makes a high-order loop unstable

**Solution:** Detect overload in each integrator, and correct it with a local feedback DAC

Au used an overload detector on each integrator in a third-order loop [@Au97]. If the output is outside the normal range, a three-level DAC pulls the integrator back. In normal operation the detectors are inactive, and the loop is a third-order single loop.

![inline](../media/dct_localfb_tikz.pdf)

<sub>Figure 130: Top: a third-order modulator with an overload detector and a feedback DAC for each integrator (red). Bottom: simulated output of the third integrator with a full-scale input, without (gray) and with (black) the detectors. Redrawn from [@Au97]</sub>

**Comments:** The correction must be cancelled in digital

The output of the detector is filtered in digital and subtracted from the output, as in a cascaded modulator. Since overload is infrequent, the matching requirement for the filter is lower than in a cascade.

Another method is to reset the integrators when they overload, which gives a transient error at the output.

-->

---

<!--pan_skip: -->

## Local overload feedback

![right fit](../media/dct_localfb_tikz.pdf)

<sub>A large input makes the loop unstable</sub>

Catch each integrator at its limit

---

<!--pan_doc:

## Mixed analog and digital integrator

**Problem:** The supply voltage limits the output of the integrator

The integrators are normally scaled to reduce the swing. The signal is then smaller, and the noise of the amplifiers is not [@Matsuya94].

**Solution:** Subtract a fixed charge when the output is close to the limit, and count it in a digital accumulator

Nys used a first-order sigma-delta modulator as the analog part [@Nys93]. When the output is above a level, the reference is subtracted from the integrator, and the output bit is added in a digital accumulator. The sum

$$ D_{out} + \frac{V_{out}}{b V_{ref}} $$

where $b$ is the gain from the reference, is the integral of the input, and does not depend on the bits. The analog output has fixed limits.

![inline](../media/dct_madi_tikz.pdf)

<sub>Figure 131: Integrator with an analog part and a digital part (red). The sum of the two is the integral of the input. Redrawn from [@Nys93] and [@JaeHoonSim05]</sub>

**Comments:** The digital accumulator must be equal to the analog integrator

Nys used a cascade of four integrators that could be configured as a sigma-delta or an incremental converter.

Shim used three in a third-order loop, where the feedback from the quantizer went to the digital parts only [@JaeHoonSim05]. Finite amplifier gain and capacitor mismatch make the two parts different, which increased the noise and gave tones. Coefficients in the digital part were adjusted until the noise in the signal band was at the minimum.

In [local overload feedback](#local-overload-feedback) the correction is inactive in normal operation.

-->

---

<!--pan_skip: -->

## Mixed analog and digital integrator

![right fit](../media/dct_madi_tikz.pdf)

<sub>The supply limits the integrator</sub>

Subtract a step, count it

---

<!--pan_doc:

## Dither

**Problem:** With a constant input the quantization error is periodic, which gives tones

If the input is constant, the bit pattern repeats, and the spectrum of the quantization error is discrete. In the simulation below the DC input is 1/256 of full-scale, and several of the tones are in the signal band.

**Solution:** Add a random signal in front of the comparator

![inline](../media/dct_dither_tikz.pdf)

<sub>Figure 132: Second-order modulator with one bit and a small DC input. Without dither there are tones in the signal band (shaded). With dither at the comparator they are gone</sub>

**Comments:** Reduces the SNR by about 3 dB, and reduces the stable input range

The dither is added at the comparator, so it is shaped together with the quantization noise. Norman reported a loss of about 3 dB [@Norman96].

In a high-order 1-bit loop, dither reduces the input level where the loop overloads. Wang reduced the density of the dither when the input level increased [@Wang03]. Ong used a sinusoidal dither outside the signal band in a bandpass modulator [@Ong97].

-->

---

<!--pan_skip: -->

## Dither

![right fit](../media/dct_dither_tikz.pdf)

<sub>A constant input gives tones</sub>

Add noise at the comparator

---

#[fit] Time-domain conversion

<!--pan_doc:

Supply voltages and gate delays both decrease with technology scaling. This reduces the voltage resolution of analog circuits, and increases the time resolution.

The slope converters from the 1970s measured time with a clock and a counter. Later time-domain converters use oscillators and delay lines.

-->

---

<!--pan_doc:

## Slopes

**Problem:** Accurate voltage references need matched components

**Solution:** Integrate the input for a fixed time, and measure the time to integrate the reference back to zero

The input is integrated for a fixed number of clock cycles $N_1$. The reference is then integrated with opposite sign, and the cycles $N_2$ until the integrator is at zero are counted.

$$ \frac{N_2}{N_1} = \frac{V_{in}}{V_R} $$

Both slopes use the same resistor, capacitor and clock, which all cancel in the ratio.

![inline](../media/dct_dualslope_tikz.pdf)

<sub>Figure 133: Dual-slope converter. The first slope has a fixed length, the second has a fixed steepness, and the length of the second is the answer (red). See [@Suzuki78] for a complete converter</sub>

**Comments:** Needs up to $2^{N+1}$ clock cycles

The number of clock cycles is up to $2^{N+1}$ for $N$ bits [@Yang05]. If the first slope has a duration of one period of the mains, 50 Hz interference integrates to zero.

The delay of the comparator is an error in $N_2$. Suzuki crossed the comparator level twice with the same slope, so that the delay is the same at start and stop, and cancels [@Suzuki78]. Smarandoiu used a single slope, and measured the input, the reference and ground. The current, the capacitor and the threshold cancel with two subtractions and one division [@Smarandoiu76].

When the clock stops there is a residue on the capacitor. Rodgers multiplied the residue by ten and converted it again, to find the next decimal digit [@Rodgers89].

-->

---

<!--pan_skip: -->

## Slopes

![right fit](../media/dct_dualslope_tikz.pdf)

<sub>Accurate elements must match</sub>

Measure time with one capacitor

---

<!--pan_doc:

## Coarse and fine slopes

**Problem:** A slope converter counts $2^N$ clock periods

With 14 bits the count is up to 16384. At 50 kS/s that is a clock above 800 MHz.

**Solution:** Discharge with a large current first, and with a small current at the end

The sampled voltage is held on a capacitor. A large current $I_M$ discharges the capacitor until a clock edge finds the voltage below a threshold $V_T$. A small current $I_L$ then discharges the rest to zero. Sugawara used $I_M = 64 I_L$ and counted $M$ and $L$ clock periods in the two phases [@Sugawara83]. The output is

$$ D = 64 M + L $$

The number of clock periods is about $2^8 + 2^6 = 320$ for 14 bits.

![inline](../media/dct_coarsefine_tikz.pdf)

<sub>Figure 134: Coarse and fine integration with a current ratio of 8. The large current is red. The output is $8 \cdot 3 + 3 = 27$. With only the small current (dashed) the count takes 27 periods. After [@Sugawara83]</sub>

**Comments:** The ratio of the two currents must be accurate, and the threshold does not have to be

The threshold decides when the current changes, and not the sum of the two counts. An offset in the coarse comparator moves counts from one phase to the other. The threshold must be high enough that the voltage never passes zero in the coarse phase.

For a monotonic output the ratio must be within $64 \pm 0.5$, which is 0.78 %. Sugawara used a resistor array without trimming. The input current of the integrator adds to both currents, and changes the ratio [@Sugawara83].

-->

---

<!--pan_skip: -->

## Coarse and fine slopes

![right fit](../media/dct_coarsefine_tikz.pdf)

<sub>$2^N$ clock periods</sub>

A large current first, then a small one

---

<!--pan_doc:

## Charge balancing

**Problem:** In a dual-slope converter the integrator must store the integral of the complete input

The integrator output increases during the whole first slope. The integration capacitor and the supply voltage set the longest integration time.

**Solution:** Remove a known charge in each clock period while the input is integrated

A comparator detects the sign of the integrator output in each clock period. The reference is connected with the sign that brings the output back towards zero. A counter counts up or down. When the measurement ends, the count is the input in units of the reference charge [@Landsburg77].

A charge smaller than one unit remains on the capacitor. The input is disconnected, and the time to remove the remaining charge is added to the count.

![inline](../media/dct_quantfb_tikz.pdf)

<sub>Figure 135: Charge balancing. The reference feedback is red. In the waveform the input is $0.3 V_R$. The count after ten periods is 2, and the rest is one more count. After [@Landsburg77]</sub>

**Comments:** The switching of the reference adds charge

If the number of switch transitions depends on the input, the charge from the switches is a function of the input. Landsburg divided the clock in groups of eight periods. A group has seven periods up and one down, or one up and seven down. The number of transitions is then constant, and the charge is canceled to a first approximation [@Landsburg77].

The offsets of the buffers and the integrator were stored on a capacitor in a separate auto-zero interval.

The integrator, the comparator and the feedback are the same circuit as a first-order sigma-delta modulator.

-->

---

<!--pan_skip: -->

## Charge balancing

![right fit](../media/dct_quantfb_tikz.pdf)

<sub>The integrator holds the full integral</sub>

Remove a known charge each period

---

<!--pan_doc:

## Dual-ramp DAC

**Problem:** A DAC with one ramp needs $2^N$ clock cycles for each sample

A current discharges a capacitor for a number of clock periods equal to the code. The step size is given by time, and no matched elements are needed. For 14 bits in 20 $\mu$s, the clock frequency would be 819 MHz.

**Solution:** Use a large and a small current at the same time, on the same capacitor

The large current $I_1$ is on for a time given by the upper bits. The small current $I_2 = I_1/2^{N/2}$ is on for a time given by the lower bits [@Mack82].

$$ V_{FS} - V_o = \frac{I_1}{C f_c}\left(K_1 + \frac{K_2}{2^{N/2}}\right) $$

$K_1$ and $K_2$ are the upper and the lower half of the code. The number of clock cycles is $2^{N/2}$, which is 128 for 14 bits.

![inline](../media/dct_dacramp_tikz.pdf)

<sub>Figure 136: (a) Dual-ramp DAC. (b) Calculated output for four bits and the code 14. Two ramps (red) need 3 periods, and one ramp needs 14. Redrawn from [@Mack82]</sub>

**Comments:** The ratio of the two currents must be accurate

Mack trimmed the ratio after packaging. The small current also has an error proportional to the slope, from the output capacitance of the current source. A copy of that capacitance generated a current that cancelled the error.

A constant delay in a switch gives an offset. A delay that changes with the output voltage gives distortion.

-->

---

<!--pan_skip: -->

## Dual-ramp DAC

![right fit](../media/dct_dacramp_tikz.pdf)

<sub>$2^N$ clock periods</sub>

Two currents at the same time

---

<!--pan_doc:

## Voltage-to-frequency conversion

**Problem:** The sensor is far from the converter, or the technology has no analog components

**Solution:** Control the frequency of an oscillator with the voltage, and count

A frequency can be transmitted over a long cable without loss of accuracy, and a counter is a digital circuit. Gilbert reported an integrated voltage-to-frequency converter in 1976 [@gilbert76].

The delay of an inverter depends on the supply. Watanabe used the input as the supply of a ring oscillator, and counted the number of inverter delays in a fixed time. The converter was made for sensors, and consists of digital circuits only [@Watanabe03].

![inline](../media/dct_vco_tikz.pdf)

<sub>Figure 137: A ring oscillator with the input as supply. The number of edges in a clock period is the output. The residue (red) is counted in the next sample</sub>

**Comments:** Each extra bit doubles the counting time

The oscillator runs continuously, so the count is the integral of the input over the period. The transfer function is a sinc filter with zeros at multiples of the sample rate, and no sample-and-hold is needed [@Watanabe03].

The part of the oscillator period that is not counted in one sample is counted in the next. This gives first-order noise-shaping, which is described in the next section.

-->

---

<!--pan_skip: -->

## Voltage-to-frequency conversion

![right fit](../media/dct_vco_tikz.pdf)

<sub>Only digital circuits</sub>

Count the edges of an oscillator

---

<!--pan_doc:

## Frequency delta-sigma modulation

**Problem:** The feedback DAC limits the linearity of a multi-bit sigma-delta modulator

**Solution:** Move the feedback through the quantizer, and use an oscillator as integrator

Høvin presented this at the University of Oslo in 1995 [@hovin95] and 1997 [@hovin97]. A first-order modulator integrates the difference between input and output, and quantizes

$$ y_n = q\left(\sum_{k=-\infty}^{n-1} (x_k - y_k)\right) $$

The sum of all the $y_k$ is already quantized, so it can be moved outside the quantizer

$$ \sum_{k=-\infty}^{n} y_k = q\left(\sum_{k=-\infty}^{n-1} x_k\right) $$

The difference between two samples is

$$ y_n = q\left(\sum_{k=-\infty}^{n-1} x_k\right) - q\left(\sum_{k=-\infty}^{n-2} x_k\right) $$

The expression has no approximation and no feedback. The signal is integrated and differentiated. The quantization error is only differentiated, which gives first-order noise-shaping.

![inline](../media/dct_fdsm_tikz.pdf)

<sub>Figure 138: (a) First-order sigma-delta modulator. (b) The same modulator without feedback. (c) An oscillator is an integrator (red) that does not saturate. After [@hovin97]</sub>

Without feedback the integrator is not bounded, and a circuit integrator saturates. The phase of an oscillator is the integral of its frequency

$$ \theta(t) = 2\pi \int_{-\infty}^{t} (f_c + K x(\tau)) d\tau $$

and phase is periodic, so it does not saturate. The oscillator is the integrator, and a counter that is allowed to overflow is the quantizer.

**Comments:** No feedback DAC. The nonlinearity and noise of the VCO are not suppressed

Without feedback, a nonlinear relation between voltage and frequency gives distortion, and frequency noise adds to the signal. Jitter on the sampling clock is added after the integrator, and is noise-shaped [@hovin97].

In first-order noise-shaping the SNR increases by 9 dB for each doubling of the sample rate. With a constant oscillator frequency it increases by 3 dB, since the number of edges in each period is halved, which costs 6 dB [@hovin97].

If the signal is frequency modulated, the VCO is not needed. The circuit is then an FM demodulator with digital output [@beards94] [@galton94].

Wulff analysed switched-capacitor resonators that wrap around in the same way [@wulff09].

-->

---

<!--pan_skip: -->

## Frequency delta-sigma modulation

![right fit](../media/dct_fdsm_tikz.pdf)

<sub>The feedback DAC is not linear</sub>

The oscillator is the integrator

---

<!--pan_doc:

## Two flip-flops and an XOR

**Problem:** A multi-bit counter is larger than needed when the oscillator has at most one edge per clock period

**Solution:** Count modulo two

If the ring toggles at most once per clock period, the count is zero or one. A flip-flop samples the ring, and a second flip-flop stores the previous sample. The difference modulo two is an XOR.

A ring oscillator, two flip-flops and one XOR gate are a first-order sigma-delta ADC [@hovin97].

![inline](../media/dct_dff_tikz.pdf)

<sub>Figure 139: First-order sigma-delta ADC with a ring oscillator, two flip-flops and an XOR gate. The output $D$ (red) is one each time the ring has toggled since the last clock edge. The density of ones increases with the input. After [@hovin97] and [@wismar06]</sub>

**Comments:** Operates at supply voltages below the threshold voltage

The circuit consists of logic gates only. Wismar reported operation at 0.2 V, with 0.44 $\mu$W and an SNR of 47 dB in the audio band [@wismar06].

If the ring is faster than the clock, the XOR gives the number of edges modulo two. The information is preserved if the variation is less than one edge, as for subsampling [@hovin00].

The first flip-flop samples an asynchronous signal, and can become metastable. The resulting error is noise-shaped, in the same way as the quantization error.

-->

---

<!--pan_skip: -->

## Two flip-flops and an XOR

![right fit](../media/dct_dff_tikz.pdf)

<sub>The counter is larger than needed</sub>

Count modulo two

---

<!--pan_doc:

## Multi-phase quantizer

**Problem:** The time resolution is one period of the oscillator

**Solution:** Sample all nodes in the ring

In a ring with $M$ inverters the edge moves one inverter at a time. Each node has two flip-flops and an XOR gate, and the XOR outputs are added. The resolution is then one inverter delay. Høvin called it the pointer modulator [@hovin97].

![inline](../media/dct_multiphase_tikz.pdf)

<sub>Figure 140: A multi-phase VCO quantizer. Each XOR output is one if the edge has passed that inverter since the last sample. To the right, the XOR outputs for a constant input. Red is where the edge started. After [@hovin97] and [@straayer08]</sub>

**Comments:** Twice the number of phases reduces the quantization noise by 6 dB. The VCO noise is not reduced

The active elements rotate, since the edge continues from where it stopped at the last sample. This is the same sequence as data weighted averaging. If the XOR outputs control the elements of a feedback DAC directly, the mismatch of the DAC is shaped [@straayer08].

All phases come from the same edge, and have the same phase noise [@wismar07a].

In a flash the comparator thresholds are separated by $V_{DD}/2^N$. In the ring, all nodes except one are at the supply or at ground, which reduces the probability of metastability [@straayer08].

Wisland used 1024 first-order modulators in parallel [@wisland02b].

-->

---

<!--pan_skip: -->

## Multi-phase quantizer

![right fit](../media/dct_multiphase_tikz.pdf)

<sub>One period of resolution</sub>

Sample all the phases

---

<!--pan_doc:

## VCO linearization

**Problem:** The tuning curve of the VCO is not linear

A 5 % deviation from a linear tuning curve limits the converter to about 6 bits, independent of the noise-shaping [@straayer08].

![inline](../media/dct_vcospec_tikz.pdf)

<sub>Figure 141: Modelled output spectrum of an open-loop VCO converter with 31 phases. The noise is shaped in all three. A curved tuning curve (middle) makes a second harmonic, and two rings with opposite input (bottom) cancel it</sub>

**Solution:** Use two VCOs with opposite inputs, or add feedback in the ring

Two equal rings have opposite inputs, and the outputs are subtracted. The signal adds, and even-order distortion cancels. The noise of the two rings is independent, so the SNR increases by 3 dB for twice the power [@wismar07a].

The tuning curve can also be linearized. In weak inversion the frequency is an exponential function of the control voltage. With a transistor between the supply and the ring, the supply of the ring drops when the current increases, which reduces the frequency. Wismar reported 20 dB lower distortion [@wismar06].

![inline](../media/dct_softrail_tikz.pdf)

<sub>Figure 142: Ring oscillator with a soft rail (red). The input controls the bulks (blue), and sees no DC load. Redrawn from [@wismar06], with three stages, not fifteen</sub>

**Comments:** Two VCOs cancel even-order distortion only

The input controls the bulk of the transistors. At a supply of 0.2 V the bulk diodes do not turn on, so the input can exceed the supply and go below ground [@wismar06].

The tuning curve depends on temperature, but is similar for two rings on the same chip. Taylor measured the curve with a replica in the background, and corrected the signal path in digital [@taylor10].

-->

---

<!--pan_skip: -->

## VCO linearization

![right fit](../media/dct_vcospec_tikz.pdf)

<sub>The tuning curve bends</sub>

Two oscillators, subtract

---

<!--pan_skip: -->

## Ring oscillator with a soft rail

![right fit](../media/dct_softrail_tikz.pdf)

<sub>The frequency is exponential in weak inversion</sub>

A transistor above the ring

---

<!--pan_doc:

## VCO inside a loop

**Problem:** An open-loop VCO converter has no feedback that suppresses the nonlinearity

**Solution:** Use the VCO as quantizer or integrator in a sigma-delta loop

The VCO with its counter is used as quantizer in a sigma-delta loop, as proposed by Iwata in 1999 [@iwata99]. The errors of the VCO are divided by the gain of the loop filter. The quantizer adds one order of noise-shaping.

Straayer used a second-order loop filter with one op-amp and a passive filter, and obtained third-order noise-shaping [@straayer08].

![inline](../media/dct_vcoloop_tikz.pdf)

<sub>Figure 143: The VCO in a sigma-delta loop. (a) With frequency as output the VCO must swing over the full tuning range [@straayer08]. (b) With phase as output the swing is small [@park09]</sub>

**Comments:** With frequency as output, the VCO input has full swing. With phase as output, the DAC needs separate element rotation

In (a) the output is the frequency. The VCO input covers the full tuning range, and the nonlinearity is only suppressed by the loop gain. Straayer reported 86 dB SNR and 72 dB SNDR.

In (b) the difference block is removed, and the phase is fed back. The VCO is then an integrator inside the loop, and its input swing is small. Park reported 78 dB SNDR in 20 MHz bandwidth [@park09].

-->

---

<!--pan_skip: -->

## VCO inside a loop

![right fit](../media/dct_vcoloop_tikz.pdf)

<sub>Nothing suppresses the nonlinearity</sub>

The VCO in a sigma-delta loop

---

<!--pan_doc:

## Time residue conversion

**Problem:** One VCO gives first-order noise-shaping

**Solution:** Convert the time from the clock edge to the next oscillator edge to charge, and quantize it

The quantization error of the edge counter is the time from the clock edge to the next oscillator edge. A current source charges a capacitor during this time. The charge is quantized with one comparator, with one period of the oscillator as feedback.

The two outputs are combined as in a cascaded modulator, which cancels the first quantization error [@hovin95] [@hovin97].

![inline](../media/dct_fdsm2_tikz.pdf)

<sub>Figure 144: Second-order noise-shaping from one oscillator. The time $\Delta t$ (red) is the quantization error of the counter. After [@hovin97]</sub>

**Comments:** The oscillator period is the reference, so the current and the capacitor do not have to match

One period of the oscillator is the full-scale of the quantization error.

Short pulses are limited by rise and fall times. Høvin extended both the positive and the negative current pulse by the same time, so that the extra charge cancels.

-->

---

<!--pan_skip: -->

## Time residue conversion

![right fit](../media/dct_fdsm2_tikz.pdf)

<sub>One VCO is first order</sub>

Convert the time that is left

---

<!--pan_doc:

## Vernier delay line

**Problem:** The resolution of a delay line is one gate delay

A time-to-digital converter can be made from a chain of inverters, with a flip-flop at each node that stores the position of the edge. One LSB is then one gate delay.

**Solution:** Use the difference between two delays

The start edge propagates in a slow line, and the stop edge in a fast line. The stop edge gains $t_1 - t_2$ for each stage. The flip-flops detect the stage where the stop edge passes. The difference can be smaller than a gate delay [@dudek00].

![inline](../media/dct_vernier_tikz.pdf)

<sub>Figure 145: Vernier delay line. Start runs in the slow line (red), stop in the fast line, and the flip-flops find the stage where stop catches up. After [@dudek00]</sub>

**Comments:** The length of the line increases with the time range, and mismatch accumulates

In a gated ring oscillator, a ring oscillator runs only between start and stop, and holds its phase when stopped. The residual phase is the start value for the next measurement, which gives first-order noise-shaping [@straayer09].

-->

---

<!--pan_skip: -->

## Vernier delay line

![right fit](../media/dct_vernier_tikz.pdf)

<sub>One gate delay of resolution</sub>

The difference between two delays

---

<!--pan_doc:

## Passive interpolation of delays

**Problem:** A Vernier line needs many stages, and the latency increases with the length

**Solution:** Connect resistors between the input and the output of each delay element

The edge at the output of an element is a delayed copy of the edge at the input. A tap on a resistor string between the two has a weighted average of the two voltages. If the edges overlap, the tap crosses the threshold between the two crossings.

Henzler used four resistors for each element, which gives a resolution of a quarter of a delay [@henzler08a]. The delay line was differential, so that both ends of a string have an edge in the same direction. A comparator on each tap is clocked by the stop signal.

![inline](../media/dct_delayinterp_tikz.pdf)

<sub>Figure 146: Passive interpolation in a delay line. The resistors and the interpolated edges are red. The edges in the waveform last for two delays. After [@henzler08a]</sub>

**Comments:** Monotonic, since the taps are between two edges

The edges must be at least as long as the delay of one element. If they are shorter, the first edge has ended before the second starts, and the taps stay at a constant voltage in between.

The delay variation increases with the square root of the number of elements. Henzler limited the number with a loop, where the edge passes the same elements several times and a counter counts the turns. Variation in the process was not corrected with a delay-locked loop, but in digital after a calibration [@henzler08a].

-->

---

<!--pan_skip: -->

## Passive interpolation of delays

![right fit](../media/dct_delayinterp_tikz.pdf)

<sub>A Vernier line is long</sub>

Resistors make the edges between

---

<!--pan_doc:

## Time amplifier

**Problem:** A two-step time-to-digital converter needs amplification of a time residue

**Solution:** Use the input-dependent decision time of a latch

When two edges arrive at a latch at almost the same time, the decision time increases when the time difference decreases

$$ t_{out} = \tau \left( \log V_{th} - \log \vert \alpha \Delta t_{in} \vert \right) $$

Two latches with a small delay in opposite inputs are used, and their outputs are subtracted. The sum of the two logarithms is approximately linear around zero [@lee08c].

![inline](../media/dct_timeamp_tikz.pdf)

<sub>Figure 147: A latch as time amplifier. The time it needs to decide goes to infinity when the two edges come together. After [@lee08c]</sub>

**Comments:** The gain is set by $C/g_m$, and must be calibrated

Lee used the time amplifier in a coarse-fine converter with 1.25 ps resolution. Since a time can't be stored, all possible residues were amplified in parallel, and the correct one selected afterwards. The gain was measured in each conversion with the coarse step as reference.

Yang converted the residue between voltage and time, and doubled it by running the same slope twice [@Yang05].

-->

---

<!--pan_skip: -->

## Time amplifier

![right fit](../media/dct_timeamp_tikz.pdf)

<sub>A small time difference</sub>

A latch near balance is slow

---

<!--pan_doc:

## Asynchronous sigma-delta

**Problem:** Clocked quantization adds quantization noise

**Solution:** Replace the clocked comparator with a comparator with hysteresis

A first-order modulator with hysteresis instead of a clock oscillates. With zero input the output is a square wave with 50 % duty cycle. An input changes the two slopes, and the average of the square wave is equal to the input [@ouzounov06].

The output is a continuous-time signal with two levels, without quantization noise.

![inline](../media/dct_asdm_tikz.pdf)

<sub>Figure 148: Asynchronous sigma-delta modulator. The hysteresis (red) replaces the clock. The integrator runs between the two thresholds, and the input changes the duty cycle</sub>

**Comments:** The output is not sampled. Conversion to bits needs a time-to-digital converter

The information is in the duty cycle. A time-to-digital converter that measures it adds quantization noise.

The oscillation frequency depends on the input, and is highest for zero input. For large inputs the frequency decreases towards the signal band.

-->

---

<!--pan_skip: -->

## Asynchronous sigma-delta

![right fit](../media/dct_asdm_tikz.pdf)

<sub>The clock adds quantization noise</sub>

Hysteresis instead of a clock

---

<!--pan_doc:

## Level-crossing conversion

**Problem:** A clocked converter uses power when the input is constant, and sampling folds noise into the band

**Solution:** Generate an event when the input crosses a level

Two comparators have thresholds one LSB above and one LSB below the last level. When the input crosses one of them, an event is generated, and both thresholds are moved. The time of the event is a part of the information [@schell08].

![inline](../media/dct_levelcross_tikz.pdf)

<sub>Figure 149: Level-crossing conversion. An event (red) is generated each time the input crosses a level</sub>

**Comments:** There is no sampling, and therefore no aliasing. The time of each event must be preserved

The converter has quantization error. Without sampling, the harmonics are not folded, and a part of them are outside the band [@schell08]. Patil added shaping of the error [@patil16].

A clocked digital circuit after the converter would remove the timing information. Schell implemented a digital filter with delay lines instead of a clock.

-->

---

<!--pan_skip: -->

## Level-crossing conversion

![right fit](../media/dct_levelcross_tikz.pdf)

<sub>Power without activity</sub>

Sample when a level is crossed

---

#[fit] Conversion rate

<!--pan_doc:

The techniques in this section increase the conversion rate for a given amplifier or comparator.

-->

---

<!--pan_doc:

## Double sampling

**Problem:** Half of the clock period is used for sampling

**Solution:** Use two sets of capacitors in alternating phases

While one set of capacitors samples, the other is connected to the amplifier. The sample rate is doubled with the same amplifier.

![inline](../media/dct_dblsamp_tikz.pdf)

<sub>Figure 150: Top: an integrator with two sampling capacitors in opposite phases. Bottom: the output for a constant input. The dashed line is with one capacitor. The second set of capacitor and switches is red. Redrawn from [@Burmas96]</sub>

**Comments:** Mismatch between the two sets folds noise from $f_s/2$ to the signal band

The mismatch alternates between samples, which is a modulation with $f_s/2$. In a sigma-delta modulator the quantization noise is highest at $f_s/2$.

Burmas used a switching scheme where the mismatch is an additive error instead of a multiplicative one. The error is then a tone at $f_s/2$, which is removed by the digital filter [@Burmas96].

-->

---

<!--pan_skip: -->

## Double sampling

![right fit](../media/dct_dblsamp_tikz.pdf)

<sub>Half the period only samples</sub>

Two sets of capacitors

---

<!--pan_doc:

## Fully floating sampling capacitor

**Problem:** Mismatch between the two capacitors in a double sampled integrator modulates the signal with $f_s/2$

The output of the feedback DAC has high quantization noise around $f_s/2$, and the modulation moves it to the signal band.

**Solution:** Swap the two capacitors between the positive and the negative side, so that both are used in each phase

In a differential integrator, one capacitor is between $-V_{in}$ and one amplifier input, and the other between $+V_{in}$ and the other amplifier input. In the next phase both ends of both capacitors are swapped [@Senderowicz97]. The differential charge is

$$ Q = 2 V_{in} (1 + z^{-1}) C_s $$

in both phases, where $C_s$ is the mean of the two capacitors. The mismatch gives a common-mode charge.

![inline](../media/dct_floatcap_tikz.pdf)

<sub>Figure 151: The integrator in the two clock phases. Both capacitors transfer charge in both phases. Redrawn from [@Senderowicz97]</sub>

**Comments:** The inputs of the amplifier have no DC path that sets the common-mode voltage

Senderowicz used the floating capacitors for the feedback, which has the noise at $f_s/2$. The input used normal double sampling, which also sets the common-mode voltage at the amplifier. The input can be filtered to have little energy at $f_s/2$.

De Maeyer used the circuit in an extended counting converter, where mismatch in the feedback path would give nonlinearity [@DeMaeyer04]. Kim combined it with switched-RC sampling at 0.9 V [@kim08].

-->

---

<!--pan_skip: -->

## Fully floating sampling capacitor

![right fit](../media/dct_floatcap_tikz.pdf)

<sub>Mismatch folds noise from $f_s/2$</sub>

Use both capacitors in both phases

---

<!--pan_doc:

## Noise transfer function zero at half the sample rate

**Problem:** Quantization noise at $f_s/2$ is folded to the signal band by capacitor mismatch

With $\delta = (C_1 - C_2)/(C_1 + C_2)$ and the quantization noise $Q$, the folded noise in a double sampled modulator is

$$ N_{fold}(z) \approx \delta\, Q(-z)\, NTF(-z) $$

In the signal band this is the noise transfer function around $f_s/2$, which is not small in a conventional modulator [@Rombouts03].

**Solution:** Place a zero of the noise transfer function at $f_s/2$

The folded noise then has a zero at DC. Rombouts used

$$ NTF = \frac{(z^2-1)(z-1)^{n-1}}{P(z)} $$

One of the integrators is replaced by a circuit with the transfer function $z^{-1}/(1-z^{-2})$. It has one amplifier and two feedback capacitors, which are used in alternate phases.

![inline](../media/dct_ntfzero_tikz.pdf)

<sub>Figure 152: Shaped quantization noise (black) and folded noise for $\delta = 0.005$ (red), without (top) and with (bottom) a zero at half the sample rate. The signal band for an oversampling ratio of 32 is shaded</sub>

**Comments:** The order of the loop is one higher than the order of the noise-shaping in the signal band

In simulations with the same mismatch, the dynamic range was 98 dB with the zero at $f_s/2$, and 77 dB for a conventional fourth-order modulator [@Rombouts03].

The new circuit has switches in the feedback of the amplifier. It was placed late in the loop filter, where the gain of the first integrators reduces the errors.

A multibit quantizer also reduces the folded noise, since there is less quantization noise at $f_s/2$.

-->

---

<!--pan_skip: -->

## Noise transfer function zero at half the sample rate

![right fit](../media/dct_ntfzero_tikz.pdf)

<sub>Noise at $f_s/2$ is folded</sub>

Put a zero there

---

<!--pan_doc:

## Self-timing

**Problem:** A synchronous SAR uses the same time for each bit, and needs a clock at N times the sample rate

The settling time of the DAC is longest for the MSB. The decision time of the comparator increases when the input is small. The period of a synchronous clock must cover the worst case in all cycles.

**Solution:** Start the next cycle when the comparator has made its decision

A latch has two outputs that are both low in reset. When one of them goes high, the decision is made, and this signal starts the next cycle. No fast clock is needed [@Chen06].

![inline](../media/dct_selftimed_tikz.pdf)

<sub>Figure 153: Clocked SAR (top) and self-timed SAR (bottom) for the same four decisions. A small comparator input gives a slow decision (red), and only that cycle gets longer</sub>

**Comments:** The DAC settling must be included in the delay. Metastability must be handled

The comparator input is close to zero in one or two of the cycles in a search. The average cycle is therefore shorter than the worst case.

The DAC settling is not detected by the comparator. Wulff derived the delay of each cycle from the bottom plates of the capacitor for that bit. The delay is longer for a larger capacitor, and follows process and supply [@wulff17].

If the comparator does not decide, the loop stops. A timeout can be used to end the conversion.

-->

---

<!--pan_skip: -->

## Self-timing

![right fit](../media/dct_selftimed_tikz.pdf)

<sub>Every bit waits for the slowest</sub>

The decision starts the next cycle

---

<!--pan_doc:

## Clock-less pipeline

**Problem:** A radiation detector gives a pulse at an unknown time, and a clock would add substrate noise to the front end

The sensor circuit detects the event, holds the peak value, and gives a trigger signal. The converter only has to convert this one value [@picolli08].

**Solution:** Let the signal go through the pipeline stages as through combinational logic

The input is held constant during the conversion. Each stage has comparators, a DAC and a gain of two, all in continuous time. When the first stage has settled, its residue is the input of the second, and so on. The gain is set by resistors.

The start signal goes through an RC circuit with a delay that matches the pipeline. The delayed signal stores the bits in a register [@picolli08].

![inline](../media/dct_asyncpipe_tikz.pdf)

<sub>Figure 154: Top: a pipeline without clock. The start signal is delayed, and then stores the bits in a register (red). Bottom: calculated residues. The stages settle one after the other. Redrawn from [@picolli08]</sub>

**Comments:** One conversion at a time. The comparators need hysteresis

A clocked comparator keeps its decision. A comparator without a clock can change its output due to noise, and all stages after it then change. Hysteresis of 100 mV prevents this. The hysteresis is an offset, and the redundancy in the 1.5-bit stages corrects it.

The stages settle one after the other, and all amplifiers must hold their residue until the conversion is finished. The conversion took 2.5 $\mu$s for ten bits in a 0.35 $\mu$m process [@picolli08].

-->

---

<!--pan_skip: -->

## Clock-less pipeline

![right fit](../media/dct_asyncpipe_tikz.pdf)

<sub>The pulse arrives at any time</sub>

The signal ripples through the stages

---

<!--pan_doc:

## Interleaving

**Problem:** The sample rate of a single converter is limited

**Solution:** Use several converters in parallel, with shifted clocks

Poulton used four converters at 250 MS/s to make a converter at 1 GS/s [@Poulton87]. With $M$ channels, each channel has $M$ times longer to convert.

![inline](../media/dct_interleave_tikz.pdf)

<sub>Figure 155: Time-interleaved ADC with four channels, and the errors that make the channels different (red)</sub>

**Comments:** Mismatch in offset, gain and timing gives tones

The channels have different offset, gain and sampling instant. The error pattern repeats every $M$ samples, which gives tones. Offset gives tones at multiples of $f_s/M$. Gain and timing errors give copies of the input around the same frequencies.

Offset and gain errors are independent of the input frequency. The error from timing skew is the slope of the input times the skew,

$$ \Delta V = \frac{dV_{in}}{dt} \Delta t $$

so it increases with the input frequency.

Poulton used one sampler in front of all the channels, which must then run at the full rate. Jamal measured the skew in the background and corrected it in digital [@Jamal02].

Louwsma [@louwsma08] and Kull [@kull14] interleaved SAR converters. Kull reported 90 GS/s with 64 channels.

Ginsburg used redundant channels, and selected the ones to use after measurement [@ginsburg08].

-->

---

<!--pan_skip: -->

## Interleaving

![right fit](../media/dct_interleave_tikz.pdf)

<sub>One converter is too slow</sub>

Several, with shifted clocks

---

<!--pan_doc:

## One sampling switch for all channels

**Problem:** Timing skew between the sampling switches of interleaved channels gives tones

A sample-and-hold in front of the channels removes the skew, but it is loaded by several channels at the same time. With $N$ channels and a duty cycle of one half, the load is at least $N/2$ channels [@gupta06a].

**Solution:** Use one switch at the full rate, and connect only one channel at a time

The first switch opens at the end of each period, and determines the sampling instant for all the channels. The switch of the channel opens a short time later, when the first switch is off and the voltage is constant. Skew between the channel clocks does not change the sample.

The channel clocks are high for less than one sampling period. Only one channel loads the first switch, independent of the number of channels [@gupta06] [@gupta06a].

![inline](../media/dct_frontswitch_tikz.pdf)

<sub>Figure 156: Interleaved channels with one common sampling switch (red). The channel switches open while the common switch is off. Redrawn from [@gupta06a]</sub>

**Comments:** The charge injection of the first switch depends on the signal

The switch on the signal side opens first, which is opposite to [bottom plate sampling](#bottom-plate-sampling). Gupta bootstrapped the first switch to reduce the distortion.

The first switch and the capacitor must settle in a part of one sampling period. Offset and gain differences between the channels are not removed.

-->

---

<!--pan_skip: -->

## One sampling switch for all channels

![right fit](../media/dct_frontswitch_tikz.pdf)

<sub>Skew between the channels</sub>

One switch takes every sample

---

<!--pan_doc:

## Clock edge reassignment

**Problem:** A clock divider gives timing skew between interleaved channels

Two channels need two clocks with half a period between them. If they are generated with a frequency divider, mismatch in the divider moves the edges. An 8-bit converter with an input at 75 MHz tolerates a skew of about 12 ps [@Wang00].

**Solution:** Send edges of one master clock to the channels in turn

The master clock has the full sampling frequency. All samples are taken by the same type of edge, so the duty cycle does not matter. Two switches route the edges, one to each channel, and are controlled by $V_{odd}$ and $V_{even}$. The switch is turned on before the edge arrives, so the timing of the control signals is not critical [@Wang00].

![inline](../media/dct_clockedge_tikz.pdf)

<sub>Figure 157: Clock edge reassignment. Each falling edge of the master clock (red) takes a sample, and the control signals select the channel. Redrawn from [@Wang00]</sub>

**Comments:** Mismatch in the two routing switches and in the sampling switches remains

Wang estimated a skew below 10 ps with 20 % mismatch between the switches.

The control signals must have a margin to the edge of the master clock. Lee generated both from the same external clock, and used a phase detector and a delay cell to align them [@Lee06].

-->

---

<!--pan_skip: -->

## Clock edge reassignment

![right fit](../media/dct_clockedge_tikz.pdf)

<sub>Skew from the clock divider</sub>

One clock, edges in turn

---

<!--pan_doc:

## Random chopping of the channel offset

**Problem:** The offset of a channel can't be separated from a DC input

The offset can be found from the average output of the channel. A DC input, or an input at a multiple of the channel sampling frequency, has the same average as an offset. A calibration that removes the average then also removes these inputs.

**Solution:** Multiply the input of each channel with a random sequence of $\pm 1$

The input is multiplied by the sequence in the sampling circuit of the channel, and becomes noise with zero mean. The offset is added after the multiplication, and is not changed.

A digital accumulator finds the average of the channel output, which is now the offset, and subtracts it. The code is then multiplied by the same sequence. The input is multiplied twice, and is restored [@Jamal02].

![inline](../media/dct_chanchop_tikz.pdf)

<sub>Figure 158: Top: one channel with a random sequence $C$ (red) at the input and at the output. Bottom: simulated output of the accumulator for a DC input. Without the sequence, the DC input is included in the offset. Redrawn from [@Jamal02]</sub>

**Comments:** Corrects offset. Gain and timing need other methods

The step size of the accumulator sets both the time to find the offset and the variation after it is found.

Each channel is corrected independently, so the same sequence can be used for all channels.

Lee used the switches that divide the signal between the two channels as choppers as well [@lee07a].

-->

---

<!--pan_skip: -->

## Random chopping of the channel offset

![right fit](../media/dct_chanchop_tikz.pdf)

<sub>Offset looks like a DC input</sub>

Random signs before the channel

---

<!--pan_doc:

## Parallel modulators with Hadamard modulation

**Problem:** A sigma-delta modulator needs oversampling, which limits the bandwidth

If the same signal is converted by several modulators in parallel, the resolution increases by half a bit for each doubling of the number of modulators.

**Solution:** Multiply the input of each modulator by a sequence of 1 and -1, and multiply the filtered output by the same sequence

The sequences are the rows of a Hadamard matrix

$$ H = \begin{bmatrix} 1 & 1 \\ 1 & -1 \end{bmatrix} $$

The output of each modulator is lowpass filtered, multiplied by the same sequence with a delay, and added [@King98].

In the sum the signal passes through the center tap of the filter only, and is delayed. The quantization noise did not pass the first multiplication, and is filtered. The bandwidth of the filter can be lower than the bandwidth of the signal.

![inline](../media/dct_hadamard_tikz.pdf)

<sub>Figure 159: Two parallel modulators. The multipliers (red) separate the signal from the quantization noise. Redrawn from [@King98]</sub>

**Comments:** Offset in each channel gives tones at multiples of $f_s/M$

For modulators of order $L$, a doubling of the number of channels $M$ increases the resolution by about $L$ bits. No oversampling is needed.

The offset of each modulator passes the lowpass filter, and the second multiplication moves it to other frequencies. It can be measured at the modulator output, and subtracted in digital.

-->

---

<!--pan_skip: -->

## Parallel modulators with Hadamard modulation

![right fit](../media/dct_hadamard_tikz.pdf)

<sub>Oversampling limits the bandwidth</sub>

Multiply by $\pm$1, in and out

---

<!--pan_doc:

## Interleaved modulator with one set of integrators

**Problem:** The second quantizer in an interleaved sigma-delta modulator needs the result of the first in the same clock period

A sigma-delta modulator has memory. With two channels, sample $n+1$ depends on the output for sample $n$, which goes through a DAC and an adder with no clock delay. The integrators in the two channels also have different offset.

**Solution:** Use one set of integrators and two quantizers, and move the missing term

Caldwell started from a loop with two parallel paths, and reduced it to one integrator for each order [@Cadwell06]. The two quantizers run at half the effective sample rate. The first makes its decision, and its DAC adds the result at the input of the second, which is clocked a short time later.

Lee removed the term from the analog circuit. The second quantizer converts the output of the first integrator, which does not include the output of the first quantizer. That output is then subtracted in digital [@lee07].

![inline](../media/dct_tisd_tikz.pdf)

<sub>Figure 160: The second quantizer needs the output of the first (red). Top: added in analog [@Cadwell06]. Bottom: subtracted in digital [@lee07].</sub>

**Comments:** The path between the two quantizers must be fast, or the second quantizer needs more levels

In [@Cadwell06] a decision, a DAC and an addition were done in 1.25 ns at a clock frequency of 200 MHz. The feedback paths had to match to 0.5 % for 10 bits.

One path of integrators avoids the offset between two paths. The effective sample rate was twice the clock frequency in both circuits.

-->

---

<!--pan_skip: -->

## Interleaved modulator with one set of integrators

![right fit](../media/dct_tisd_tikz.pdf)

<sub>The second channel waits for the first</sub>

One set of integrators, two quantizers

---

<!--pan_doc:

## Look-ahead decision

**Problem:** The comparators in a pipeline stage use a part of the settling time of the amplifier

The comparators can't decide before the stage has sampled. The amplifier can't start before the decision is ready, because the decision selects the DAC voltage. The amplifier has one half of the clock period, minus the decision time. The decision time depends on the input, so the settling time does too.

**Solution:** Make the decision one phase earlier, in the stage in front

The decision for a stage is made from the signal in the stage in front, while the residue of that stage settles. It is ready when the amplifier starts [@Hsin-Shu01].

Stroeble selected the comparator levels from the previous decision [@stroeble04]. Varzaghani made two comparisons, with levels given by the inverse of the residue curve, and selected one with a multiplexer [@Varzaghani09].

![inline](../media/dct_lookahead_tikz.pdf)

<sub>Figure 161: Timing of one pipeline stage. With look-ahead the decision (red) is made during the sampling phase, and the amplifier (blue) can use the full phase. Redrawn from [@Hsin-Shu01]</sub>

**Comments:** The comparators need one more bit of resolution

The comparators see the signal of the stage in front, before the gain. Chen avoided the extra bit in a pipeline with [error averaging](#error-averaging), where the decision uses the first of the two residue values [@Hsin-Shu01].

-->

---

<!--pan_skip: -->

## Look-ahead decision

![right fit](../media/dct_lookahead_tikz.pdf)

<sub>Decisions take settling time</sub>

Decide one phase earlier

---

<!--pan_doc:

## Pipelined oversampling

**Problem:** A sigma-delta modulator needs a clock that is much faster than the output rate

The modulator does $N$ cycles for each output. The output rate is the clock rate divided by $N$.

**Solution:** Unroll the modulator into a pipeline with one stage per cycle

The input is sampled at the output rate, and the sample is held constant for all $N$ cycles. Each cycle has its own integrators, quantizer and DAC. The state of the integrators goes to the next stage, together with the sample. The decimation filter is also a pipeline.

Each stage works on a new sample in each clock cycle, and the converter gives one output per clock cycle [@Paul99].

![inline](../media/dct_spaceos_tikz.pdf)

<sub>Figure 162: (a) A modulator (SD) and a decimator (DEC) that do $N$ cycles per output. (b) The same cycles in a pipeline. The state from cycle to cycle is red. Redrawn from [@Paul99]</sub>

**Comments:** The hardware increases by a factor of $N$

The input is sampled at the output rate, so an anti-aliasing filter for that rate is needed. The integrators start from zero for each sample.

Each DAC is a different circuit, so a 1-bit DAC is not inherently linear. With many stages the mismatch is averaged. Time-interleaved converters also have parallel hardware, but there each sample goes through a different path. In the pipeline all samples use the same path, and no matching between channels is needed.

Paul used CCDs for the analog delay and addition, twelve stages, and a 5-bit quantizer [@Paul99].

-->

---

<!--pan_skip: -->

## Pipelined oversampling

![right fit](../media/dct_spaceos_tikz.pdf)

<sub>Many cycles for one output</sub>

One stage for each cycle

---

<!--pan_doc:

## Optically triggered sampling

**Problem:** Clock jitter and switch bandwidth limit the sampling of signals at tens of GHz

An error $\Delta t$ in the sampling instant gives a voltage error proportional to the slope of the signal. For four effective bits at 40 GHz the jitter must be less than 0.2 ps. Nathawad gives 0.5 to 2 ps as typical for electronic converters [@Nathawad03].

**Solution:** Use a switch that is turned on by a laser pulse

The switch is a photoconductor in GaAs. A laser pulse with a width of 150 fs generates electrons and holes, and the switch conducts. The material has many traps, and the carriers are gone within a few picoseconds. The jitter of the laser is tens of femtoseconds.

The switch has a capacitance $C_F$ of 10 fF across it, and the hold capacitor is only 30 fF. The input feeds through when the switch is open. A second switch without light has the same feedthrough, and the converter subtracts the two voltages [@Nathawad03].

![inline](../media/dct_optsamp_tikz.pdf)

<sub>Figure 163: Sampling with a laser pulse (red). The lower switch cancels the feedthrough through $C_F$. Redrawn from [@Nathawad03]</sub>

**Comments:** Needs a laser, and a GaAs switch bonded to the CMOS chip

The mismatch between the two switches limits the cancellation, and the residual feedthrough was typically less than 2 %. The authors expect a limit of 6 to 8 bits.

The converter behind the switch can be slower. With time-interleaving, the delays are set by the path length of the light, where 1 ps corresponds to 300 $\mu$m [@Nathawad03].

-->

---

<!--pan_skip: -->

## Optically triggered sampling

![right fit](../media/dct_optsamp_tikz.pdf)

<sub>Clock jitter at 40 GHz</sub>

A laser closes the switch

---

#[fit] Input and reference loading

<!--pan_doc:

A switched-capacitor converter draws a charge from the input and the reference in each clock period. A comparator injects charge back on its input when it decides.

-->

---

<!--pan_doc:

## Rough and fine charging

**Problem:** The reference must be both accurate and fast

**Solution:** Charge the capacitor from the supply first, and from the reference at the end

In the rough phase the capacitor is connected to the supply, which has a low impedance and lower accuracy. In the fine phase it is connected to the reference, which only has to supply the remaining charge [@YuQing03].

![inline](../media/dct_roughfine_tikz.pdf)

<sub>Figure 164: Rough and fine charging. The capacitor is charged from the supply (red) in the rough phase, and from the reference in the fine phase</sub>

**Comments:** The residual charge from the reference depends on the accuracy of the rough phase

If the rough phase settles to within 5 %, the charge from the reference is reduced by a factor of 20. Yang used a capacitor outside the chip as reference, without a buffer.

The same method can be used at the signal input, with a buffer in the rough phase and the signal in the fine phase.

-->

---

<!--pan_skip: -->

## Rough and fine charging

![right fit](../media/dct_roughfine_tikz.pdf)

<sub>The reference must be fast</sub>

The supply first, the reference last

---

<!--pan_doc:

## Kickback cancellation

**Problem:** The decision of the comparator injects charge on its input

When the latch decides, the transients couple back through the gate-drain capacitance of the input pair. In a flash, comparators that share a resistor ladder disturb each other.

**Solution:** Add capacitors from each input to the opposite output of the input pair

![inline](../media/dct_kickback_tikz.pdf)

<sub>Figure 165: Kickback cancellation. The red capacitors connect each input to the opposite drain, which has the opposite transient</sub>

**Comments:** Cancels the differential part only

The drains of a differential pair move in opposite directions. A capacitor with the same size as $C_{gd}$ from each input to the opposite drain cancels the charge [@Lin02]. The capacitors are MOS transistors, so they track $C_{gd}$ over process. The method is also called neutralization.

The common mode transient of the drains is not cancelled. It can be reduced with a preamplifier or a cascode.

-->

---

<!--pan_skip: -->

## Kickback cancellation

![right fit](../media/dct_kickback_tikz.pdf)

<sub>The latch disturbs the input</sub>

Cross-coupled capacitors

---

<!--pan_doc:

## Threshold inside the comparator

**Problem:** The reference ladder in a flash draws a static current, and the input couples to it

The input is coupled to the ladder through the gate-source capacitance of the differential pairs, so the ladder resistance must be low [@Tsukamoto98].

**Solution:** Make the threshold with unequal transistors in the input pair

Van der Plas used no ladder, no preamplifier and no track-and-hold in a 4-bit flash [@vanderplas06]. The two input transistors in comparator $i$ have different widths. The threshold is

$$ V_i \approx i \frac{\Delta W}{W} \frac{V_{GS} - V_T}{2} $$

Capacitor arrays on the internal nodes are set by a calibration code. An unequal load moves the threshold in small steps, and corrects the mismatch.

![inline](../media/dct_vthcomp_tikz.pdf)

<sub>Figure 166: Clocked comparator with a threshold set by the widths of the input pair (red). Redrawn from [@vanderplas06]</sub>

**Comments:** The threshold depends on supply, temperature and common mode, and must be calibrated

The shift increases with the overdrive of the input pair [@VanDerPlas08].

Daly used minimum-size transistors in series and in parallel to set the thresholds. The converter had no bias current, and worked down to a supply of 0.2 V. It had more comparators than levels, and the ones to use were selected after a measurement [@daly08].

Silburt placed an array of transistors in one well with a voltage gradient along it. The body effect then gives each transistor a different threshold voltage [@Silburt84].

-->

---

<!--pan_skip: -->

## Threshold inside the comparator

![right fit](../media/dct_vthcomp_tikz.pdf)

<sub>The ladder draws current</sub>

Unequal input transistors

---

<!--pan_doc:

## Distributed track-and-hold

**Problem:** A single sample-and-hold must have the linearity of the full converter

In a flash without a sample-and-hold, each comparator samples the input. If the clock arrives $\Delta t$ late at one of them, the error is the slope of the input times $\Delta t$. Peetz analysed this for an 8-bit converter at 250 MS/s [@Peetz86].

**Solution:** Use one track-and-hold after each input amplifier

Venes used 17 track-and-holds after the first amplifiers in a folding converter [@Venes96]. Each of them only has to be linear close to its own reference level.

![inline](../media/dct_distth_tikz.pdf)

<sub>Figure 167: Top: one track-and-hold after each amplifier. Bottom: the output of the amplifiers. Each track-and-hold must be linear only in the red part. Redrawn from [@Venes96]</sub>

**Comments:** Timing skew between the track-and-holds adds an error

The signal is amplified before it is sampled, which reduces the input-referred offset of the track-and-hold. The input is loaded by amplifiers, not by sampling switches.

-->

---

<!--pan_skip: -->

## Distributed track-and-hold

![right fit](../media/dct_distth_tikz.pdf)

<sub>One track-and-hold needs full linearity</sub>

One after each amplifier

---

<!--pan_doc:

## Predistorted references

**Problem:** A track-and-hold without feedback distorts the signal

At high speed the track-and-hold in front of a flash is an open-loop circuit. The distortion limits the signal swing. A smaller swing gives a smaller LSB, and the comparators must have a lower offset [@srinivas06].

**Solution:** Send the references through a copy of the track-and-hold

If the input and the reference pass through the same characteristic, the comparator switches when they are equal, also if the characteristic is not linear [@srinivas06].

One copy is sufficient. The references are sent through it one at a time, and are stored on the capacitors in the comparators during auto-zero.

![inline](../media/dct_refdist_tikz.pdf)

<sub>Figure 168: References through a copy of the track-and-hold (red), and the characteristic with the seven levels of a 3-bit flash. With an undistorted reference of 5 LSB (gray) the comparator switches at 5.7 LSB. Inspired by [@srinivas06]</sub>

**Comments:** Corrects the static distortion only

The copy also corrects the gain error of the track-and-hold.

The references do not change during a round of auto-zero. The distortion that depends on the input frequency is not corrected. In simulations by Srinivas the SNDR still decreased with frequency, but was higher than with undistorted references.

One comparator is connected to the ladder at a time, so the ladder can have a high resistance.

-->

---

<!--pan_skip: -->

## Predistorted references

![right fit](../media/dct_refdist_tikz.pdf)

<sub>The track-and-hold distorts</sub>

Distort the references too

---

<!--pan_doc:

## Shared input and reference capacitor

**Problem:** Separate capacitors for the input and the feedback DAC both add $kT/C$ noise

**Solution:** Sample the input on the capacitor, and connect the same capacitor to the reference in the next phase

In the first phase the input is sampled. In the second phase the input side of the capacitor is connected to the positive or the negative reference, depending on the feedback bit. The charge to the integrator is proportional to $V_{in} \mp V_{ref}$. The noise is 3 dB lower than with two capacitors [@Maulik00].

For a multibit DAC the capacitor is divided in unit capacitors, which each go to one of the references. Geerts used 16 units. The DAC added no capacitive load to the integrator [@Geerts00].

![inline](../media/dct_sharedcap_tikz.pdf)

<sub>Figure 169: Top: the capacitor $C$ (red) samples the input in $\phi_1$, and is connected to the reference in $\phi_2$. Bottom: calculated voltage $V_A$. The charge to the integrator is proportional to the red step. Redrawn from [@Maulik00]</sub>

**Comments:** The current from the reference depends on the signal

The capacitor holds the input voltage when it is connected to the reference. The current from the reference has a part that is proportional to the square of the signal. With a finite reference impedance this gives third-harmonic distortion. Maulik used a buffer with low output impedance and an external capacitor [@Maulik00].

Fujimori used a shared capacitor for the local feedback of a second integrator, and connected a dummy capacitor to the reference to make the load equal. The input and the feedback then have the same gain, with no mismatch [@Fujimori97].

-->

---

<!--pan_skip: -->

## Shared input and reference capacitor

![right fit](../media/dct_sharedcap_tikz.pdf)

<sub>Two capacitors, twice the $kT/C$</sub>

One capacitor for both

---

#[fit] Dynamic range

<!--pan_doc:

A 100 dB dynamic range corresponds to about 16.3 bits in a uniform converter. The techniques in this section extend the dynamic range without the same increase in resolution.

-->

---

<!--pan_doc:

## Floating-point conversion

**Problem:** The required dynamic range is larger than the required SNR

**Solution:** Amplify small signals before the conversion, and store the gain as an exponent

The sample is amplified by 1, 2, 4, 8, 16 or 32, depending on its level, and converted with ten bits. The gain is the exponent, and the ten bits are the mantissa. Thompson reported a converter with 15 bits of range [@Thompson01].

![inline](../media/dct_float_tikz.pdf)

<sub>Figure 170: Signal to quantization noise for a floating point converter (red), compared to uniform converters with 10 and 15 bits</sub>

**Comments:** Gain and offset errors between the ranges give steps in the transfer function

For small signals the quantization noise is the same as for a 15-bit converter. For large signals the SQNR is about 62 dB. According to [@Thompson01], floating-point converters have been used for transients that can't be repeated, such as explosions and earthquakes.

Zimmerman used a similar method for a particle detector [@Zimmerman04]. The input current is divided in weighted fractions that are integrated in parallel. The largest fraction that is within range is selected afterwards, so the range does not have to be known in advance.

-->

---

<!--pan_skip: -->

## Floating-point conversion

![right fit](../media/dct_float_tikz.pdf)

<sub>More range than resolution</sub>

Gain first, stored as exponent

---

<!--pan_doc:

## Variable full-scale

**Problem:** An amplifier with variable gain in front of the converter uses power

In an earlier receiver described in [@Scheier02], the amplifier and the anti-alias filter in front of the converter used as much power as the converter.

**Solution:** Change the reference of the feedback DAC

The input range of a sigma-delta modulator is set by the feedback. If the reference is divided by $N$, the output of a second-order modulator is

$$ Y = N z^{-2} X + (1-z^{-1})^2 E $$

The signal is amplified by $N$, and the quantization noise is not. Kim used an R-2R ladder to divide the reference in a modem [@Daejeong95].

Schreier reduced the current in the feedback DAC, and increased the gain after the first resonator by the same factor. The rest of the loop had the same signal levels for all settings [@Scheier02].

![inline](../media/dct_varfs_tikz.pdf)

<sub>Figure 171: Top: a second-order modulator with a divider (red) for the reference of the DAC. Bottom: calculated signal-to-noise ratio, with electrical noise that does not change with $N$. Redrawn from [@Daejeong95]</sub>

**Comments:** Noise from the first stage is not reduced with the full-scale

With $N$ of 8, or 18 dB, the signal-to-noise ratio increased by 13 dB. The difference was electrical noise, which does not scale with the reference [@Daejeong95].

The absolute noise from the feedback DAC is lower when the DAC current is lower. In a later converter 12 dB lower full-scale gave 5.5 dB lower noise, with the same power [@schreier06].

-->

---

<!--pan_skip: -->

## Variable full-scale

![right fit](../media/dct_varfs_tikz.pdf)

<sub>The gain stage uses power</sub>

Change the reference instead

---

<!--pan_doc:

## Logarithmic conversion

**Problem:** Some applications need a constant relative resolution over a large range

**Solution:** Use the logarithmic relation between voltage and current in a diode

$$ V_D = \frac{kT}{q} \ln \frac{I_{in}}{I_{ref}} $$

![inline](../media/dct_log_tikz.pdf)

<sub>Figure 172: Logarithmic front-end of a dual slope converter. The diode (red) takes the logarithm. In phase 1 the reference is stored, and in phase 2 the input is compared to it</sub>

**Comments:** The temperature dependence must be cancelled

The diode voltage depends on temperature. Sit cancelled the dependence with three ratios [@Ji-Jon04]:

- The saturation current cancels when the diode voltage for a reference current is subtracted
- The remaining $kT/q$ is divided by the linear range of a transconductor in weak inversion, which is also proportional to $kT/q$
- The bias current of the transconductor cancels in the [dual slope](#slopes), since it is used in both slopes

The converter was made for cochlear implants, with 60 dB of range, 8 bits and 3 $\mu$W.

-->

---

<!--pan_skip: -->

## Logarithmic conversion

![right fit](../media/dct_log_tikz.pdf)

<sub>Constant relative resolution</sub>

The diode takes the logarithm

---

<!--pan_doc:

## Filter inside the loop

**Problem:** An interferer outside the channel can be larger than the wanted signal

Without filtering, the full-scale of the converter must include the interferer.

**Solution:** Add a lowpass filter in the forward path, and a compensating highpass filter in the feedback

Philips placed a lowpass filter in front of the loop filter of a sigma-delta modulator [@Phillips04]. The lowpass filter alone would reduce the stability. The part of the feedback signal that is removed by the lowpass filter is added back through a highpass filter.

![inline](../media/dct_filterloop_tikz.pdf)

<sub>Figure 173: A sigma-delta modulator with a channel filter. The feedback goes through both filters (red), and they add up to one. The input only goes through the lowpass</sub>

**Comments:** The two filters must match, so that their sum is one

$$ \frac{\omega_0}{s + \omega_0} + \frac{s}{s + \omega_0} = 1 $$

The noise-shaping and the stability are the same as without the filters. The input only passes the lowpass filter, so interferers are attenuated before the integrators, and the full-scale can be set by the wanted signal.

-->

---

<!--pan_skip: -->

## Filter inside the loop

![right fit](../media/dct_filterloop_tikz.pdf)

<sub>An interferer larger than the signal</sub>

Two filters that add to one

---

#[fit] Noise from digital circuits

<!--pan_doc:

A converter on the same chip as digital circuits shares the substrate, the package and often the supply with them. Each time a digital circuit switches, a part of the disturbance reaches the analog nodes.

The techniques in this section move the digital activity away from the sampling instants, cancel the supply noise, or reduce the size of the error it gives.

-->

---

<!--pan_doc:

## Quiet zones for sampling

**Problem:** Digital switching noise couples through the substrate, and is sampled with the signal

In a highly doped substrate with low resistivity, the coupling of switching noise does not depend on the distance. Mayes placed a pipeline converter and a 32-bit processor on the same substrate. The noise enters the signal at the falling edge of the auto-zero signal, when the input of the amplifier becomes high-impedance [@Mayes96a].

**Solution:** Stop the digital circuits around each sampling edge

The falling edges of the odd and the even stages are half a sample period apart. The processor does no operations in a zone of 100 ns around each edge. With 1 MHz sample rate, this leaves 400 ns between the zones, which is four periods of the processor clock [@Mayes96a].

![inline](../media/dct_quietzone_tikz.pdf)

<sub>Figure 174: Sampling edges in a pipeline converter, and the operations of a processor on the same chip (gray). The quiet zones are red. The time scale is calculated from [@Mayes96a]</sub>

**Comments:** The digital activity must also be equal during calibration and conversion

If the digital timing is different during calibration, the coupled charge is different, and the calibration coefficient is wrong. The nonlinearity changed by up to $\pm 40$ LSB with the relative timing. A reset switch to a fixed voltage instead of to the amplifier output reduced this to $\pm 2$ LSB [@Mayes96a].

When digital filters run at a high rate for many channels, there is no quiet period. A continuous-time first integrator averages the glitches over the clock period instead of sampling them [@Nguyen05].

-->

---

<!--pan_skip: -->

## Quiet zones for sampling

![right fit](../media/dct_quietzone_tikz.pdf)

<sub>Digital noise is sampled</sub>

Stop the digital at each edge

---

<!--pan_doc:

## Supply noise copied to the gate

**Problem:** Noise on the supply reaches the analog circuits through the regulator

A regulator controls the gate of a transistor $M_P$ between the noisy supply and the analog supply $V_A$. The noise is at the source of $M_P$. With a constant gate voltage, the noise modulates $V_{GS}$ and the current.

**Solution:** Give the error amplifier a gain of one from its own supply to its output

The error amplifier is connected to the same noisy supply. When its gain from supply to output is one, the noise has the same amplitude on the gate and the source of $M_P$. The gate-source voltage does not change [@leesc07].

![inline](../media/dct_ldotrack_tikz.pdf)

<sub>Figure 175: Regulator where the error amplifier copies the supply noise to the gate of $M_P$ (red). The noise at the source is blue. Redrawn from [@leesc07]</sub>

**Comments:** The cancellation does not need a high loop gain. The regulator uses a part of the supply voltage

With 100 MHz noise on the supply, the rejection of a 10-bit pipeline converter was 24 dB without the regulator, and 53 dB with it. The regulator had a 3 V input and a 1 V output [@leesc07].

-->

---

<!--pan_skip: -->

## Supply noise copied to the gate

![right fit](../media/dct_ldotrack_tikz.pdf)

<sub>Noise passes the regulator</sub>

The gate follows the noise

---

#[fit] Temperature, leakage and radiation

<!--pan_doc:

The threshold voltage, the resistance and the leakage of a device depend on temperature, and a part of the temperature change comes from the converter. Ionizing radiation and large gate voltages also shift the threshold.

The techniques in this section keep these changes equal for the devices that must match, or independent of the signal.

-->

---

<!--pan_doc:

## Constant power on the chip

**Problem:** The code changes the power, the power changes the temperature, and the output drifts after each step

Thermal gradients on a chip take a few hundred microseconds to stabilize after a change in power. The drift at the output is called a thermal tail [@Naylor83].

The feedback resistor of the output amplifier has the same problem. Its power is proportional to the square of the output voltage. At half-scale it is 5 mW, and at full-scale 20 mW, so the resistance error gives a bow-shaped nonlinearity [@Guy82].

**Solution:** Take the current from the same supply, whether the bit is on or off

When a bit is on, its current comes from the positive supply through the output amplifier and the feedback resistor. When it is off, a transistor $Q_{22}$ takes the current from the same supply. $Q_{22}$ also holds the unused output of the switch pair close to 0 V, so the power in the pair does not change [@Naylor83].

![inline](../media/dct_constpower_tikz.pdf)

<sub>Figure 176: One bit of a bipolar DAC. The path for the current when the bit is off is red. Redrawn from [@Naylor83]</sub>

**Comments:** The power moves between places on the chip, and self-heating of the feedback resistor remains

Naylor increased the area of the feedback resistor by a factor of eight, which reduced its temperature change [@Naylor83].

Guy placed the segments of the feedback resistor between those of the reference resistor, so that both have the same temperature [@Guy82]. The heat needs time to move between the resistors, so an error between 10 and 100 $\mu$s remains [@Naylor83].

-->

---

<!--pan_skip: -->

## Constant power on the chip

![right fit](../media/dct_constpower_tikz.pdf)

<sub>The code heats the chip</sub>

The same current, on or off

---

<!--pan_doc:

## Differential leakage cancellation

**Problem:** At high temperature, junction leakage discharges the sampling capacitors

The drain and source of a switch form reverse-biased diodes to the substrate or the well. Above approximately 150 $^\circ$C the diffusion current dominates. It increases with the square of the intrinsic carrier concentration, which is a factor of four for each 10 $^\circ$C [@Davis03].

In a single-ended circuit, the held voltage changes with the full leakage current.

**Solution:** Hold the signal as the difference between two equal nodes, with switches of near minimum size

Both nodes have the same switches, and lose approximately the same charge. The change becomes a common-mode voltage. The differential voltage only changes with the difference between the two leakage currents. Small switches have small junctions, which reduces both currents [@Davis03].

![inline](../media/dct_diffleak_tikz.pdf)

<sub>Figure 177: Top: two equal hold nodes, with the leakage of the switches in red. Bottom: calculated held voltages. The common-mode voltage (dashed) changes, and the difference (blue) changes little. Inspired by [@Davis03]</sub>

**Comments:** The common-mode voltage still drifts, and must stay inside the range of the amplifier

The leakage also changes the control voltage in a switched-capacitor common-mode feedback circuit. Davis used minimum size switches there, and an amplifier with a larger output range than the signal needs.

The NMOS and PMOS transistors of a transmission gate do not have equal leakage, so the two currents of one switch do not cancel.

Two sigma-delta modulators in a standard 1.5 $\mu$m process, with a clock of 256 kHz, had more than 14 bits of resolution at 225 $^\circ$C [@Davis03].

-->

---

<!--pan_skip: -->

## Differential leakage cancellation

![right fit](../media/dct_diffleak_tikz.pdf)

<sub>Leakage discharges the sample</sub>

Two nodes that lose the same charge

---

<!--pan_doc:

## Cascaded sampling

**Problem:** With a low threshold voltage, an open switch conducts, and the held voltage follows the input

At a supply of 0.5 V the thresholds must be low for the switches to turn on. After sampling, the input can move to the opposite supply. The switch then has the full supply voltage from drain to source, and a subthreshold current discharges the capacitor. The error depends on the signal, and gives distortion [@shen08].

**Solution:** Place a second switch and a small capacitor in front of the first

Both switches track the input. $S_1$ opens first and takes the sample on $C_1$. $S_2$ opens slightly later, and $C_2$ holds $V_1$ close to the sampled voltage. The voltage across $S_1$ starts at zero and grows slowly. For a small drain-source voltage the subthreshold current of $S_1$ is

$$ I_{DS} \approx I_{off}\left(1 - e^{-V_{DS}/V_T}\right) $$

where $V_T$ is the thermal voltage. The current goes to zero with $V_{DS}$ [@shen08].

![inline](../media/dct_cascsample_tikz.pdf)

<sub>Figure 178: Leakage (blue) after the input has moved from 0.5 V to 0 V. The added switch and capacitor are red. Redrawn from [@shen08]</sub>

**Comments:** Two switches in series must be larger for the same settling

Shen used 1 pF for $C_1$ and 0.25 pF for $C_2$. In simulation the held voltage changed with approximately one tenth of the slope. In the worst corner at 85 $^\circ$C the improvement was a factor of four [@shen08].

Gambini boosted the gate voltages, so that both transistors in the switch were turned off hard. The circuit needs an NMOS transistor in a separate well [@gambini07].

-->

---

<!--pan_skip: -->

## Cascaded sampling

![right fit](../media/dct_cascsample_tikz.pdf)

<sub>An open switch still conducts</sub>

A second switch in front

---

<!--pan_doc:

## Bias with equal gate-source voltage

**Problem:** Ionizing radiation shifts the threshold voltage by an amount that depends on the gate voltage

Radiation traps holes in the gate oxide. The electric field moves the holes, so the shift is different for each bias voltage. In a silicon-on-sapphire process the shift was up to 1 V [@Edwards99].

A cascode is often biased by a transistor with the same current and less than a quarter of the width. Its gate-source voltage is larger, so its threshold shifts by a different amount. After a dose, the cascode voltage is wrong, and the current source transistor leaves saturation.

**Solution:** Make the bias voltage with transistors that have the same gate-source voltage as those they bias

The drain-source voltage of the current source transistor is made as the sum of the voltages across two transistors in the triode region. All transistors that must match have the same gate-source voltage. Their thresholds shift by the same amount, and the operating point is stable in simulation up to 2 Mrad [@Edwards99].

![inline](../media/dct_eqvgs_tikz.pdf)

<sub>Figure 179: The drain-source voltage of M1 is made by the triode transistors M8 and M10 (red). The transistors in each pair, M2 and M7, M8 and M9, M10 and M11, have the same gate-source voltage. Redrawn from [@Edwards99]</sub>

**Comments:** In a comparator, the bias depends on the signal

A differential pair with its inputs at opposite supplies during irradiation got an offset above 1.5 V. With equal inputs the offset stayed in the millivolt range. Edwards used chopping, so that both sides of the pair have the same average gate voltage. In a behavioral simulation, converters with global feedback, such as successive approximation and sigma-delta, were less sensitive than those with many decision levels [@Edwards99].

-->

---

<!--pan_skip: -->

## Bias with equal gate-source voltage

![right fit](../media/dct_eqvgs_tikz.pdf)

<sub>Radiation shifts the thresholds</sub>

Equal gate voltage, equal shift

---

#[fit] Integration of front-end functions

<!--pan_doc:

The circuit in front of the converter, such as a mixer, a filter or a sensor, adds noise, distortion and power. The techniques in this section integrate these functions with the virtual ground, the capacitor array or the feedback loop in the converter.

-->

---

<!--pan_doc:

## Mixer at the virtual ground

**Problem:** The on-resistance of a mixer switch depends on the signal voltage

**Solution:** Place the switches at the virtual ground of the first integrator

The input of a continuous-time sigma-delta modulator is a resistor connected to a virtual ground. Breems placed four switches between them [@Breems00]. The resistors convert the input to a current, and the switches change its polarity at the local oscillator frequency. The voltage across the switches is a small fraction of the input. The estimated distortion is

$$ HD_3 = \frac{3}{32} \left(\frac{V_{in}}{V_{GS} - V_T}\right)^2 \left(\frac{r_{on}}{R}\right)^3 $$

For the values in [@Breems00] the estimate is -94 dB, with $r_{on}/R$ of 3 %.

![inline](../media/dct_ifmixer_tikz.pdf)

<sub>Figure 180: Sigma-delta modulator with a mixer (red) between the input resistors and the first integrator</sub>

**Comments:** The clock phases must not overlap

If all four switches are on at the same time, the inputs of the amplifier are shorted. This gives an error in the feedback charge at each LO edge, and folds quantization noise from around the LO frequency to the signal band. Breems measured more than 10 dB lower noise floor with non-overlapping clocks.

The conversion loss is 4 dB, given by $2/\pi$. Chen used a mixer at the input of a modulator with a passive loop filter [@Chen97].

-->

---

<!--pan_skip: -->

## Mixer at the virtual ground

![right fit](../media/dct_ifmixer_tikz.pdf)

<sub>The mixer switches see the signal</sub>

Place them at the virtual ground

---

<!--pan_doc:

## Mixer inside the loop

**Problem:** The resonators in a bandpass loop filter need an accurate center frequency

**Solution:** Mix the error signal down, filter at low frequency, and mix the feedback up

![inline](../media/dct_mixloop_tikz.pdf)

<sub>Figure 181: Bandpass sigma-delta modulator with frequency translation (red) inside the loop</sub>

**Comments:** The distortion of the feedback mixer is not suppressed by the loop

A [bandpass](#bandpass) modulator needs resonators at the carrier frequency. For a 200 kHz channel at 70 MHz, the center frequency must be accurate to better than 0.3 % [@Tao99]. Tao mixed the error signal down, so that the loop filter could be made with switched-capacitor circuits at low frequency, for a carrier of 100 MHz.

The feedback is mixed up again before the subtraction.

Namdar showed that with 1-bit feedback, the loop does not suppress the distortion of the mixer, since the error signal at the mixer input is large. A reconstruction filter in the feedback path reduced the distortion [@Namdar99].

-->

---

<!--pan_skip: -->

## Mixer inside the loop

![right fit](../media/dct_mixloop_tikz.pdf)

<sub>Resonators at the carrier</sub>

Mix down, filter, mix up

---

<!--pan_doc:

## FIR filter in the sampling network

**Problem:** A filter in front of the converter adds noise and power

**Solution:** Take several samples on capacitors with different sizes, and convert the sum

One sample is taken on each capacitor, at different times. The size of the capacitor is the filter coefficient. The capacitors are then connected together, and the charge is added [@Eklund96]:

$$ Q = \sum_n C_n V_{in}(t_n) $$

This is an FIR filter without an amplifier. The total charge is converted by successive approximation.

Eklund converted a radar signal at an intermediate frequency of 30 MHz to I and Q, with suppression of the mirror signal.

![inline](../media/dct_firsamp_tikz.pdf)

<sub>Figure 182: Top: four samples are taken at different times on capacitors with different sizes, and the charge is added through the red switches. Bottom: calculated gain of the filter. The signal is at 30 MHz. Redrawn from [@Eklund96]</sub>

**Comments:** The output rate is lower than the sampling rate

If the sum of the coefficients is zero, the filter blocks DC, which includes the offset of the comparator.

The input must charge all the sampling capacitors for each output sample.

-->

---

<!--pan_skip: -->

## FIR filter in the sampling network

![right fit](../media/dct_firsamp_tikz.pdf)

<sub>A filter adds noise and power</sub>

Weighted samples on capacitors

---

<!--pan_doc:

## Sensor in the loop

**Problem:** The response of the sensor is nonlinear for large signals

**Solution:** Use force feedback, with the sensor as a part of the loop filter

In a capacitive accelerometer, acceleration moves a mass between two electrodes, and the change in capacitance is measured. The relation between position and capacitance is nonlinear.

The mass is a part of a sigma-delta loop, where an electrostatic force moves it back towards the center. The deflection is small, and the bit stream that controls the force is the output.

![inline](../media/dct_accel_tikz.pdf)

<sub>Figure 183: Accelerometer inside a sigma-delta loop. The mass and the springs (red) are the first part of the loop filter</sub>

**Comments:** The electronic noise reduces the effective quantizer gain, so a higher order is needed

The transfer function from force to position is a second-order lowpass filter. With only the sensor as loop filter, the in-band quantization noise is higher than the electronic noise. Petkov added a second-order electronic filter, which gave a fourth-order loop [@Petkov05].

A related example is a magnetic field sensor inside a sigma-delta modulator [@Chien-Hung01].

-->

---

<!--pan_skip: -->

## Sensor in the loop

![right fit](../media/dct_accel_tikz.pdf)

<sub>The sensor is not linear</sub>

Force feedback

---

<!--pan_doc:

## RMS conversion

**Problem:** An RMS measurement needs squaring, averaging and a square root

**Solution:** Use the sigma-delta modulator as a divider, with the output as reference

The bit stream from a sigma-delta modulator is the ratio of the input and the reference. A switch that changes the polarity of a second signal with the bit stream gives a multiplication.

Wey used the output as the reference [@Enz00]:

$$ V_o = \overline{ \left( \frac{V_{in}^2}{V_o} \right) } \Rightarrow V_o = \sqrt{\overline{V_{in}^2}} $$

The product is lowpass filtered, and the output is the root mean square of the input.

![inline](../media/dct_rms_tikz.pdf)

<sub>Figure 184: Top: the output is the reference of the sigma-delta modulator (red). Bottom: simulated input and output. The amplitude of the input changes from 1 to 0.5. Redrawn from [@Enz00]</sub>

**Comments:** The gain in the feedback must be set for the crest factor of the signal

The converter was made for a multimeter in CMOS. Conventional RMS converters used bipolar circuits.

Wey scaled the feedback to allow a crest factor up to three.

-->

---

<!--pan_skip: -->

## RMS conversion

![right fit](../media/dct_rms_tikz.pdf)

<sub>Square, average, square root</sub>

The output is the reference

---

<!--pan_doc:

## High-impedance input integrator

**Problem:** An electret microphone is a capacitor of a few pF, and can't drive a sampling capacitor or a resistor

The microphone has one plate on ground, and gives a single-ended voltage around ground, with a peak of 125 mV. It is normally read with a JFET inside the package. The noise and nonlinearity of the JFET limit the dynamic range to approximately 60 dB [@Baidechi02].

**Solution:** Connect the microphone to the gate of a transistor in the first integrator of a sigma-delta modulator

Two PMOS transistors copy the input voltage and ground to the two ends of a resistor. An amplifier compares the drain voltages, and keeps the two drain currents equal by driving capacitors connected to the sources. The current in the resistor can then only come from the capacitors, and is integrated.

The output is differential, so the integrator also does the single-ended to differential conversion. The feedback DAC is a current to the two sources [@Baidechi02].

![inline](../media/dct_micint_tikz.pdf)

<sub>Figure 185: Continuous-time integrator where the input is connected to the gate of $M_1$ (red). Redrawn from [@Baidechi02]</sub>

**Comments:** The input swing is limited by the PMOS pair

The threshold voltage of the PMOS transistors gives room for an input more than 200 mV below ground. Only the first integrator is in continuous time. The rest are switched-capacitor circuits.

The converter replaced the JFET inside the microphone package, so that no analog signal leaves the package [@Baidechi02].

-->

---

<!--pan_skip: -->

## High-impedance input integrator

![right fit](../media/dct_micint_tikz.pdf)

<sub>A microphone of a few pF</sub>

The gate of the first integrator

---

#[fit] Equalization in the converter

<!--pan_doc:

A cable or a circuit board attenuates high frequencies, and each received symbol contains a part of the symbols before it. This is called inter-symbol interference (ISI). A digital equalizer after the converter can remove it, but the converter must then resolve the signal and the interference.

The techniques in this section remove a part of the interference before or inside the converter.

-->

---

<!--pan_doc:

## Partial analog equalizer

**Problem:** A digital equalizer amplifies the quantization noise of the converter

The equalizer has gain at the frequencies where the channel has loss, and the gain also applies to the quantization noise. The channel loss also changes the amplitude distribution of the signal towards a Gaussian, with a higher ratio between peak and rms value. Both increase the number of bits needed in the converter.

For 622 Mb/s with four levels over 300 m coaxial cable, more than eight bits were needed [@hadji03].

**Solution:** Do a part of the equalization with a two-tap analog filter before the converter

The filter subtracts a fraction $\alpha$ of the last sample from the present one

$$ H(z) = G\,(1 - \alpha z^{-1}) $$

Three interleaved sample-and-hold circuits give the present and the last sample. Two transconductors convert them to currents, with a ratio $\alpha$, and the currents are subtracted. A digital equalizer after the converter removes the rest of the interference [@hadji03].

![inline](../media/dct_aeq_tikz.pdf)

<sub>Figure 186: Top: a two-tap analog filter (red) before the converter. Bottom: calculated samples of the response to one symbol after a cable with 32 dB loss, without (gray) and with (red) the filter. Redrawn from [@hadji03]</sub>

**Comments:** The sample-and-hold needs higher resolution than the converter

In simulation, a 6-bit converter with this filter had the same error as a 9-bit converter without it. A filter with more taps added little.

The subtraction reduces the signal, so gain is needed before the converter. The noise and distortion of the sample-and-hold are added before the subtraction [@hadji03].

-->

---

<!--pan_skip: -->

## Partial analog equalizer

![right fit](../media/dct_aeq_tikz.pdf)

<sub>Equalization amplifies the noise</sub>

Two analog taps in front

---

<!--pan_doc:

## Decision feedback inside a pipeline

**Problem:** Decision feedback in a multi-bit receiver must convert and subtract within one symbol

Decision feedback multiplies the last symbol by the channel coefficient $\alpha$, and subtracts it from the present symbol. It does not amplify noise. The subtraction must be complete before the next decision. At 6 GS/s the symbol time is 167 ps, which is less than the settling time of a multi-bit converter [@varzaghani06b].

**Solution:** Subtract the interference in parts, one part in each pipeline stage

Ten pipelines are time-interleaved, so the last symbol is converted in the neighboring pipeline, and is one symbol ahead. When a stage has found its bits of the last symbol, a small DAC multiplies them by $\alpha$. The result is subtracted at the output of the same stage in the next pipeline. The time available increases by a factor of six [@varzaghani06b].

![inline](../media/dct_dfepipe_tikz.pdf)

<sub>Figure 187: Two neighboring pipelines. The decision feedback is red. Redrawn from [@varzaghani06b]</sub>

**Comments:** The channel coefficient must be below 0.25

In each stage a part of the interference remains, and acts as a comparator offset that depends on the data. The redundancy in a 1.5-bit stage corrects it when $\alpha$ is below 0.25.

A later version subtracted at the input of each stage, with two comparators for the two possible values of the feedback. When the last decision was known, it selected one of them. With a lower stage gain, $\alpha$ could be up to 0.4 [@Varzaghani09].

-->

---

<!--pan_skip: -->

## Decision feedback inside a pipeline

![right fit](../media/dct_dfepipe_tikz.pdf)

<sub>One symbol to convert and subtract</sub>

Subtract a part in each stage

---

#[fit] Many channels on one chip

<!--pan_doc:

Image sensors, ultrasound probes and detectors have hundreds or thousands of signals. The area and power for each signal is small. The techniques in this section share a part of the converter between the channels.

-->

---

<!--pan_doc:

## Shared ramp and counter

**Problem:** An image sensor has an analog signal in each pixel, and reading them one at a time limits the speed

In a sensor with analog readout, the pixel voltages go through shared column lines and amplifiers. This adds noise and column patterns to the image. The area of a pixel is small [@Kleinfelder01].

**Solution:** Place a comparator and a memory in each pixel, and share the ramp and the counter

One voltage ramp and one Gray code counter go to all pixels. When the ramp passes the voltage of a pixel, the comparator changes, and the memory in the pixel keeps the counter value. All pixels are converted with one ramp. The memories are then read out as in a digital memory [@Kleinfelder01].

With a Gray code only one bit changes for each count, so a memory that is latched during a transition has an error of at most one LSB.

![inline](../media/dct_pixelramp_tikz.pdf)

<sub>Figure 188: Two pixels with a comparator and a memory each. The shared ramp and counter are red. Redrawn from [@Kleinfelder01]</sub>

**Comments:** The converter takes area from the photodetector

Each pixel had 37 transistors, and 15 % of the area was sensitive to light. The offset of each comparator is different. It is removed by converting the pixel after reset, and subtracting the result from the image.

The shape of the ramp and the counter sequence can be changed to give a nonlinear conversion [@Kleinfelder01].

Furuta used one cyclic converter per column, with shorter cycles and smaller capacitors for the last bits [@furuta07].

-->

---

<!--pan_skip: -->

## Shared ramp and counter

![right fit](../media/dct_pixelramp_tikz.pdf)

<sub>Reading pixels one by one</sub>

A comparator and memory in each pixel

---

<!--pan_doc:

## Merging pipelines

**Problem:** One pipeline per channel uses area for stages that are more accurate or faster than needed

The size of the capacitors in a pipeline is set by the thermal noise, $kT/C$. The noise does not depend on the sample rate, so one fast pipeline for many channels has less capacitance than many slow ones.

The last stages can settle with lower accuracy. Parasitics, matching and offset set a lower limit to their size, so they often can't be scaled down [@Kaviani03].

**Solution:** Multiplex the channels at the input, and merge parallel pipelines after the first stages

Four channels go to one sample-and-hold, which samples them in sequence. Two such circuits drive two pipelines that run at 80 MHz, in opposite phases. After five stages the required settling accuracy is low enough to double the clock rate. The two pipelines are then connected to one pipeline with four stages at 160 MHz [@Kaviani03].

![inline](../media/dct_mergepipe_tikz.pdf)

<sub>Figure 189: Top: two pipelines with four channels each are connected to one pipeline with twice the clock rate (red) after stage 5. Bottom: the channel number of the sample in stage 5 and stage 6. Redrawn from [@Kaviani03]</sub>

**Comments:** Mismatch between the paths gives a gain and offset per channel, not distortion

In a time-interleaved converter, the samples of one signal go through different paths, and mismatch gives tones. Here each channel always uses the same path. The gain and the offset of a channel can be corrected after the conversion.

The channels are not sampled at the same time. In the prototype eight channels were sampled at 20 MHz each [@Kaviani03].

-->

---

<!--pan_skip: -->

## Merging pipelines

![right fit](../media/dct_mergepipe_tikz.pdf)

<sub>One pipeline per channel</sub>

Share the last stages

---

#[fit] Power scaling with sample rate

<!--pan_doc:

The dynamic power of a digital circuit is proportional to the clock frequency. The power of an amplifier with a constant bias current is not.

-->

---

<!--pan_doc:

## Power cycling

**Problem:** Scaling the bias currents over a large range moves the transistors to weak inversion

In weak inversion the current mismatch from threshold voltage variation is larger, and the current is more sensitive to noise on the bias voltage.

**Solution:** Use a fixed bias current during the conversion, and turn the circuit off between conversions

Ahmed turned off the analog circuits between conversions [@Ahmed05]. The average power is then proportional to the number of conversions. The power of the pipelined ADC was 35 mW at 50 MS/s and 15 $\mu$W at 1 kS/s, a factor of 2300, while the bias currents changed by a factor of 50.

![inline](../media/dct_powercycle_tikz.pdf)

<sub>Figure 190: Top: power at two sample rates, with the average dashed. Bottom: calculated average power as a function of the sample rate. Power cycling is red. Inspired by [@Ahmed05]</sub>

**Comments:** The amplifiers must turn on in a fraction of the clock period

The amplifiers were also turned off during the sampling phase, which reduced the power at full rate by 20 to 30 %.

-->

---

<!--pan_skip: -->

## Power cycling

![right fit](../media/dct_powercycle_tikz.pdf)

<sub>Low bias is weak inversion</sub>

Constant bias, and turn off

---

<!--pan_doc:

## Reconfigurable converter

**Problem:** Different applications need different resolution and bandwidth

**Solution:** Reconfigure the same amplifiers, capacitors and switches as a pipeline or as a sigma-delta modulator

A pipeline stage and a sigma-delta integrator both consist of an amplifier, capacitors and switches. Gulati used eight blocks that could be configured as either [@Gulati01]. The range was 6 to 16 bits, and bandwidths up to 10 MHz.

![inline](../media/dct_reconfig_tikz.pdf)

<sub>Figure 191: One amplifier and three capacitors as a pipeline stage (top) and as an integrator (bottom), after the input has been sampled on $C_1$ and $C_2$. The connections that change are red. Inspired by [@Gulati01]</sub>

**Comments:** The configuration switches add parasitic capacitance in the signal path

A phase-locked loop measured the clock frequency, and set the bias current of the amplifiers in proportion to it.

-->

---

<!--pan_skip: -->

## Reconfigurable converter

![right fit](../media/dct_reconfig_tikz.pdf)

<sub>Different speed and resolution</sub>

The same parts, reconnected

---

#[fit] Testing

<!--pan_doc:

The nonlinearity of a converter must be known before it can be corrected, and a converter can behave differently at full speed than at DC.

-->

---

<!--pan_doc:

## Code density test

**Problem:** Finding each transition level with a DC input is slow, and does not show errors that depend on frequency

A linear ramp at the input can be used at full speed, but its nonlinearity must be lower than that of the converter [@Doernberg84].

**Solution:** Sample a sine wave at random phases, and count how often each code occurs

The distribution of the values of a sine wave is known. The probability of a voltage between $V_a$ and $V_b$ is

$$ P = \frac{1}{\pi}\left(\sin^{-1}\frac{V_b}{A} - \sin^{-1}\frac{V_a}{A}\right) $$

A code that is too wide gets too many counts. The transition levels are calculated from the sum of the counts up to each code, and give the differential and integral nonlinearity [@Doernberg84].

![inline](../media/dct_codedensity_tikz.pdf)

<sub>Figure 192: Calculated code density test of a 5-bit converter. Above, the counts and the expected number (blue). Below, the ratio minus one. Code 11 is 0.5 LSB too wide, and code 12 is 0.5 LSB too narrow (red)</sub>

**Comments:** Needs many samples, and an input frequency that is not related to the sample rate

For an 8-bit converter, 268 000 samples give the nonlinearity within 0.1 LSB with 99 % confidence. For 12 bits, 4.2 million samples are needed.

If the input frequency is a simple fraction of the sample rate, the same voltages are sampled again and again. The amplitude and offset of the sine wave do not have to be known, because they can be calculated from the counts [@Doernberg84].

-->

---

<!--pan_skip: -->

## Code density test

![right fit](../media/dct_codedensity_tikz.pdf)

<sub>Finding each level is slow</sub>

A sine wave, and count the codes

---

<!--pan_doc:

# Combinations of techniques

Later converters combine several of the techniques.

- A SAR as the first stage of a pipeline. The residue is small, which reduces the swing of the residue amplifier [@lee11]
- A SAR for the coarse bits, and a sigma-delta modulator for the fine bits, called a zoom ADC [@chae13]
- Ring amplifiers [@hershberg12] and dynamic amplifiers [@hu09]
- 64 interleaved SAR converters with timing calibration [@kull14]
- VCO converters with digital correction of the tuning curve [@taylor10]

# Tables of variants

124 variants of the techniques in this chapter, described in one line each

The details are in the references.

## Comparators, flash and SAR

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| A resistor string for the few comparators in a pipeline stage draws a static current | Two capacitors at each latch input, $C$ for the signal and $C/4$ for the reference, give a level of $V_R/4$ | [@Won-Chui-Song95] |
| Small preamplifiers in a flash have a large offset | Each preamplifier selects its reference from ladder taps with a distance of 1/3 LSB, set by a digital loop at power-up | [@ChunYing09] |
| The output common mode of a track-and-hold moves when it goes to hold | One extra comparator compares the held common mode with the middle of the ladder, and a digital loop adjusts it | [@ChunYing09] |
| Interpolation doubles the capacitive load of each preamplifier | The interpolation capacitors and the coupling capacitors load the preamplifier in opposite clock phases. The last bit is found in the second phase with one of the same latches | [@shimizu08] |
| Resistors for interpolation load the folding amplifiers | The output current of each folding amplifier is divided in four by equal transistors, and one quarter from each of two neighbors is added | [@Flynn96] [@Flynn98] |
| No headroom for differential pairs and switches at 1 V supply | Resistors convert the input and the references to currents. The difference is copied with current mirrors, and interpolated as a current | [@Bang-Sup00] |
| The averaging resistors shift the zero crossings at the ends of a flash, and extra preamplifiers need references outside the range | An interface amplifier at each end uses a reference inside the range, and its outputs are crossed | [@Xicheng05] |
| Crossed interface amplifiers reduce the gain at the ends of the averaging network | Interface amplifiers with a shifted zero crossing, connected to a reference inside the range | [@Ismail08] |
| Conversion from Gray code to binary needs XOR gates in series | A quasi-Gray code, which is converted to binary with a shorter delay | [@Wakimoto88] [@Tsukamoto98] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| A bubble in the thermometer code gives two active lines in the encoder | The lower bits are encoded as subcodes that must agree with the upper bits. A bit that does not agree is inverted | [@Tsukamoto98] |
| Two transitions far apart in a flash output give large code errors | The comparators are in groups of eight. A group with a transition disables the outputs of the adjacent group | [@Nejime91] |
| A wrong comparator decision disturbs the encoder of a folding converter | The slave latch adds one third of the current from its own master latch and from each of the two neighbors | [@Valburg92] |
| The coarse and the fine converter in a folding ADC change at different inputs | Near a coarse transition, the coarse bits are derived from the polarity of a folding signal | [@Flynn96] |
| The delay of the SAR logic is a part of each cycle | Both possible next DAC codes are calculated in advance, and the comparator selects one | [@louwsma08] [@kuttner02] |
| The register between comparator and DAC adds delay in a SAR | The comparator output controls the capacitors through a multiplexer, and is stored half a clock cycle later | [@Cao09] |
| Redundancy in a SAR normally needs a DAC with a radix below two | A binary DAC with thermometer-coded upper bits. The step sizes are stored in a ROM, and the codes are added in digital | [@kuttner02] |
| The track-and-hold buffer can't follow a fast input when it is loaded by the ADC | A switch between the buffer and the ADC is open while the input is tracked | [@louwsma08] |
| Common mode noise at the input of a flash quantizer | Two single-ended flash converters, with the outputs subtracted in digital | [@Fogelman00] [@daly08] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| A binary weighted capacitor array has a large parasitic capacitance | Two resistor strings and two coupling capacitors, $C$ for the coarse and $C/4$ for the fine reference. The fine reference is four times larger | [@Yuan94] |
| The settling error of a preamplifier in auto-zero is amplified by the next stage | Cross-coupled reset switches, where the voltage across the switch resistance becomes a common mode voltage | [@Mulder04] |
| Auto-zero switches at the comparator input disturb the input and the reference | The preamplifier is switched between the input and the reference. The sampling capacitors are at its output | [@hsu03] |
| The interpolation capacitors in a flash give a large RC time constant | A negative impedance circuit at each interpolation node, so that smaller impedances can be used | [@hsu03] |
| The sampling switch leaks at a low supply voltage | Two transistors in series, with the node between them driven by an amplifier with the held voltage | [@daly08] |
| The encoder in a flash with redundant comparators does not know the order of the thresholds | An adder tree counts the comparators with a high output, so any set of comparators can be used | [@daly08] |
| The switches in a charge sharing SAR have a high resistance at a low supply voltage | The sampling capacitor is split after the MSB decision, which lowers the common mode voltage | [@giannini08] |
| A residue amplifier needs an operational amplifier with high gain, which is difficult at 2 V supply | The residue is converted to a current, and the fine converter subtracts reference currents | [@Yotsuyanagi95] |

## Pipeline, amplifiers and interleaving

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| Two shared pipeline stages need different currents, and the amplifier in the sample-and-hold can't be shared | In a receiver with I and Q converters, share each amplifier between the same stage of the two converters, half a clock period apart | [@Kurose06] |
| A receiver with I and Q signals needs two converters | Two separate first stages sample at the same time, and the rest of the pipeline is shared with double sampling | [@garrity08] |
| Closed-loop offset sampling is slow with a multi-stage amplifier, because the feedback factor and the load change between the phases | Close the loop around the first stage of the amplifier only, and disconnect the compensation capacitors | [@Lee06] |
| The overdrive voltage of a transistor changes with process and temperature when the current is constant | A loop with two transistors, one with four times the width, sets the current so that the overdrive equals a reference voltage | [@yoshioka07] |
| More gain in a preamplifier needs more current | Positive feedback through capacitors that also store the offset, with the gain set by the ratio of the two capacitors | [@shimizu06] |
| The sampling switches at the amplifier input are at half the supply and have a high on-resistance | A coupling capacitor between the sampling capacitor and the amplifier, so the switches connect to ground and the amplifier input has its own bias | [@honda07] |
| A gain-boosting amplifier for an NMOS cascode has an input close to ground | A capacitor refreshed in each clock period shifts the level, so an amplifier with NMOS input can be used | [@ryu07] |
| The gain of an open-loop residue amplifier changes with parasitic capacitance | A copy of the stage in a servo loop adjusts the gain control voltage for all the stages | [@Shen07] |
| Capacitor mismatch in a 1.5-bit stage | Swap the two capacitors with a pseudo-random sequence, find the sign of the mismatch with correlation, and trim one capacitor with a 7-bit divider | [@ryu04] |
| Incomplete settling reduces the residue range | Reduce the reference voltage of the next stages digitally until it equals the output range of the stage in front | [@varzaghani06] |
| The bias current has a margin for the worst case | Reduce the current in steps and measure the stage gain with the calibration circuit, until the calibration constant changes rapidly | [@iizuka06] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| The third-order distortion of the first residue amplifier is not corrected by gain calibration | Measure the residue near the ends of the range, and correct the output with a curve of three straight lines | [@daito06] |
| An accurate test signal is needed for the calibration of gain variation and slewing | Use the ADC to calibrate the calibration DAC, and the DAC to calibrate the ADC | [@Grace05] |
| DAC errors in a multi-bit first stage take a long time to estimate | Two converters with half the area and shifted residue curves, where the difference shows the size of each missing step | [@ahmed08a] |
| Gain and offset mismatch between interleaved pipelines | Sample and find the first 4 bits in one channel at the full rate, and distribute the residue, which needs 7-bit matching | [@Kwang97] |
| Double sampling has skew between the two sampling instants | One master switch in series with the bottom plate switches of both paths | [@peach05] |
| The capacitance of a bootstrap circuit loads the track-and-hold that it follows | A source follower between the track-and-hold and the bootstrap circuit | [@Yang01] |
| Preamplifier offset gives integral nonlinearity in an interpolating converter | Use only the interpolated zero crossings and discard the original ones, which averages two offsets | [@Wang00] |
| Kickback from the comparators disturbs the sampled input | A separate coarse sample-and-hold in the comparator path, sampled at the same time as the residue circuit | [@shen08] |
| The charge from the reference depends on the input when one capacitor samples both | Use separate capacitors for the input and the DAC | [@Siragusa04] |
| Calibration of the stage gain and the DAC interrupts the conversion | Split the sampling capacitor in equal parts, control one part at a time with a random sequence, and find its weight with correlation | [@liu04] |
| A factory calibration of capacitor mismatch drifts with temperature and age | Shuffle the calibrated capacitors at random, so the remaining error is noise and not distortion | [@bardsley06] |

## Sigma-delta

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| The settling in a switched-capacitor first stage limits the bandwidth, and a continuous-time second stage loads the sampler with a resistor | Continuous-time first stage and switched-capacitor second stage in a cascade | [@kulchycki08] |
| A quantizer delay above 6 % of the clock period made a single continuous-time loop unstable | Second DAC around the quantizer, and one clock period of delay in both feedback paths | [@li07] |
| The first resonator in a bandpass modulator adds noise and distortion, and uses power | LC tank as the first resonator, connected to the current output of the mixer | [@Scheier02] |
| Tones from path mismatch are in the signal band of an interleaved bandpass modulator | Cross-coupled quantization errors that move the center frequency away from $f_s/4$ | [@galdi08] |
| Element mismatch gives noise at the center frequency of a bandpass modulator | Element selection with a resonator for each element, and use of the elements with the smallest output | [@Ueno02] |
| The noise from second-order mismatch shaping depends on the signal | Modified first switching block in a tree-structured element selector | [@Fogelman01] |
| Calibration of a DAC needs a measurement of the capacitor mismatch | Zero input, random element selection at a low rate, and the output noise as a measure of the mismatch | [@Fattaruso93] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| Many comparators inject signal-dependent noise in the substrate, and couple two modulators on a chip | Large quantization steps far from the middle, and comparators in the fine section that are used in two phases | [@yang08] |
| The signal gives a large swing on the second integrator at 1 V supply | Input subtracted in front of the second integrator | [@Matsuya94] |
| $kT/C$ noise and integrator swing limit the dynamic range | Lower gain in the integrators, with a maximum input 33 % above the maximum integrator output | [@Williams94] |
| Out-of-band quantization noise makes a high-order 1-bit loop unstable | FIR filter in the feedback, with clipping of the last integrators | [@Okamoto93] |
| I and Q paths in a bandpass resonator have different gain | One integrator used in turn for the I and the Q samples | [@Bang-Sup95] |
| The center frequency of a discrete-time modulator is fixed | Resonator coefficients from switched capacitor banks | [@Yamamoto08a] |

## Time-domain

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| Offset of the comparator in a single-slope converter | Count down while the capacitor discharges from ground, and count up while it discharges from the input | [@Kessler79] |
| Jitter in the clock that is the reference for a time-to-digital converter | Measure each clock period with auxiliary converters, integrate the deviation from the average, and correct the output | [@henzler08a] |

## Digital-to-analog converters

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| Binary weighted currents need binary weighted emitter areas for equal $V_{BE}$, 512:1 for 10 bits | Use equal current sources, and divide the currents in an R-2R ladder at the output | [@Kelson73] |
| The voltage drop across the resistor of a small ladder current is small, and $V_{BE}$ mismatch gives a large error | Use a larger current, and split it between the output and ground with two emitters of different area | [@Dooley73] |
| A binary current divider has a large error in the largest bits without trimming | Divide the current in 1024 equal parts, and add 512 randomly placed parts for the largest bit. The relative error decreases with the square root of the number | [@Schouwenaars86] |
| Switches with different size have different delays, which gives glitches | Use equal currents and equal switches for the bits, and divide the currents of the lower bits with resistors | [@Saul84] |
| A thermometer decoder limits the speed of a segmented DAC | Connect each bit directly to a binary number of equal unit cells, so the loads are equal and no decoder is needed | [@wu08] |
| A gradient is corrected by symmetrical switching, but an error that is symmetrical around the center is not | Order the sources so that each pair cancels the symmetrical error, and each pair of pairs cancels the gradient | [@Nakamura91] |
| Implantation at an angle makes the drain current depend on the direction, up to 10 % for NMOS and 3 % for PMOS | Divide each transistor in two mirrored halves in parallel | [@Nakamura91] |
| One transistor for each current source gives no correction of gradients | Divide each source in 16 transistors, in 16 subarrays that are mirrored copies with random placement | [@OSullivan04] |
| The current in the common ground line gives an error that increases along the line | Divide the line in a tree, with a separate branch for the small sources | [@Guy82] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| The path from the tap of a resistor matrix to the output has a resistance that depends on the code | Add small resistors in the output rail, so that more of the paths have equal resistance | [@Pelgrom90] |
| The on-resistance of the switches along a resistor string depends on the voltage at the tap | Supply the switch gates from a second string, so that the gate voltage follows the tap voltage | [@Pelgrom90] |
| Laser trimming can only decrease the current of a cell, so all cells are trimmed to the lowest | A trim network with two resistors that can increase or decrease the current. The largest trim is half | [@Tesch97] |
| A large fixed drive voltage couples to the output, and a small one does not turn off the switch at high temperature | Make the drive voltage of the bipolar switch proportional to absolute temperature | [@Tesch97] |
| Fast edges give ringing with the bond wire inductance, and slow edges give slow settling | Adjust the rise and fall times of the switch driver with a Miller capacitance controlled by an external voltage | [@Kamato88] |
| The clock couples to the output of a bipolar flip-flop through the common emitter node of the pair that is off | A small bias current through both pairs keeps the impedance of the emitter nodes low | [@Kamato88] |
| Supply current spikes in the latches of a DAC with many segments | Add a PMOS in series with each pull-up in the latch, to turn off the path from supply to ground during the transition | [@OSullivan04] |
| A return-to-zero output of a pipelined charge DAC slews in each period, and nonlinear stray capacitance changes the charge sharing with the amplifier | Use the capacitor of the largest bit as the sampling capacitor of the amplifier, and hold the output on a memory capacitor | [@Manganaro04] |
| Multiplication of a sampled analog signal with a digital word in a charge-transfer filter | Sample the signal on the bottom plates of a binary weighted array, and transfer the charge of the selected capacitors | [@Albarran76] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| A current source with a separate switch needs about 1.8 V of supply in a 1.2 $\mu$m process | Combine current source and switch in one PMOS with a floating gate, with one input for the bias and one for the data | [@Wong99] |
| A low supply voltage leaves no room for a cascode, and gives worse matching of the current sources | Measure the error for each code of the upper bits, store it in a memory, and add it with a small calibration DAC | [@Yonghua03] |
| A trim current common for all unit transistors of a source gives a large trim step | Trim one of the unit transistors, and leave the others at fixed bias | [@Tillikainen01] |
| The offset of the current mirror is an error when two currents are compared in calibration | Compare twice with the two currents exchanged, and use the mean of the two codes | [@Tillikainen01] |
| Charge injection at the storage node of a self-calibrated current cell | Place a source follower between the storage capacitor and the output transistor, to attenuate the error | [@Romanczyk95] |
| Element rotation has little effect at a low oversampling ratio | Calibrate each of the current sources of the sigma-delta DAC to a reference current | [@Falakshahi99] |
| Data weighted averaging with a periodic input gives tones | Jump randomly to another sequence of elements after a complete rotation | [@Radke00] |
| Element rotation with an even number of elements repeats the same elements at a small signal | Leave one element out of the rotation, so that the number is odd | [@Annovazzi02] |
| Tones from element rotation are in the signal band | Add one extra element, which moves the tones out of the band | [@Kyehung09] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| Element rotation leaves a signal-dependent error within one sample | Divide the sample period in four subintervals, and use another combination of elements in each | [@Hamasaki96] |
| A DAC, an FIR filter, a second-order filter and a headphone driver need several amplifiers | Resistors switched between two references drive one amplifier, which has the function of filter and driver | [@Kyehung09] |
| The steep charge packets from a 1-bit DAC give voltage spikes at the amplifier input | A capacitor between the amplifier inputs, 100 times larger than the sampling capacitor, absorbs the packets | [@Kup91] |
| Charge packets from two capacitors in a 1-bit DAC, one for each sign, give second-harmonic distortion if they are unequal and the gain is finite | Use a differential circuit, where the second harmonic cancels | [@Naus87] [@Kup91] |
| The low-noise band of a sigma-delta modulator in a synthesizer is fixed | Tune the noise transfer function to the output frequency | [@Lindeberg05] |
| Mismatch shaping at DC does not reduce the error at an intermediate frequency | Control the element selection with bandpass modulators that have a tunable notch | [@Kaplan05] |
| A filter for the DAC output with a programmable response | Several current DACs with programmable gain and digital delay, added at one output | [@Henriques94] |

## Environment, technology and system

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| At 3 V supply a current mirror bias for a differential comparator needs one threshold voltage too much | Bias with a replica of the amplifier, where the output is fed back to the input as during auto-zero | [@Ito94] |
| Digital transients at the amplifier output go back to the input through the auto-zero switch during its turn-off | Replace the auto-zero switch with a reset switch to a fixed voltage, and accept the amplifier offset | [@Mayes96a] |
| The second-order voltage coefficient of the capacitors is not canceled by a differential circuit | Add a correction curve from an on-chip ROM to the output code | [@Mayes96a] |
| A switched-capacitor input sends current pulses out on the input pins, which radiate | Use a continuous-time first integrator with a resistive input | [@Nguyen05] |
| Integrators couple through a shared common-mode voltage and shared bias lines | Give each integrator its own common-mode generator, and each amplifier its own bias generator | [@Toumelin92] |
| An ADC and a DAC on the same chip disturb each other through the reference | Use the reference in opposite clock phases | [@Toumelin92] |
| The latch signal comes from the digital supply, and its current returns through the bond wires if the comparator is on the analog supply | Connect the comparator to the digital supply, with extra decoupling | [@Cao09] |
| A long clock line couples magnetically to other circuits | Differential line that is twisted each 100 $\mu$m | [@Cao09] |
| A single-ended input to a differential circuit at GHz | Coupled bond wires, where the mutual inductance helps the conversion to a differential signal | [@Schiller91] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| With low threshold voltage, the switches of a switched-capacitor integrator leak | Use an RC integrator, which has no switch at the amplifier input | [@Matsuya94] |
| The drain current of a transistor with floating body has a kink at high drain voltage | Cascode that keeps the drain voltage below the onset of impact ionization | [@Edwards99] |
| After radiation, NMOS switches can't be turned off | PMOS switches with a boosted clock below the negative supply | [@Edwards99] |
| The signal range of a class A current memory is limited by the bias current | Class AB memory with one NMOS and one PMOS memory transistor | [@Nedved95] |
| The output current of a current memory depends on the output voltage | Regulated cascode around the memory transistor | [@Macq94] |
| The threshold of a current comparator has an offset | Auto-zero in the current domain, without floating capacitors | [@Chung-Yu-Wu95] |
| A CCD input circuit converts a voltage to charge with less than seven bits of linearity | Charge a linear polysilicon capacitor through a common-gate stage that acts as virtual ground | [@Paul96] |
| Charging of the gate oxide during plasma processing gives offset in the comparators at the ends of an array | Narrow polysilicon lines at a fixed voltage next to the end comparators, instead of dummy comparators | [@Dong-Young98] |
| Metal capacitors vary by more than 30 %, and the compensation of the amplifier can fail | On-chip compensation capacitor with switched segments | [@Dong-Young98] |

| Problem | Solution | Reference |
|:--------------------------------------|:----------------------------------------------|:--------------|
| The calibration result is lost when power is turned off, and packaging changes the capacitor ratios | Polysilicon fuses that are programmed with a low voltage after packaging | [@Wit93] |
| Trimming a reference with an external resistor needs a pin that picks up noise | Switched current sources that trim an on-chip current reference with a digital code | [@kim02] |
| Reference glitches must settle within a clock period without an external capacitor | Common-source output stage where an RC circuit couples the glitch to the gate | [@kim02] |
| A single-ended input changes the common-mode voltage of a telescopic amplifier | Feedback amplifier that controls the common node of the input capacitors | [@Opris98] |
| A sampling switch is not linear for a 1 V input at 1 V supply | Source follower from a 3 V supply that is switched on and off | [@leesc07] |
| Each multichannel oversampled converter needs a decimator with a sharp filter | Shape the noise over a wider band than the signal, so that one simple filter can be shared | [@Nadeem94] |
| A cyclic converter in a sensor column has no area for a separate pixel noise canceller | Use the amplifier and capacitors of the converter for the noise cancellation | [@furuta07] |
| Amplification and filtering in a pacemaker with a total current of a few $\mu$A at 1.8 V | Log-domain filter in weak inversion before the sigma-delta modulator | [@Gerosa04] |
| A continuous-time modulator at 640 MHz needs a clock with low jitter from a slow external clock | On-chip LC oscillator in a PLL with low bandwidth, and a multi-bit DAC without return to zero | [@mitteregger06] |

# Summary

- The number of comparators is reduced with interpolation, folding, subranging, successive approximation or pipelining
- Redundancy corrects wrong decisions, but not wrong step sizes
- Element mismatch is reduced with area, switching order, rotation, current copying or calibration
- Offset and $1/f$ noise are reduced with auto-zero and chopping
- Return to zero removes intersymbol interference in a DAC
- The output of a residue amplifier only has to be accurate at the sampling instant
- Bottom plate sampling makes the charge injection independent of the signal
- The quantization error can be carried to the next sample (noise-shaping) or to the next stage (pipeline, cascade)
- A mixer, a filter or a sensor can be a part of the converter
- An oscillator is an integrator that does not saturate, and a counter is a quantizer
- Interleaving increases the sample rate, and mismatch between the channels gives tones
- A calibration can run during conversion with a queue, a skipped sample, a second converter or a dither signal
- A copy of a circuit can cancel an error: a replica switch, a second ladder, or a reference that passes the same track-and-hold
- Noise from digital circuits can be kept away from the sampling instants with quiet zones

-->

---

# Would you like to know more?

<!--pan_doc:

All-MOS charge redistribution analog-to-digital conversion techniques. I [@McCreary75]

A 10-b 20-Msample/s analog-to-digital converter [@Lewis92]

A 15-b 1-Msample/s digitally self-calibrated pipeline ADC [@Karanicolas93]

A 12-bit 75-MS/s pipelined ADC using open-loop residue amplification [@Murmann03]

Comparator-Based Switched-Capacitor Circuits for Scaled CMOS Technologies [@fiorenza06]

Delta-Sigma Modulators Using Frequency-Modulated Intermediate Values [@hovin97]

First-order frequency $\Delta$-$\Sigma$ modulation [@hovin00]

A 12-Bit, 10-MHz Bandwidth, Continuous-Time $\Sigma\Delta$ ADC With a 5-Bit, 950-MS/s VCO-Based Quantizer [@straayer08]

Low-Power SAR ADC Design: Overview and Survey of State-of-the-Art Techniques [@tang22]

Pictures by model, Written by model, Approved by Carsten

-->

---

#[fit] Thanks!
