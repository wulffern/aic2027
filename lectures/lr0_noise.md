footer: Carsten Wulff 2027
slidenumbers:true
autoscale:true
theme: Plain Jane, 1
text:  Helvetica
header:  Helvetica
date: 2027-10-08


<!--pan_skip: -->

# Noise

<!--pan_author: Written by Carsten Wulff and Claude in collaboration -->

<!--pan_title: Noise -->

<!--pan_doc:

**Keywords:** Statistics, Average Power, PSD, White Noise, Thermal Noise, Shot Noise, SNR, Noise Figure, Friis, Schrödinger, Fermi-Dirac, Tunnelling, Golden Rule, Multiphonon Capture, Arrhenius, Random Telegraph Noise, Lorentzian, McWhorter, Flicker Noise

-->

---

<!--pan_doc:

This is an introduction to the concept of electronic noise. The mathematics, the
physics, the phenomena. The goal is to give you an understanding of the pitfalls
in noise, and how you can end up surprised (just like in "The Story of Jayn") by
your measurements. 

<iframe width="560" height="315" src="https://www.youtube.com/embed/UrgenFzogPI?si=xn5oKBdqgJMV3Pv3" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

--> 



<!--pan_doc:

# The noise floor

I started writing this chapter more than 20 years ago, so it
tries analogies that you might not even have heard of. I've kept the paragraph below for fun. 

> Noise is a phenomenon that occurs in all electronic circuits. Noise places a
> lower limit on the smallest usable signal. Many now have super audio
> compact disc (SACD)[^sacd] players with 24 bit digital to analog converters, 24 bits is around
> $2^{24} = 16.78$ Million different levels. If 5 V is the maximum voltage,
> the minimum would have to be $\frac{5V}{2^{24}} \approx 298nV$. That
> level is roughly equivalent to the noise in a 50 Ohm resistor with a
> bandwidth of 96 kHz. There exists an equation that relates number of bits
> to signal to noise ratio [@johns], the equation specifies
> that $SNR = 6.02*Bits +
> 1.76 = 146.24\text{ }dB$. Back in 2005 the best digital to analog converter
> (DAC) that Analog Devices (a leading semiconductor company) had was a
> DAC with 120 dB SNR, that equals around $Bits = (120-1.76)/6.02 =
> 19.64\text{ bits }$. In other words, the last four bits of your SACD player is
> probably noise!

[^sacd]:  The compact disc (CD), launched by Philips and Sony in 1982,
    stores two channels of 16-bit samples at 44.1 kHz, read from a
    spinning disc by a laser. The super audio CD (SACD), from the same
    two companies in 1999, stores the music as a 1-bit sigma-delta
    stream at 2.8224 MHz, 64 times the CD rate - the oversampled,
    noise-shaped signal of the chapter on sigma-delta ADCs. Both have
    since given way to streaming, but the argument stands: a 24-bit
    converter promises more than any circuit can deliver.

But where does electronic noise come from? In classical physics you can have
noise-less systems. A classical charge fluid could
be as smooth as you like. 

We live, however, in the world of Quantum Electrodynamics (QED), where the states of particles are ruled by the Lagrangian
of QED 

-->

$$ \mathcal{L} = \bar{\psi}[i \hbar c \gamma^\mu\partial_\mu - mc^2]\psi - q[\bar{\psi} \gamma^\mu \psi] A_\mu - \frac{1}{16 \pi}F_{\mu\nu}F^{\mu\nu} $$

---

<!--pan_doc:

For more information, have a look at [Electromagnetism as a Gauge Theory](https://www.youtube.com/watch?v=Sj_GSBaUE1o)

If you stepped off the maths train before graduate level physics, then the
equation above will make no sense to you. That's ok. The above equation has
many smart people behind it, and you don't need to understand how to use it. The
first part comes from the Dirac equation, the relativistic version of
Schrödinger's equation, and describes the state evolution of bound and free
electrons. The latter parts eventually break down into Maxwell's equations, and
is what happens when you require the Dirac equation to have local phase
symmetry.

For me it's always been a bit frustrating that the description of how the world
works at the most fundamental level is written in the language of matrices, vectors,
tensors, bispinors, and differential equations. I'm not the greatest mathematician. But
I've come to accept that "the maths describe how the world works, and if I want
to understand the details of the world, then maths is the only way."

If you think the Lagrangian above is a nightmare, ask your agent 
"describe the Lagrangian of QCD", and afterwards "write out the QCD Lagrangian
so I can see each matrix element and how they sum"

For now, it's enough to know that quantum mechanics tells us things come in
chunks; charge, energy, states, and these form the basis of electronic noise. 

Electronic noise is literally how you can see quantum mechanics in action.

-->

|          Chunk          |         Noise type          |
|:-----------------------:|:---------------------------:|
|       Charge, $q$       |      Shot noise, $2qI$      |
|  Energy per mode, $hf$  |    Thermal noise, $4kTR$    |
| Localized states, traps | Telegraph noise, then $1/f$ |

<!--pan_doc:


-->

---

# Statistics

<!--pan_doc:

It's a good idea to know a little bit about the mathematics of noise because
it's possible to take some shortcuts if the noise has certain properties of
randomness and values over time. As such, I'll go through some of the basics of "noise maths"
in this chapter.

The mean of a signal x(t) is defined as
-->

$$\overline{x(t)} = \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ x(t) dt} \tag{1}$$
<!--pan_doc:

The mean is the same as the average value.

The mean square of x(t) is defined as
-->

$$\overline{x^2(t)} =\lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ x^2(t) dt} \tag{2}$$
<!--pan_doc:

The variance of x(t) is defined as
-->

$$\sigma^2 = \overline{x^2(t)} - \overline{x(t)}^2 \tag{3}$$
<!--pan_doc:

Think of the variance as "how much does the signal vary". If we take the square
root of the variance we get the standard deviation, or the sigma. For a signal with
a mean of zero the variance is equal to the mean square. 

The
auto-correlation of x(t) is defined as

$$\begin{aligned}
  R_x(\tau ) &= \overline{x(t)x(t + \tau)} \\
&= \: \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ x(t)x(t+\tau) dt}
\end{aligned}$$

The auto-correlation answers the question "If I time-shift my signal, how similar
is a time shifted signal to itself", or I could argue "how periodic is a
signal". A sinusoid obviously has a periodic autocorrelation as a function of $\tau$, while
totally random noise with equal power at any frequency will only be similar to itself at one $\tau$ value. 
-->

<!--pan_skip: -->

$$ R_x(\tau) = \overline{x(t)x(t + \tau)} $$

---

# Average Power

<!--pan_doc:
Average power is defined for a continuous system by (4), and for
discrete samples by (5). 

$P_{av}$ usually has the unit $A^2$ or $V^2$, 
so we have to multiply/divide by the impedance to
get the power in Watts. To get Volts and Amperes we use the
root-mean-square (RMS) value which is defined as $\sqrt{P_{av}}$.
-->

$$P_{av} = \lim_{T\to\infty} \frac{1}{T} \int^{+T/2}_{-T/2} x^2(t) dt \tag{4}$$

$$P_{av} = \frac{1}{N}\sum_{i=0}^{N-1} x^2(i) \tag{5}$$

<!--pan_doc:
If x(t) has a mean of zero then, according to (3), $P_{av}$ is equal
to the variance of x(t).

Many different notations are used to denote average power and RMS value
of voltage or current, some of them are listed in the two tables below.
Notation can be a confusing thing, it changes from book to book and
makes expressions look different. 

It is important to realize that it
does not matter how you write average power and RMS value. If you want
you can invent your own notation for average power and RMS value.
If you are presenting your calculations to other people, however, it is
convenient if they understand what you have written. In the remainder of
this chapter we will use $\overline{v_n^2}$ for average power when we talk
about voltage noise source and $\overline{i_n^2}$ for average power when
we talk about current noise source. The $n$ subscript is used to identify
different sources and can be whatever.

<div class="minipage" markdown="1">

<div id="t:power" markdown="1">


|      Voltage       |      Current       |
|:------------------:|:------------------:|
|    $V_{rms}^2$     |    $I_{rms}^2$     |
| $\overline{V_n^2}$ | $\overline{I_n^2}$ |
| $\overline{v_n^2}$ | $\overline{i_n^2}$ |

</div>

</div>

<div class="minipage" markdown="1">

<div id="t:rms" markdown="1">

|          Voltage          |          Current          |
|:-------------------------:|:-------------------------:|
|         $V_{rms}$         |         $I_{rms}$         |
| $\sqrt{\overline{V_n^2}}$ | $\sqrt{\overline{I_n^2}}$ |
| $\sqrt{\overline{v_n^2}}$ | $\sqrt{\overline{i_n^2}}$ |


</div>

</div>
-->

---

# Noise Spectrum

<!--pan_doc:
With random noise it is useful to relate the average power to frequency. We call
this Power Spectral Density (PSD).

A PSD shows how much power a
signal carries at each frequency. In literature $S_x(f)$ is often used
to denote the PSD. In the same way that we use $V^2$ as unit of average
power, the unit of the PSD is $V^2/Hz$ for voltage and
$A^2/Hz$ current. The root spectral density is defined as
$\sqrt{S_x(f)}$ and has unit $V/\sqrt{Hz}$ for voltage and
$A/\sqrt{Hz}$ for current.

The power spectral density can be defined as two times the Fourier transform
of the auto-correlation function [@ziel]
-->

$$S_x(f) = 2\int_{-\infty}^{\infty}{R_x(\tau)e^{-j2\pi f \tau}d\tau} \tag{6}$$
<!--pan_doc:

We could also write

$$\begin{aligned}
S_x(f) &= 2\left[\int_{-\infty}^{\infty}{R_x(\tau)\cos(\omega \tau)d\tau} - \int_{-\infty}^{\infty}{R_x(\tau)j\sin(\omega  \tau)d\tau}\right] \\
&= 2\left[\int_{-\infty}^{0}{R_x(\tau)\cos(\omega \tau)d\tau}
 +\int_{0}^{\infty}{R_x(\tau)\cos(\omega \tau)d\tau}\right] \\
&- 2j\left[\int_{-\infty}^{0}{R_x(\tau)\sin(\omega \tau)d\tau}
 +  \int_{0}^{\infty}{R_x(\tau)\sin(\omega \tau)d\tau} \right] \\
&= 4\int_{0}^{\infty}{R_x(\tau)\cos(\omega \tau)d\tau} \\
&- 2j\left[- \int_{0}^{\infty}{R_x(\tau)\sin(\omega \tau)d\tau} +  \int_{0}^{\infty}{R_x(\tau)\sin(\omega \tau)d\tau} \right] \\
&= 4\int_{0}^{\infty}{R_x(\tau)\cos(\omega \tau)d\tau}
\end{aligned}$$

, since $e^{-j\omega \tau} = \cos(\omega \tau) - j \sin (\omega
  \tau)$, $R_x(\tau)$ and $\cos(\omega \tau)$ are symmetric around
$\tau=0$ while $\sin(\omega \tau)$ is antisymmetric around $\tau = 0$.

The inverse of power spectral density can be defined as

$$R_x(\tau)  = \frac{1}{2}\int_{-\infty}^{\infty}{S_x(f)e^{j 2 \pi f \tau} df} = \int_{0}^{\infty}{S_x(f) \cos(\omega \tau)df}$$

If we set $\tau=0$ we get

-->

$$\overline{x^2(t)} = \int_{0}^{\infty}{S_x(f)df} \tag{7}$$
<!--pan_doc:

which means we can
calculate the average power if we know the power spectral
density. As we will see later it is common to express noise sources in
PSD form.

Another useful theorem when working with noise in the frequency
domain is 

-->

---

$$S_y(f) = S_x(f)\vert H(f)\vert ^2 \tag{8}$$
<!--pan_doc:

, where $S_y(f)$ is the output power
spectral density, $S_x(f)$ is the input power spectral density and
$H(f)$ is the transfer function of a time-invariant linear system.

If we insert (8) into (7), with $S_x(f) = \text{a constant} = D_v$ we get

-->

$$\overline{y^2(t)} = \int_0^\infty{S_y(f)df} = D_v\int_0^\infty{\vert H(f)\vert ^2 df} = D_v f_x$$
<!--pan_doc:

, where $f_x$ is what we call the noise bandwidth. 

For a single time
constant RC network the noise bandwidth is equal to

-->

---

$$f_x = \frac{\pi f_0}{2} = \frac{1}{4 R C}$$
<!--pan_doc:

where $f_x$ is the noise
bandwidth and $f_0$ is the 3dB frequency.

Figure 1 shows what that means. The blue curve is the power response of the RC filter, and
the noise that gets through is the area under it. The dashed line is an ideal filter that
stops at $f_x$. Compare the area between the two lines, to the left of $f_x$, with the tail to
the right.

-->

---

![fit](../media/noise_bandwidth_tikz.pdf)

<!--pan_doc:
<sub>Figure 1: The power response of an RC filter, and an ideal filter with the same area. The ideal filter stops at the noise bandwidth</sub>

The two areas are the same, so both filters let through the same noise power. Some of the
noise comes from above the 3 dB frequency, and that's why $f_x$ is 1.57 times $f_0$.

If $S_x(f)$ is the thermal noise source and $H(f)$ is a standard low
pass filter, then (8) tells us that the output spectral density is shaped by $H(f)$. At frequencies above the
3 dB frequency $f_0$ of $H(f)$ we expect the root power spectral density to fall by
20 dB per decade.

In a RC circuit, or indeed in a switched capacitor circuit, then

--> 

--- 

$$ \overline{v^2} = \int_0^\infty \frac{4kTR}{1+(2\pi fRC)^2}\,df = \frac{kT}{C} $$

<!--pan_doc:

It's not obvious that the integral is that simple, so let's do it in steps. The numerator is
the noise density of the resistor, and the rest is $\vert H(f)\vert ^2$ of the RC filter.
Measure the frequency relative to the 3 dB frequency, $u = f/f_0 = 2\pi fRC$, so that
$df = du/(2\pi RC)$. What is left to integrate is $1/(1+u^2)$, which is the derivative of
$\arctan u$. Look for where $R$ goes.

-->

---

$$ \begin{aligned}
\overline{v^2} &= \frac{4kTR}{2\pi RC}\int_0^\infty \frac{du}{1+u^2}, \quad u = 2\pi fRC \\
&= \frac{4kTR}{2\pi RC}\Big[\arctan u\Big]_0^\infty = \frac{4kTR}{2\pi RC}\cdot\frac{\pi}{2} \\
&= 4kTR\cdot\frac{1}{4RC} = \frac{kT}{C}
\end{aligned} $$

<!--pan_doc:

The last line is the noise density times the noise bandwidth $f_x$. A larger resistor makes
more noise per hertz, but the bandwidth shrinks by the same factor, and $R$ cancels.

As a result, the capacitance in a node determines the noise power in that node.
-->

---

<!--pan_doc:

# Probability Distribution

-->

>> **Central limit theorem**. *The sum of $n$ independent
random variables subjected to the same distribution will always approach
a normal distribution curve as $n$ increases.*

<!--pan_doc:

This is a neat theorem, it explains why noise sources we encounter
in the real world are Gaussian. 

Thermal noise is the random motion of carriers in materials. If we look at a
single electron moving through the material the probability distribution
might not be Gaussian. But summing probability distribution of the
random movements with a large number of electrons will give us a Gaussian
distribution, thus thermal noise is Gaussian.

Gaussian (normal) describes the amplitude distribution; white describes a flat
power spectral density. The two are independent properties. Thermal noise
happens to be both.

> **Warning:** note that the central limit theorem says "same distribution". If
> we sum variables   with different distributions, or large difference in
> variance, or infinite variance, then we don't have to end up with a gaussian
> distribution. If one random variable dominates all others, then it will still
> show its own distribution. 

-->

---

# PSD of a white noise source

<!--pan_doc:
If we have a white random process, one where every sample is uncorrelated with
every other, the autocorrelation function only has a value for $\tau=0$. From the
definition of auto-correlation we have that

-->

$$\begin{aligned}
R_x(\tau ) &={}  \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ x(t)x(t + \tau) dt} \\
&={}\: N_0\,\delta(\tau)
\end{aligned}$$

<!--pan_doc:

where $N_0$ is a number. The spectral density is then
-->

---


---

$$\begin{aligned}
  S_x(f) &=\: 2\int_{-\infty}^{\infty}{N_0\delta(\tau)e^{-j 2 \pi f \tau} d\tau} \\
&=\:2N_0 \int_{-\infty}^{\infty}{\delta(\tau)e^{-j 2 \pi f \tau}
    d\tau} \\
&= 2N_0
\end{aligned}$$

<!--pan_doc:

since

-->

--- 

$$\int_{-\infty}^{\infty}{\delta(\tau)e^{-j 2 \pi f \tau} d\tau} = e^0 = 1$$

<!--pan_doc:



This means
that the power spectral density of a white noise source is flat, or in
other words, the same for all frequencies.
-->

<!--pan_doc:

> Maybe you think "but that can't be true, then the power of the noise would be infinite, since the 
> area under a flat spectral density would be infinite", and you'd be right. It's not entirely true. Quantum mechanics 
> does step in at multiple terahertz and start to roll off the thermal noise spectrum. We'll see that later. 

-->


---

<!--pan_doc:

Figure 2 shows white noise in three ways. The top plot is the noise as a function of time.
The middle plot is the histogram, how often each value occurs. The bottom plot is the
spectrum. 

-->

![fit](../media/noise_white_tikz.pdf)

<!--pan_doc:
<sub>Figure 2: Simulated white, Gaussian noise. Top: the first samples. Middle: the histogram. Bottom: the power spectral density, relative to its mean</sub>

-->

---





# Summing noise sources

<!--pan_doc:
Summing noise sources is usually trivial, but we need to know why and
when it is not. If we write the time dependent noise signals as
-->

$$v_{tot}^2(t) = (v_1(t) + v_2(t))^2 = v_1^2(t) + 2v_1(t)v_2(t) + v_2^2(t)$$

---

<!--pan_doc:

The average power is defined as
-->

$$\begin{aligned}
  \overline{v_{tot}^2} &= \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ v_{tot}^2(t) dt} \\
&= \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ v_1^2(t) dt} \\
&+  \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ v_2^2(t) dt} \\
&+ \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ 2v_1(t)v_2(t) dt} \\
&= \overline{v_1^2} + \overline{v_2^2}
+ \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ 2v_1(t)v_2(t) dt}
\end{aligned}$$

---

<!--pan_doc:

The last term is twice the co-variance of the two signals (for zero-mean signals). The co-variance is zero if the noise sources are uncorrelated.

That's why it's common to claim that noise sources "sum as the sum of the variances", but it's only true if the 
noise sources are uncorrelated.

-->

$$\overline{v_{tot}^2} = \overline{v_1^2} + \overline{v_2^2} \quad \text{if uncorrelated}$$
<!--pan_doc:

-->

<!--pan_skip: -->

---

# Signal to Noise Ratios

<!--pan_doc:

Signal to Noise Ratio (SNR) is a common method to specify the relation
between signal power and noise power in linear systems. SNR is defined as

-->

$$\begin{aligned}
  SNR &= 10 \log\left(\frac{\text{Signal power}}{\text{Noise power}}\right)\\
    &= 10 \log\left(\frac{\overline{v_{sig}^2}}{\overline{v_n^2}}\right)\\
  &=  20 \log\left(\frac{v_{sig,rms}}{\sqrt{\overline{v_n^2}}}\right)
\end{aligned}$$

<!--pan_doc:

Signal to Noise and Distortion (SNDR) include the harmonics and intermodulation products that
come from non-linearities in the system.

There are multiple ways to calculate SNDR and SNR. If
we don’t know the expression for $\overline{v_n^2}$ we can do an FFT of
our output signal. From the FFT we sum the signal bins into signal power, and the rest into noise power, or if we'd like, remove the harmonics. 

$$SNR = 10 \log\left(\frac{\text{Signal power}}{\text{Noise power}\:-\:6 \:first\:harmonics}\right)$$

$$SNDR = 10\log\left(\frac{\text{Signal power}}{\text{Noise  power}}\right)$$
-->

---

# Noise figure and Friis formula

<!--pan_doc:
Noise factor is a measure on the noise performance of a system.
-->

$$F =
  \frac{\overline{v_o^2}}{\text{source contribution to }\overline{v_o^2}}$$
<!--pan_doc:

where $\overline{v_o^2}$  is the total output noise. 

The noise figure is noise factor in dB
-->

$$NF = 10 \log(F)$$

<!--pan_doc:

We could also write  noise factor as 
-->

$$F = \frac{SNR_{input}}{SNR_{output}}$$

<!--pan_doc:

This brings us right into what is known as Friis formula. The standard noise
factor assumes the source is at $T_0 = 290$ K, for more details, see [@friis].

If we have a
multistage system with amplifiers in cascade, the total
noise factor of the system is 
-->

---

$$F = 1 + F_1 - 1 + \frac{F_2 -1}{G_{1}} +
  \frac{F_3-1}{G_{1}G_{2}} + ....$$
  
<!--pan_doc:

Here $F_i$ is the noise factor of
the individual stages and $G_i$ is the available gain of each stage.

We can rewrite as

-->

--- 

$$F = F_1 + \sum_{i=1}^{N-1}{\frac{F_{i+1} - 1}{\prod_{k=1}^{i}{G_{k}}}}$$

<!--pan_doc:



Friis' formula tells us that it is the noise in the first stage that is
the most important if $G_1$ is large. We could say that in a system it
is important to amplify the noise as early as possible!


-->

---

# Spectral Density Confusion

<!--pan_skip: -->

- Two definitions in the literature, a factor of two apart
- Both: spectral density is the Fourier transform of the auto-correlation

---

<!--pan_doc:

There are two different definitions of spectral density used in the
literature. They differ by a factor of two. The one used in signal
processing books, like [@gray.r.m], is

-->

$$S_{x1}(f) = \int_{-\infty}^{\infty}{R_{x1}(\tau)e^{-j\omega\tau}d\tau}$$
<!--pan_doc:

And the one often used in books about noise, like [@ziel],
is

-->

$$S_{x2}(f) = 2\int_{-\infty}^{\infty}{R_{x2}(\tau)e^{-j\omega\tau}d\tau}$$
<!--pan_doc:

In both cases $R_{xi}(\tau)$ is the auto-correlation function defined as

$$R_{xi}(\tau) = \overline{x_i(t)x_i(t+\tau)}$$

As we can plainly see

$$S_{x1}(f) \neq S_{x2}(f)$$

, there is no way these two can be  equal if

$$R_{x1}(\tau) = R_{x2}(\tau)$$

This is ok, there is
no problem having two different definitions for two different functions.
In reality $S_{x1}(f)$ and $S_{x2}(f)$ are different functions of
frequency, and we could say that
-->

$$S_{x2}(f) = 2S_{x1}(f)$$
<!--pan_doc:

if the two auto-correlation functions are
equal.
-->

---

## Sources of Confusion

<!--pan_doc:
The problem with spectral density arises when reading literature from
different communities, for example [@gray.r.m] and
[@ziel] where $S_x(f)$ is used for both $S_{x1}(f)$ and
$S_{x2}(f)$. 

When I started investigating spectral densities this led
me to believe that different sources defined the same measure “spectral
density” in two different ways. The more sources I investigated the more
unsure I was about which of the two definitions that was correct. 

After
months of searching (not actively, but sporadically) I eventually found
the original source of the definition of spectral density
[@einstein14]. 

Having the original source helped, but I
still don’t know when the original definition split into the
$S_{x1}$ and $S_{x2}$ forms above. 

I’m pretty sure it’s just
a matter of convenience. To see why the $S_{x2}$ form is the most
common among noise sources  we can look at the inverse Fourier
Transform. 

The inverse Fourier Transform of $S_{x1}$ is

$$R_{x1}(\tau) = \frac{1}{2\pi}\int_{-\infty}^{\infty}{S_{x1}(f)e^{j\omega\tau}d\omega} = \int_{-\infty}^{\infty}{S_{x1}(f)e^{j\omega\tau}df}$$

, since $d\omega = 2\pi\,df$. And for $S_{x2}$

$$R_{x2}(\tau) = \frac{1}{2}\int_{-\infty}^{\infty}{S_{x2}(f)e^{j\omega\tau}df}$$

Before we proceed let's get rid of the $e$’s. We know that $e^{-j\alpha} =
\cos \alpha - j \sin \alpha$. So we could rewrite $S_{x1}$ as

$$S_{x1}(f) = \int_{-\infty}^{\infty}{R_{x1}(\tau)[\cos(\omega \tau) - j \sin( \omega
  \tau)]d\tau}$$

and it turns out that since $R_{x1}(\tau)$ is an even
function we can drop the $j\sin{\omega \tau}$ term. $S_{x1}(f)$ is also
an even function since the Fourier Transform of an even function is
even.

The definitions then become

$$\begin{aligned}
S_{x1}(f) &= \int_{-\infty}^{\infty}{R_{x1}(\tau)\cos(\omega\tau)d\tau}\\
R_{x1}(\tau) &= \int_{-\infty}^{\infty}{S_{x1}(f)\cos(\omega\tau)df}
\end{aligned}$$

and

$$\begin{aligned}
S_{x2}(f) &= 2\int_{-\infty}^{\infty}{R_{x2}(\tau)\cos(\omega\tau)d\tau}\\
R_{x2}(\tau) &= \frac{1}{2}\int_{-\infty}^{\infty}{S_{x2}(f)\cos(\omega\tau)df}
\end{aligned}$$

We can rewrite $R_{x2}(\tau)$ as

$$R_{x2}(\tau) = \overline{x_2(t)x_2(t + \tau)} = \int_0^{\infty}{S_{x2}(f)\cos(\omega\tau)df}$$
and if $\tau = 0$
-->

$$\overline{x_2^2(t)} = \int_0^{\infty}{S_{x2}(f)df}$$
<!--pan_doc:

So using the
$S_{x2}$ definition we see that average power (mean square value of
$x_2(t)$) is equal to the integral from 0 to infinity of the spectral
density. If we use $S_{x1}$ instead, average power would be
-->

$$\overline{x_1^2(t)} = 2\int_0^{\infty}{S_{x1}(f)df}$$
<!--pan_doc:

But if
$R_{x1}(\tau) = R_{x2}(\tau)$ then

$$\overline{x_2^2(t)} = \overline{x_1^2(t)}$$

even though

$S_{x1}(f) \neq S_{x2}(f)$.

$S_{x1}$ is called the two-sided spectral density, and $S_{x2}$ the
one-sided spectral density.
-->

<!--pan_skip: -->

$S_{x1}$: two-sided, signal processing books. $S_{x2}$: one-sided, noise books

---

## Example: Thermal Noise

<!--pan_doc:
We normally define the voltage spectral density of thermal noise as
-->

$$S_{th}(f) = 4kTR \quad \text{(one-sided)}$$
<!--pan_doc:

where k is Boltzmann’s constant, T the temperature in
Kelvin and R the resistance. But that is the spectral density in the
one-sided $S_{x2}$ definition. 

If we were to use the two-sided
$S_{x1}$ definition, then the spectral density of thermal noise would
be
-->

$$S_{th}(f) = 2kTR \quad \text{(two-sided)}$$
<!--pan_doc:

Both these spectral densities would give the same
average power value if we use the inverse Fourier Transform of the
matching definition. 

Notice that if you calculate the average power of $S_{th}(f)$ you’ll
get infinity. You don't get infinity in the real world, we'll see later the
quantum mechanical definition of thermal noise, and why there is nothing wrong
with using $4kTR$ most of the time.
-->

---

## Einstein: The source

<!--pan_doc:
In his 1914 paper [@einstein14] Albert Einstein described,
supposedly for the first time, the auto-correlation function and what we
have come to know as the spectral density. He defined the
auto-correlation function as
-->

$$\mathfrak{M} (\Delta) = \overline{F(t)F(t + \Delta)}$$
<!--pan_doc:

and the
intensity (spectral density) as
-->

$$I(\theta) =  \int_0^{T}{\mathfrak{M}(\Delta) \cos ( \pi \frac{\Delta}{\theta})d\Delta}$$
<!--pan_doc:

,where the period $\theta = T/n$ and $T$ is a very large value. The
paper is very short, only 1 page, but it is worth reading. Note that
the spectral density as the Fourier Transform of the auto-correlation
function is often referred to as the *Wiener-Khintchine* theorem.


-->

---

#[fit] Where white noise comes from

---

## Thermal noise is Planck

<!--pan_doc: 

Nyquist derived thermal noise in 1928 [@nyquist28]. Below is the Callen-Welton
fluctuation-dissipation variant. 

At thermal equilibrium a resistor feeds energy into a circuit. The energy packets
are quantized in $hf$ chunks. The spectral density is then 

-->

$$ S_V(f) = 4R\left[\frac{hf}{e^{hf/kT}-1} + \frac{hf}{2}\right] \approx 4kTR \quad \text{if } hf \ll kT $$


<!--pan_doc:

You're not supposed to understand how we got to this equation. If you want to
understand that, then you'll need to read the sources. 

At room temperature $kT/h$ is 6 THz, so we usually don't have to worry about the
quantum mechanical details. $4kTR$ is fine for most circuits you'll meet in the
real world, maybe except for cryo-cooled quantum computers at 0.01 Kelvin where the frequency
is 208 MHz. 

The first term, Nyquist's, rolls off above $kT/h$, and that is why the
available noise power is not infinite. The second term, $hf/2$, is the
zero-point energy. It grows with frequency, but no circuit can extract power
from it, so it does not count towards the noise power. 

-->

---

## Shot noise and electron charge

<!--pan_doc:

An energy barrier, the type we find in diodes, will have shot noise caused by
electrons jumping the barrier at random intervals. 
The noise power would be 

-->

$$ \overline{i_n^2} = 2qI\,\Delta f $$

<!--pan_doc: 

And the spectral density 

-->

$$ S_I(f) = 2q\vert\overline{I}\vert \text{ [A}^2\text{/Hz]} $$

<!--pan_doc: 

In MOSFETs biased in weak inversion, or deep subthreshold, there is no channel to speak of. As
such, there is an energy barrier from source to the bulk. 

Some electrons have
the energy to cross this barrier, and once in the bulk material can diffuse over
to the drain without recombining and thus could, if there is no electron
injection from drain, contribute to a drain to source current. 

The electrons crossing the energy barrier would create shot noise.  
As we increase inversion, and bend the conduction band, the energy
barrier disappears, and so does shot-noise. 

-->

---

<!--pan_doc:

We usually say that a transistor has thermal noise in the channel, $4kT\gamma g_m$. That
sounds like something else than shot noise. Insert the values for weak inversion, and
see what's left.

-->

In weak inversion, with $\gamma = n/2$ and $g_m = \frac{I_D}{n kT/q}$

$$ 4kT\gamma g_m = 4kT\frac{n}{2}\frac{q I_D}{n kT} = 2qI_D $$

<!--pan_doc:

The temperature is gone, and so is $n$. The thermal noise of a transistor in weak inversion
is shot noise. We don't have two noise sources, we have two ways to describe the same one.

-->

---

#[fit] Telegraph/Burst-noise and flicker noise

<!--pan_doc: 

This half of the chapter has one message. A single defect in the oxide, which
captures an electron and lets it go, gives burst noise. Many of them give flicker
noise.

If you have not read the "Refresher" chapter, then I highly recommend you look
at that now. To understand the following chapters you'll need to have a mental
concept of quantum states, bonds between atoms (sharing of electrons), crystal
lattice, band structures, energy bands, bound states, Hamiltonian. 

If you can't be bothered to read another chapter first, then here's a brief. 

The states of electrons are governed by the mathematics of quantum mechanics. The equations tell us that around the atom nucleus the electron
can only exist in certain energy states, bound states. If there is no state that
the electron can transition to, then it does not change its state. The probability of
transitions between states is ruled by QED Lagrangian.

Materials are solid because atoms share electron orbitals. Some have strong
interaction, other interactions are weak. 

-->

---

#[fit] One trap

---

<!--pan_doc:

Materials are not perfect. Silicon is not a perfect crystal. The world is messy. Silicon and Silicon oxide do not have the same 
lattice spacing. Amorphous oxide has defects, grain boundaries, oxygen vacancies and strained bonds. 

These imperfections lead to atoms that do not share their electron orbitals with all their neighbours. 
These "unshared orbitals" are dangling states, or traps, where electrons can jump to. 

Materials are inherently neutral. There is an equal number of protons 
and electrons. If we have dangling bonds that get occupied by an electron, then the material will have a negative charge. 
A negative charge in the oxide of a NMOS transistor will increase the threshold voltage as the field between gate and source has
to increase in order to keep the same inversion level. 

To limit the number of the dangling bonds it's common to introduce hydrogen to
nullify dangling bonds. Hydrogen will share its electron with the dangling bond,
and thus the available state is no more. 
During processing, however, there are high energy steps, like 
plasma deposition, that can introduce charges to MOSFET gates, or high impedance nodes,
and release the hydrogen, or indeed, break the silicon oxide covalent bonds, and create new traps.

-->

<!--pan_skip: -->

- A broken bond at the Si/SiO2 interface, or a defect nms into the oxide
- A bound state: $\psi_T$ localized to an atom or two
- An energy $E_T$ inside the silicon bandgap

---

## Reverse diode on MOSFET gates

<!--pan_doc:

For any critical MOSFET gate it's a good idea to have an n-diode to the
substrate. It's ok to have a reverse diode only, because plasma deposition
happens at high temperature, and the diode leakage is larger than the injected
charges per second. For chemical mechanical
polish the potential is often negative compared to the substrate, so an n-diode
would be forward biased, and protects the gate.

Figure 3 shows a differential pair with a diode on each gate. The input pair is a
critical gate, since a trap there goes straight into the signal. Notice which way the
diodes point. 

In the layout we should connect to the diodes in as low metal as possible.

-->

![fit](../media/noise_gate_diode_tikz.pdf)

<!--pan_doc:
<sub>Figure 3: A differential pair with a reverse diode, in red, from each gate to the substrate</sub>

When the circuit is in use, the gates are above ground, and the diodes are off. During
processing, the wires collect charge from the plasma, and the diodes leak it to the
substrate before it damages the gate oxide.

-->

---

<!--pan_doc:

Does the diode leak enough? Figure 4, from the diode chapter, shows the leakage at
different temperatures. The shaded bands are the plasma steps. Follow the black line,
and compare the leakage in the two bands.

-->

![fit](../media/antenna_diode_leak_tikz.pdf)

<!--pan_doc:
<sub>Figure 4: Reverse leakage of a 1 µm² n+/p-well diode at 1 V, against temperature. The shaded bands are the wafer temperature during plasma etch and plasma deposition</sub>

During deposition the diode leaks picoamperes to nanoamperes, and a small diode is
enough. Plasma etch is colder, and the same diode leaks only about 1 fA at room
temperature. That's fine for a wire of a few µm, but a 1 mm wire can collect 1 pA. For
long wires, the router jumps to a higher metal layer close to the gate, so most of the
wire is not connected while it's etched [@cheung01].

-->

---

## The channel electron has a tail

<!--pan_doc: 

In the MOSFET chapter we learned that the inversion layer is a thin two
dimensional sheet underneath the gate, and that the probability density of where
you'll find the electrons is the magnitude squared of the wave function,
$\vert\psi\vert^2$, as seen in Figure 5.

-->

![inline](../media/mos_2deg_tikz.pdf)

<!--pan_doc:

<sub>Figure 5: The model of the inversion layer, how it usually is drawn.</sub>

-->

---

<!--pan_doc:

Although most of the electrons are away from the surface, there is a probability
that they can jump to states inside the oxide, should there be a state to jump
to. 

The equation below describes the exponential decay of a wave function as it
penetrates or tunnels into a potential energy barrier. 

$$ \psi_{ch}(x) \propto e^{-\kappa x} \text{ in the oxide}, \quad \kappa =
\frac{\sqrt{2 m_{ox}(\Phi_B - E)}}{\hbar} $$

Thirty years ago, when I was studying electronics, I had a tendency to jump
equations, and continue reading. It took me too long to understand that it's in
the equations the real magic lies. As such, slow down with me, and let's review
the previous equation. 

The $x$ is the distance into the oxide. $\kappa$ is a scalar (a number),
$m_{ox}$ is the effective electron mass (positive real number, usually), $\Phi_B$ is an
energy barrier, $E$ is the energy of the electron. $\hbar$ is the reduced
Planck's constant. 

With some numbers,

$$ \Phi_B = 3.1 \text{ eV}, \quad m_{ox} \approx 0.5 m_0 \Rightarrow \kappa \approx 6.4 \text{ nm}^{-1} $$

the equation simplifies to 

$$\vert\psi\vert^2 \propto e^{-2\kappa x} = e^{-12.8 x}$$

and the probability of finding an electron drops a decade every 0.18 nm. 

In Figure 6 we can see how the log of probability is a
linear function of distance into the oxide and how the probability of finding an
electron decreases. 

-->

![inline fit](../media/rtsq_tunnel_tikz.pdf)

<!--pan_doc:

<sub>Figure 6: The time constant for an electron to jump into a state, should a state exist. 
</sub>
-->

---

<!--pan_doc: 
I've annotated the mean time for an electron to jump into a state,
should there be one. The mean time equation below is from Paul Dirac [@dirac27], but often referred to as Fermi's golden rule.
There is an initial state ($\psi_{ch}$), a final state ($\psi_T$), the
perturbation ($H'$) that couples them, and the density of final states
$\rho(E)$. The probability (magnitude squared of the new wavefunction) is the previous
equation, and we can see how it falls off with $\kappa$.

-->

$$ \frac{1}{\tau} = \frac{2\pi}{\hbar}\left\vert\langle\psi_T\vert H'\vert\psi_{ch}\rangle\right\vert^2 \rho(E) $$

$$ \left\vert\langle\psi_T\vert H'\vert\psi_{ch}\rangle\right\vert^2 \propto e^{-2\kappa x_T} $$

---

<!--pan_doc:

If we put the numbers in correctly, then we can see from the table below that the lifetime has a huge variation with distance. 
Move the trap by 1 nanometer, and you change the lifetime by orders of magnitude. 

-->

$$ \tau = \tau_0 e^{x_T/\lambda}, \quad \lambda = \frac{1}{2\kappa} \approx 0.08 \text{ nm} $$


---


| Trap depth | $\tau$ ($\tau_0$ = 0.1 ns) |
|:----------:|:--------------------------:|
| 0 nm       | 0.1 ns                     |
| 1 nm       | 40 µs                      |
| 2 nm       | 13 s                       |
| 3 nm       | 2 months                   |


<!--pan_doc: 
 
I find this amazing. It's one of the few phenomena where we, on human timescales, can observe quantum physics directly!
 
-->

---

## The jump 

<!--pan_doc:

Imagine one of our electrons jumps into one of the available states. It creates an ionized atom, maybe an oxygen ion, or a silicon ion.
The fact that there is one more electron in that region changes the fields, and how the atoms share electrons. As a result, 
we can imagine that the atoms actually move a bit, or at least, that the electron orbitals move a bit. In Figure 7 we can see an illustration.

The figure has one curve for the empty trap, and one for the full trap. The horizontal
axis is where the atoms sit, and the vertical axis is the total energy. 

-->

![inline](../media/rtsq_ccd_tikz.pdf)

<!--pan_doc:
<sub>Figure 7: Total energy against the position of the atoms, with the trap empty (blue) and full (red). The electron can only hop where the curves cross</sub>

The electron can only hop where the two curves cross, and the atoms only get there
when heat shakes them. The wait grows as $e^{E_B/kT}$, the same form as the Fermi-Dirac statistics we saw in the refresher chapter,
so a trap should switch faster on a warm chip [@henry77].

-->

---

## What one trap looks like

<!--pan_doc:

Figure 8 shows sixty seconds from the temperature sensor from group 6 in 2025. The temperature was held still, so
the reading should be one flat, noisy line. Notice that sometimes the temperature appears to jump.

-->

![fit](../media/jnwtt_rts_tikz.pdf)

<!--pan_doc:
<sub>Figure 8: Sixty seconds of the GR06 temperature sensor from the measurement chapter, slow drift removed. The reading drops by about 0.6 K, stays there a second or two, and returns</sub>

The reading has two levels, because one trap in one transistor is either empty or
full.

Ralls and colleagues saw the same thing in the drain current of small MOSFETs in
1984 [@ralls84]. It has multiple names: random telegraph noise, popcorn noise, and
burst noise.

-->

---

## Warm traps are fast

<!--pan_doc:

An electron needs energy to get out of the trap and back to the
conduction band, and a warm chip has a higher probability for state transition, as set by
Fermi-Dirac. The atoms must also move, and that is the barrier $E_B$. Both go as $e^{-E/kT}$, so the trap
should be slower on a cold chip.

Figure 9 tests that. It shows how long the trap stays in the low state, on a log
axis, with the cold chip to the right. 

-->

![fit](../media/jnwtt_rts_life_tikz.pdf)

<!--pan_doc:
<sub>Figure 9: The GR06 trap's mean time in the low state against inverse thermal energy. The line is an Arrhenius law with an activation energy of 226 meV</sub>

The points scatter, but they do rise. With tunnelling alone the line would be almost flat.
The slope is an energy, 226 meV, but it's the sum of Fermi-Dirac and atoms moving, and one line can't tell us how much
is the electron and how much is the atoms.


-->

---

## A trap is one state

<!--pan_doc:

How often is the trap full? We've met that question before. In the diode chapter we used the
Fermi-Dirac distribution to find the intrinsic carriers in silicon. Fermi-Dirac gave the probability that an electron
has enough energy to be in a state in the conduction band. A trap is the same thing, except
it's not a band, it's a single state with an energy $E_T$. 

Compare the equation with the one in the diode chapter. The only new thing is $g$.

-->

$$ p = \frac{1}{1 + \frac{1}{g}e^{(E_T - E_F)/kT}}, \quad g = 2 $$

<!--pan_doc:

Here $p$ is the probability that the trap is full. The $g = 2$ is there because an empty trap
can take an electron of either spin, but once it has one, there is no room for the other electron.

-->

---

<!--pan_doc:

Figure 10 is the band diagram from the MOSFET chapter, with the gate to the left, and three
traps in the oxide. The gate voltage has bent the bands in the silicon down close to the oxide, creating a channel.
The location of the trap in relation to the Fermi-level control the capture and release of the trap. At the Fermi-level the
mean time to capture and release of an electron is equal.

-->

![fit](../media/noise_trap_fermi_tikz.pdf)

<!--pan_doc:
<sub>Figure 10: Three traps in the oxide of a MOSFET with a gate voltage applied, the Fermi-Dirac distribution on the same energy axis, and each trap over time, where high is full. The arrows are one capture and one release. Not to scale, and drawn without $g$</sub>

Each trap has its own statistics. The one above the Fermi level lets go of the electron almost
at once, so it's nearly always empty. The one below holds on for a long time, so it's nearly
always full.  The step is just as high for
all three.

-->

---

## Capture and release

<!--pan_doc:

On average the trap waits a time $\tau_c$ to capture an electron, and a time $\tau_e$ to release
an electron. The release time depends on the energy difference between the conduction band and the trap.
The capture time does not, since the electron falls down into the trap, and that takes no energy. It depends on how many
electrons there are in the conduction band, and that is set by the distance to the Fermi level.

The energy the electron loses in the fall turns into heat. When it's captured, the atoms around the trap
move to their new position, overshoot, and shake. The vibrations spread out in the oxide and the silicon. To
get out again, the electron must get the energy back, also from heat.

-->

$$ \frac{1}{\tau_c} \propto \underbrace{e^{-(E_C - E_F)/kT}}_{\text{electrons in the band}}, \quad \frac{1}{\tau_e} \propto \frac{1}{g}\underbrace{e^{-(E_C - E_T)/kT}}_{\text{energy to get out}} $$

<!--pan_doc:

Divide one by the other. 

-->

$$ \frac{\tau_c}{\tau_e} = \frac{1}{g}e^{(E_T - E_F)/kT} = \frac{1-p}{p} $$

<!--pan_doc:

$E_C$ is gone, and we're back at Fermi-Dirac. The capture does not depend on the energy of the trap,
only the release does. The ratio tells us how far the trap is from the Fermi level.

Why can't the trap take an electron from the valence band? It can, and there are plenty of
electrons there. But in an NMOS the traps we see are close to the conduction band, and the
valence band is about 1 eV below. That is 40 $kT$, and $e^{-40}$ is close to never. In a PMOS
it's the other way around. The traps are close to the valence band, and trade electrons with that.
When an electron jumps from the valence band to the trap, it leaves a hole behind, and we say
that the trap released a hole.

Fermi-Dirac only gives the ratio. It does not say if the times are microseconds or seconds. That
comes from how deep in the oxide the trap sits, and from the barrier $E_B$ in Figure 7. Both slow
down the capture and the release by the same factor, so they cancel in the ratio.

The gate voltage moves $E_T$ past $E_F$, as we'll see later. Kirton and Uren used that to measure how
deep individual traps are [@kirton89].

-->

---

## Two levels, two Gaussians

<!--pan_doc:

Many small noise sources should according to the central limit theorem add up to
a Gaussian, so we'd expect one hump. A trap, however, gives two humps, one for each level, and
the taller hump is where it spends most of its time. Figure 11 is the histogram of two
hours of GR06. If you suspect a trap in a noisy signal, plot the histogram first.

-->

![inline fit](../media/jnwtt_trap_long_hist_tikz.pdf)

<!--pan_doc:
<sub>Figure 11: Two hours of the GR06 reading. The dashed line is two Gaussians 534 mK apart, weighted 72 % and 28 % by the time spent at each level</sub>



-->

---

## Two levels, one Lorentzian

<!--pan_doc:

The chance that a trap lets go in the next
millisecond does not depend on how long it has held. From that, Machlup worked out
the spectrum in 1954 [@machlup54]. The spectrum needs three numbers, the step $\Delta x$ and
the two mean times. The step is in the unit of the signal $x(t)$. It can be a current, a voltage, or
a temperature, or whatever.

-->

$$ S_x(f) = \frac{4\,\Delta x^2}{(\tau_c+\tau_e)\left[\left(\frac{1}{\tau_c}+\frac{1}{\tau_e}\right)^2 + (2\pi f)^2\right]} $$

<!--pan_doc:

At low frequency the first term wins, and the spectrum is
flat. At high frequency the second term wins, and the spectrum falls as $1/f^2$. The
corner is where the two are equal.

-->

$$ f_0 = \frac{1}{2\pi}\left(\frac{1}{\tau_c}+\frac{1}{\tau_e}\right) $$

<!--pan_doc:

This shape is called a Lorentzian.

-->

---

<!--pan_doc:

For GR06 the signal is the temperature reading. The step is 534 mK, and the mean times are 3.7 s and 1.4 s, which puts the
corner at 0.15 Hz. The dashed line in Figure 12 is the equation with those three
numbers. We can see the model closely matches the measured spectrum.
slope.

-->

![fit](../media/jnwtt_trap_long_psd_tikz.pdf)

<!--pan_doc:
<sub>Figure 12: The spectrum of the same two hours. The dashed line is the Lorentzian with the measured step and times, not a fit. Slow temperature drift dominates at the lowest frequencies, and the rest of the sensor's noise above 1 Hz</sub>

-->

---

## How big is one step?

<!--pan_doc:

One electron in the oxide moves the threshold voltage, but by how much? Think of the gate and
the channel as the two plates of a capacitor, $C = C_{ox}WL$. The trapped electron is a
charge $q$ on the channel side, and the gate must supply just as much extra charge to get
the same inversion level back. A charge on a capacitor is a voltage, so the shift is $q/C$.

-->

$$ \Delta V_T = \frac{q}{C} = \frac{q}{C_{ox}WL} $$

<!--pan_doc:

The only thing we can choose is the area. In a 1 µm x 1 µm transistor one electron is
19 µV. In a minimum-size transistor it is 305 µV.

That is for a trap at the interface. Deeper in the oxide the trap is closer to the gate,
and counts less. In a PMOS the trap captures a hole, but the charge is just as big.

Measured steps can be several times larger. The current does not flow evenly
across the channel, and a trap on a busy path blocks more than its share
[@hung90].

-->

---

## How many traps?

<!--pan_doc:

The other question is how many traps a transistor has. The oxide has a trap density $N_t$,
the number of traps per volume and per energy. So we need a volume and an energy.

The energy is about $kT$, since only traps that close to the Fermi level switch. The volume is
the gate area times a depth. The depth decides how fast a trap is, so let's count only the
traps in one decade of time, say the ones that wait between 1 s and 10 s. They sit in a layer
$\lambda \ln 10$ thick, about 0.2 nm. 

-->

$$ N \approx N_t \cdot \underbrace{kT}_{\text{energy}} \cdot \underbrace{WL}_{\text{area}} \cdot \underbrace{\lambda \ln 10}_{\text{depth}} $$

---

<!--pan_doc:

The table has the size of the step, and the number of traps, for three transistors. 

-->

| W x L             | One step, $\Delta V_T$ | Traps per decade |
|:-----------------:|:----------------------:|:----------------:|
| 0.42 µm x 0.15 µm | 305 µV                 | 0.15             |
| 1 µm x 1 µm       | 19 µV                  | 2.4              |
| 10 µm x 10 µm     | 0.19 µV                | 240              |

<sub>sky130 nfet_01v8: $C_{ox}$ = 8.3 fF/µm², $N_t = 4 \times 10^{17}$ cm$^{-3}$eV$^{-1}$, $\lambda$ = 0.1 nm, $kT$ = 26 meV</sub>

<!--pan_doc:

A large transistor has many traps, but you'd never notice one of them. A small transistor
has few traps, but large steps. With 0.15 traps per decade, most small transistors have no
trap there at all, and about one in seven has one.

So the noise of a small transistor is a lottery. Most are quiet, some are terrible,
and it varies from device to device like mismatch does.

-->

---

## The gate voltage changes the timing

<!--pan_doc:

The gate voltage does not remove the trap, and the step is just as high. What changes is how long
the trap waits, because the gate voltage bends the bands.

Figure 13 is the same trap at two gate voltages. The trap has a fixed energy compared to the oxide
around it, so the red arrow, from the edge of the oxide band to the trap, is just as long in both. But the
gate voltage pulls the whole oxide down. It follows the bands at the surface of the silicon, and it
tilts, since some of the voltage is over the oxide. The Fermi level is set by the bulk of the
silicon, and stays. Look at where the trap is compared to the Fermi level.

-->

![fit](../media/noise_trap_gate_tikz.pdf)

<!--pan_doc:
<sub>Figure 13: One trap at a low and at a high gate voltage. The red arrow is equally long in both. The trace below is the trap over time, where high is full. Not to scale</sub>

At the low voltage the trap is above the Fermi level, and nearly always empty. There are few
electrons at the surface, so it waits a long time to capture one. At the high voltage the
trap is below the Fermi level, and nearly always full. There are many electrons to capture, and the
step back up to the conduction band is larger, so it takes longer to release one.

-->

---

<!--pan_doc:

Figure 14 shows the two times for one trap, against the gate voltage. The time it's empty is in
blue, and the time it's full is in red. Look at how far apart the two lines are at each end.

-->

![fit](../media/rts_activity_tikz.pdf)

<!--pan_doc:
<sub>Figure 14: How long one trap waits to capture an electron, and to let it go, against the gate voltage of a simulated sky130 nfet</sub>

Where the lines cross, the trap is full half the time. At the ends it's nearly always empty, or
nearly always full, and the steps are rare. 
-->

---

## Does inversion matter?

<!--pan_doc:

We know the step as a voltage at the gate, $\Delta V_T$. The transistor turns it into a step
in the current through $g_m$. Divide by $I_D$ to see how large that is compared to the
current.

-->

$$ \Delta I_D = g_m \Delta V_T \quad \Rightarrow \quad \frac{\Delta I_D}{I_D} = \frac{g_m}{I_D}\Delta V_T $$

<!--pan_doc:

So the same electron gives a larger relative step in weak inversion, where $g_m/I_D$ is high.

There is one more effect. The trapped electron is a charge that the other electrons scatter
off, so they slow down, and the current drops a bit more [@hung90]. It's a small part of the
step in weak inversion, but it matters in strong inversion.

-->

---

<!--pan_doc:

Figure 15 includes both effects. The top plot is the step in the current. The bottom plot is
the voltage at the gate that would give the same step. Strong inversion is to the left, and weak
inversion to the right.

-->

![fit](../media/rts_inversion_tikz.pdf)

<!--pan_doc:
<sub>Figure 15: The step from one electron in a 1 µm x 1 µm sky130 nfet, against $g_m/I_D$. Top: relative to the drain current. Bottom: as a voltage at the gate. The dashed lines leave out the scattering, and the size of it is an assumed order of magnitude</sub>

Go from $g_m/I_D$ = 5 to 25, and the step in the current grows from 146 ppm to 530 ppm. The
step at the gate shrinks from 29 µV to 21 µV. So yes, inversion matters, mostly for the current.

-->

---

## Is there an optimal $g_m/I_D$?

<!--pan_doc:

The two plots go in opposite directions, so it depends on what the transistor does. Find the
job in the first column of the table, and the best choice in the last.

-->

| The transistor | We care about | Best choice |
|:------|:-------|:-------|
| Current mirror | The current, $\Delta I_D/I_D$ | Strong inversion |
| Input pair | The gate voltage, $\Delta V_G$ | Moderate or weak inversion |
| Both | $\Delta V_T = q/(C_{ox}WL)$ | Large area |

<!--pan_doc:

Run current mirrors as far into strong inversion as headroom allows, and input pairs
in moderate inversion. It's the same rule as for mismatch, for the same reason.

Area matters more than bias. $g_m/I_D$ changes the step by a factor of a few, while
the step falls as $1/WL$.

-->

---

#[fit] Which transistor in GR06?

---

## How GR06 works

<!--pan_doc:

One of the transistors in GR06 has the trap, but which one? To find it, we need to know
how the sensor works.

A current $I$, proportional to temperature, charges a capacitor $C$. A comparator trips
when the voltage reaches $V_{ref}$, which is a third of the supply. The time that takes
is the pulse width $t$, and that's what we measure.

Figure 16 is the block diagram, with the waveforms below. Start at the reset, which
empties the capacitor. When it lets go, the pulse starts, and $V_C$ ramps up. Look for what ends the
pulse.

-->

![fit](../media/noise_gr06_block_tikz.pdf)

<!--pan_doc:
<sub>Figure 16: Block diagram of GR06, with the waveforms below. The red numbers are what could make the pulse width step: 1 is the supply, 2 is the comparator, and 3 is the current. The time is not to scale</sub>

The pulse ends when $V_C$ reaches $V_{ref}$. The current makes the voltage on the capacitor grow
at a rate $I/C$, so the time to get there is

-->

---

$$ t = \frac{C V_{ref}}{I} \approx 7.1 \text{ µs}, \quad V_{ref} = \frac{V_{DD}}{3} $$

<!--pan_doc:

A higher temperature gives a larger current, and a shorter pulse.

Now we have the suspects, the red numbers in Figure 16. If $t$ steps, it's because of the supply that sets
$V_{ref}$, the comparator that decides when we have reached $V_{ref}$, or the current
$I$. The step we're looking for is 0.53 K, which is 1760 ppm of the pulse width.

Let's take the suspects one at a time.

-->

---

## It's not the supply

<!--pan_doc:

GR07 is another sensor on the same chip, with the same supply. If the supply made GR06
step, then GR07 would have to step at the same time, by $-1763$ ppm. Figure 17 shows
both sensors during the same minute. Look for steps in the lower plot that line up with
the ones in the upper plot.

-->

![inline fit](../media/jnwtt_trap_supply_tikz.pdf)

<!--pan_doc:
<sub>Figure 17: One minute of GR06 and GR07, recorded together on the same die, as fractional deviations on the same scale</sub>

There are none. GR07 moves $-11 \pm 12$ ppm when GR06 steps, so it's not the supply.

-->

---

## It's most likely the current

<!--pan_doc:

That leaves the comparator and the current. The table takes one transistor at a time,
puts one electron in its oxide, and lists how much the pulse width moves, from hand
calculation and ngspice. The current has two rows: the core makes the current, and the
mirrors copy it to the capacitor. Compare the last column with the measured step in the bottom
row.

-->

| Device | W/L [µm] | $\Delta V_T$, one electron | $\Delta t/t$ |
|:------|:-------:|:-------:|:-------:|
| Comparator input pair | 4 x 3.2/0.94 | 1.6 µV | 3 ppm |
| Comparator load | 3.2/0.94 | 6.4 µV | 11 ppm |
| Reset switch, off leakage | 1.92/0.22 | 46 µV | < 1 ppm |
| Current core | 3.2/0.94 | 6.4 µV | 27-150 ppm |
| Current mirrors | 3.2/0.94 | 6.4 µV | 12-155 ppm |
| **Measured** | | | **1760 ppm** |

<!--pan_doc:

The comparator noise is more than a hundred times too small. The best candidates in the
current path are eleven times too small, which is possible if the trap sits on a busy
path.

Temperature points the same way. The step falls from about 2500 ppm at 5 °C to
1750 ppm at 45 °C. A step in a weak inversion current should fall with temperature,
while a step in the comparator should not.

We can't say which transistor it is. But the current path is built from small
transistors in weak inversion, and that is the worst choice for a current. As such, evidence point to the current,
but it's hard to prove. 

-->

---

#[fit] Many traps

---

<!--pan_doc:

What happens when a transistor has many traps? McWhorter spread them evenly through the
oxide [@mcwhorter57]. The wait is exponential in depth, so an even spread in depth gives
as many traps per decade around a microsecond as around a second. That's the first
equation below.

The second equation adds up the Lorentzians from all the traps. The $\tau$ on top cancels
the $\tau$ below, and what's left is the same arctan integral as for $kT/C$, with
$u = 2\pi f\tau$. 

-->

$$ \tau = \tau_0 e^{x/\lambda} \Rightarrow dx = \lambda\frac{d\tau}{\tau} $$

$$ S(f) \propto \int_0^\infty \frac{\tau}{1 + (2\pi f\tau)^2}\frac{d\tau}{\tau} = \frac{1}{2\pi f}\cdot\frac{\pi}{2} = \frac{1}{4f} $$

<!--pan_doc:

A real oxide does not have traps with every time constant from zero to infinity, so this
holds for frequencies between the slowest and the fastest trap. The sum is $1/f$, and that is flicker noise.

Flicker noise is directly linked to the trap density of the oxide interface, as such, anything that affect the trap density will affect
flicker noise. How the foundry does the processing can matter a whole lot, so different fabs will have different flicker noise.

-->

---

<!--pan_doc:

Figure 18 does the same sum numerically. The top plot is one trap in time, and the
middle plot is its spectrum. 
-->

![fit](../media/rts_noise_tikz.pdf)

<!--pan_doc:
<sub>Figure 18: One simulated trap (top) has a Lorentzian spectrum (middle). Forty traps, with time constants spread evenly over three decades, add up to $1/f$ (bottom)</sub>

One trap is flat, and then falls as $1/f^2$. Forty traps fall as $1/f$ the whole way.

-->

---

## What sets the flicker noise?

<!--pan_doc:

Keep all the constants in the sum, and we get the flicker noise voltage at the gate. It's
the number of traps, times the power of one step, times the $1/f$. The power is the step
$q/(C_{ox}WL)$ squared. Look for what you, as a designer, can change.

-->

$$ S_{V_G}(f) = \underbrace{W L\, kT\, \lambda\, N_t}_{\text{traps}} \cdot \underbrace{\left(\frac{q}{C_{ox} W L}\right)^2}_{\text{one step, squared}} \cdot \frac{1}{f} = \frac{q^2\, kT\, \lambda\, N_t}{W L\, C_{ox}^2\, f} $$

<!--pan_doc:

The trap density $N_t$ is how many traps the process has. The $kT$ is how close to the
Fermi level a trap must be to switch, and $\lambda$ is how far the electron tunnels. You
can't do much about those, but you can protect your circuit so traps are not introduced during metalization.

The area you control. The number of traps grows with $WL$, but the power of each step
falls as $1/(WL)^2$. What's left is $1/WL$.

The $C_{ox}$ is squared because the step is squared, and there is no $C_{ox}$ in the number
of traps to cancel one of them. In the MOSFET chapter the flicker noise was $K_f/(WLC_{ox}f)$,
with only one $C_{ox}$. The other one is inside $K_f$.

-->

$$ S_{V_G}(f) = \frac{K_f}{W L\, C_{ox}\, f} \quad \Rightarrow \quad K_f = \frac{q^2\, kT\, \lambda\, N_t}{C_{ox}} $$

<!--pan_doc:

So $K_f$ is not only about the traps, it also depends on the thickness of the oxide.

A PMOS is often quieter: holes see a higher barrier into the oxide, about 4.5 eV
against 3.1 eV for electrons, so their tail is shorter and fewer traps are in reach.

-->

---

## SPICE knows the average, not your trap

<!--pan_doc:

The flicker noise model in SPICE is the physics of this chapter [@hung90] [@bsim]. In
sky130's model card, the parameter NOIA is the trap density $N_t$. It's
$4 \times 10^{17}$ cm$^{-3}$eV$^{-1}$ for the nfet, and $2.4 \times 10^{17}$ for the
pfet.

A density is an average, so SPICE gives us the noise of an average transistor. The
table compares that with GR06. The first two rows are the noise, and the last row is
the size of the step from one trap.

-->

| GR06 | ngspice | Measured |
|:------|:-------:|:-------:|
| Noise at 1 Hz [K²/Hz] | 0.022 | 0.009 |
| Noise at 10 Hz [K²/Hz] | 0.0028 | 0.0008 |
| Step [ppm] | 84 to 135 rms | 1760 |

<!--pan_doc:

SPICE predicts two to four times more noise than we measure at 1 Hz and 10 Hz. But it
does not know that this chip has a trap with a step more than ten times the typical one.

To see a trap in a transient simulation, you must add it yourself. In ngspice
[@ngspice], put a source with `trnoise(0 10m 0 0 92u 3.7 1.4)` in series with the gate
of a mirror transistor. It steps by 92 µV, with the mean times we measured.

-->

---

#[fit] Noise strategies

<!--pan_doc:

We know where the noise comes from. What do we do about it? Every noise has its own
cure, and every cure costs something: current, area, time, or complexity.

-->

---

## First, find out which noise you have

<!--pan_doc:

The input transistor of an amplifier has both thermal and flicker noise. The equation
below is the sum, seen from the gate. The first term is thermal noise, the same at all
frequencies. The second is flicker noise, and it grows towards low frequency. Ask which
term is largest where your signal is.

-->

$$ S_{V_G}(f) = \frac{4kT\gamma}{g_m} + \frac{K_f}{W L C_{ox} f} $$

<!--pan_doc:

The two are equal at the corner frequency, which we found in the MOSFET chapter. If your
signal is above the corner, then more area is wasted. If it's below, then more current
is wasted.

Decide also how much noise you can live with. 

-->

---

## Thermal noise: spend current, or bandwidth

<!--pan_doc:

Send the thermal noise through a filter with a 3 dB frequency $f_0$. The total noise is
the spectral density times the noise bandwidth from Figure 1. Look for the two things you
can change.

-->

$$ \overline{v_n^2} = \frac{4kT\gamma}{g_m} \cdot \frac{\pi}{2} f_0 $$

<!--pan_doc:

The first is $g_m$. Twice the current at the same $g_m/I_D$ gives half the noise power.
Friis tells us where to spend it, in the first stage.

The second is $f_0$. Bandwidth your signal doesn't need only lets in noise.

In a sampled system the noise is $kT/C$, and there the only cure is a larger
capacitor. A 1 pF capacitor has 64 µV of noise. Each extra bit needs half the noise
voltage, and that is four times the capacitor.

-->

---

## Averaging works on white noise

<!--pan_doc:

Averaging is a filter that only costs time. Take many samples, and use the mean. Figure 19
shows white noise and flicker noise in grey, with the same rms value. The thick line is the
average of every 100 samples. In a circuit without noise it would be a straight line. 

-->

![fit](../media/noise_average_tikz.pdf)

<!--pan_doc:
<sub>Figure 19: Simulated white noise and flicker noise. Grey is the samples, and the thick line is the average of every 100 samples</sub>

White noise is just as often too high as too low, so it cancels in the average. The noise
falls as one over the square root of the number of samples, so 100 samples give
ten times less noise.

Flicker noise is slow. Most of the samples in one average are too high, or too low, together, so there is
little to cancel. The average still has about 70 % of the noise. It does not help to average longer,
since there is always a trap slow enough to change between one average and the next.

So average until you reach the flicker noise, and then stop. To get further, we must do
something about the flicker noise itself.

-->

---

## Allan deviation: when to stop averaging

<!--pan_doc:

How long should we average? Take the average over a time $\tau$, and then one more right after. If
averaging helps, then the two should be closer the longer we average. The Allan deviation $\sigma_A$ is
how much they differ. It's used for oscillators and clocks, but it works for any signal.

-->

$$ \sigma_A^2(\tau) = \frac{1}{2}\overline{\left(\bar{x}_{k+1} - \bar{x}_k\right)^2} $$

<!--pan_doc:

Here $\bar{x}_k$ is average number $k$. The half is there since the noise of two averages adds up, and we want
the noise of one. White noise falls as $1/\sqrt{\tau}$, and flicker noise is flat.

-->

---

<!--pan_doc:

Figure 20 is the Allan deviation of GR06 and GR07. GR06 makes one pulse at a time, and the first point is the noise
of a single pulse. GR07 is an oscillator, with a frequency proportional to temperature. The trap in GR06 comes and goes, so
there is one curve with it, and one without. The dashed line is what we'd get with only white noise. Look for
where the curves leave it, and for the bumps.

-->

![fit](../media/jnwtt_allan_long_tikz.pdf)

<!--pan_doc:
<sub>Figure 20: Measured Allan deviation of GR06 with the trap, GR06 when the trap is quiet, and GR07. The dashed line is the noise of one GR06 pulse, divided by the square root of the number of pulses</sub>

One pulse has 610 mK of noise. For the first few milliseconds GR06 follows the dashed line, so the noise is white, and
averaging works. With only white noise, 10 s of averaging would give 3 mK. We get 34 mK without the trap, and an hour
of averaging only gets us to about 25 mK.

So white noise matters if we need a fast reading. If we have time to average, it's the flicker noise that
decides how good the sensor can be.

With the trap there is a bump, about 160 mK at 2 s. Averages much shorter than the trap's mean times see the
trap in one state, and much longer averages see many jumps, which cancel. In between, one average
can be mostly high, and the next mostly low.

When the trap is quiet there is still a small bump, about 100 mK between 20 ms and 50 ms. Flicker noise alone would
be flat. The bump fits a second trap, about fifty times faster than the first.

GR07 makes almost a million periods per second, so the white noise is gone before the first point, and the
rest is flat. How high it is depends on the temperature, since each period must be a whole number of clock
cycles, see [Measured Silicon](/aic2027/measured_silicon). In December we got about 55 mK. On an evening in
August, two degrees warmer, we got 27 mK.

Could the slow noise be the room, and not the sensors? The two sensors are on the same chip, so a change in the room
would move both. In the two hours we measured them together, they did not follow each other.

-->

---

## Flicker noise: move the signal

<!--pan_doc:

The first cure is area, and the next is to choose a PMOS. If that's not enough, remember
that flicker noise lives at low frequency, and the signal doesn't have to. Move the signal to a higher frequency before the
amplifier, and move it back afterwards. That is chopping [@enz96].

Figure 21 shows a chopper amplifier. Each chopper swaps the two wires back and forth at
$f_{chop}$. Follow the signal, in blue, through the four spectra. Notice where the flicker
noise, in red, comes in, and where it ends up.

-->

![fit](../media/noise_chop_ckt_tikz.pdf)

<!--pan_doc:
<sub>Figure 21: A chopper amplifier. The solid and dashed wires in a chopper are the two halves of the clock period. The spectra are at the input, after the first chopper, after the amplifier, and after the second chopper</sub>

The signal goes through both choppers, up and back down again. The flicker noise only goes
through the last one, so it's moved up to $f_{chop}$, where the low pass filter removes it.
The offset of the amplifier goes the same way.

-->

---

<!--pan_doc:

Figure 22 shows the noise of an amplifier with a corner at 10 kHz, before and after
chopping at 100 kHz. Look at 1 kHz, and then look for where the noise went.

-->

![fit](../media/noise_chop_tikz.pdf)

<!--pan_doc:
<sub>Figure 22: Simulated amplifier noise relative to the white noise, with and without chopping at 100 kHz</sub>

At 1 kHz the noise falls from 9.4 to 1.05 times the white noise. The flicker noise sits at
100 kHz, and at the odd harmonics.

Chop above the corner frequency, otherwise the signal lands in flicker noise again. The
cost is a ripple at $f_{chop}$, and charge injection from the switches.

-->

---

## Flicker noise: store it, and subtract it

<!--pan_doc:

Flicker noise is slow. If we measure it now, it is almost the same a moment later, so we
can subtract it. That is autozeroing.

Figure 23 shows how. A switch is closed in the phase it's labelled with. The noise of the
amplifier is drawn as the source $v_n$. Work out the voltage across the capacitor in phase
1, and then see what it does in phase 2.

-->

![fit](../media/noise_az_tikz.pdf)

<!--pan_doc:
<sub>Figure 23: An autozeroed amplifier. Offset and slow noise are drawn as one source, in red</sub>

In phase 1 the amplifier is in unity gain feedback, so the inverting input sits at $v_n$,
and the capacitor stores it. In phase 2 the inverting input is at $v_i + v_n$, while the
other input is still at $v_n$. The amplifier only sees the difference, and $v_n$ is gone.

-->

---

## Correlated double sampling

<!--pan_doc:

We can also subtract after the amplifier. Take one sample with only noise, and one sample
with signal and noise. The slow noise is the same in both, it's correlated, so it
disappears in the difference. Follow the two paths in Figure 24.

-->

![fit](../media/noise_cds_tikz.pdf)

<!--pan_doc:
<sub>Figure 24: Correlated double sampling. The input is grounded in phase 1, and connected to the signal in phase 2</sub>
-->

---

<!--pan_doc:

How well does it work? If the two samples are a time $T$ apart, then the noise in the
difference is the noise of the amplifier times the factor below. Look at what the
sine does at low frequency, and at its largest.

-->

$$ S_{out}(f) = 4\sin^2(\pi f T)\, S_n(f) $$

<!--pan_doc:

At low frequency the sine goes to zero, and it takes the offset and the flicker noise with
it. But the factor is 2 on average, since white noise is not correlated between the two
samples. We remove the flicker noise, and pay with twice the white noise power.

Autozeroing has the same problem, since the capacitor also stores a sample of the fast noise.
Chopping does not sample the noise. That's why we chop when we need the lowest noise, and use
autozeroing or correlated double sampling when the circuit is sampled anyway [@enz96].

-->

---

## Burst noise: rotate the transistors

<!--pan_doc:

Burst noise is hard to plan for, since we don't know which transistor gets the trap. Use
more area where it matters, and look at the histogram when the chip comes back. Look at more
than one chip.

If one bad transistor can ruin the circuit, then don't let it sit in the same place. Figure
25 shows a current mirror with four equal transistors. Three carry the input current, and
one carries the output current. The switches take turns on which one it is. Think about
what the bad transistor, in red, does to the output in each of the four turns.

-->

![fit](../media/noise_dem_tikz.pdf)

<!--pan_doc:
<sub>Figure 25: A current mirror that rotates its transistors. The one with the trap is the output transistor in this turn</sub>

Assume the trap makes the current in the red transistor a bit too large. When it's the output
transistor, the output is too large. In the other three turns it's on the input side, and the
output is a third as much too small. Over four turns the error cancels. This is dynamic
element matching [@plassche76], and it works on mismatch too.

The rotation must be faster than the trap. The trap in GR06 waits for seconds, so that would
have been easy.

-->

---

## Which strategy?

<!--pan_doc:

The table sums it up. Find your noise to the left, and check that you can afford the
last column.

-->

| Your noise | What helps | What it costs |
|:------|:-------|:-------|
| Thermal, in an amplifier | More current in the first stage, less bandwidth | Power, speed |
| Thermal, in a sampled circuit | Larger capacitor | Area, power |
| Flicker | More area, PMOS | Area, input capacitance |
| Flicker, below the corner | Chopping | Ripple, a filter |
| Flicker, in a sampled circuit | Autozeroing, correlated double sampling | Twice the white noise, a clock phase |
| Burst | More area, rotate the transistors | Area, switches |

<!--pan_doc:

Start at the simple end. Current and area always work. Switches make a new set of problems, so
use them when you must.


-->

---

<!--pan_skip:-->

#[fit] Thanks!

--- 

<!--pan_doc:

# Summary

Noise is random. Describe the amplitude by its distribution, usually Gaussian, and the
power by its spectral density. Integrate the density over the band you keep, and you
have the power your signal must beat. Uncorrelated sources add in power, and with gain
up front, only the noise of the first stage matters.

Thermal noise is $4kTR$ below 6 THz. In weak inversion, the transistor has shot noise,
$2qI$.

One trap in the oxide gives burst noise, with two levels and a Lorentzian spectrum. Many
traps give flicker noise, $1/f$. Small transistors have few traps with large steps, so
their noise varies from device to device.

Spend current on thermal noise, and area on flicker noise. If that's not enough, chop, or
store the noise and subtract it.

SPICE knows the average trap density, not the trap on your chip.



# Would you like to know more?



The classic on noise in solid state devices, still the reference [@ziel]

Friis' original, short and still the clearest statement of why the first stage decides the noise figure [@friis]

Chapter-length treatments of circuit noise, either of which will do [@razavi] [@johns]

The autocorrelation and the spectral density, from the source [@einstein14], and thermal noise from Planck, in the original [@nyquist28]

The review of individual traps in MOSFETs, and the place to start [@kirton89]

The first clear observation of single traps in silicon inversion layers [@ralls84]

The tunnelling model of $1/f$ noise [@mcwhorter57], and the spectrum of a two-state signal [@machlup54]

Multiphonon capture, the reason traps are thermally activated [@henry77]

Number and mobility fluctuation combined into one flicker noise model [@hung90]

Chopping, autozeroing and correlated double sampling, all in one paper [@enz96]

What plasma does to a gate oxide, and why the gate needs a diode [@cheung01]

Dirac's golden rule [@dirac27]. The equation all of this physics comes from is the QED Lagrangian at the top of this chapter

A curiosity: the trapped electron has a spin, and with microwaves at its resonance it can be read out through the drain current of one transistor [@xiao04]

-->
