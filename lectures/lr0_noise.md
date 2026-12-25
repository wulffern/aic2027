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

24 bits at 5 V full scale: $\frac{5 V}{2^{24}} \approx$ 298 nV, the noise of 50 $\Omega$ in 96 kHz

$$ SNR = 6.02 \cdot B + 1.76 \text{ dB} = 146 \text{ dB at } B = 24 $$

The best DAC of 2005: 120 dB, about 19.6 bits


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

The mean square of x(t) defined as
-->

$$\overline{x^2(t)} =\lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ x^2(t) dt} \tag{2}$$
<!--pan_doc:

The variance of x(t) defined as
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
this chapter we will use $\overline{e_n^2}$ for average power when we talk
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
$\tau=0$ while $\sin(\omega \tau)$ is asymmetric around $\tau = 0$.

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

$$\overline{x^2(t)} = \int{S_y(f)df} = D_v\int{\vert H(f)\vert ^2 df} = D_v f_x$$

, where $f_x$ is what we call the noise bandwidth. 

For a single time
constant RC network the noise bandwidth is equal to

-->

$$f_x = \frac{\pi f_0}{2} = \frac{1}{4 R C}$$
<!--pan_doc:

where $f_x$ is the noise
bandwidth and $f_0$ is the 3dB frequency.

If $S_x(f)$ is the thermal noise source and $H(f)$ is a standard low
pass filter, then (8) tells us that the output spectral density is shaped by $H(f)$. At frequencies above the
3 dB frequency $f_0$ of $H(f)$ we expect the root power spectral density to fall by
20 dB per decade.

In a RC circuit, or indeed in a switched capacitor circuit, then

--> 

--- 

$$ \overline{v^2} = \int_0^\infty \frac{4kTR}{1+(2\pi fRC)^2}\,df = \frac{kT}{C} $$

<!--pan_doc:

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

The weight $N_0$ has unit $V^2/Hz$, since $\delta(\tau)$ has unit $1/s$. It is
not the mean square: for ideal white noise the mean square is infinite.

-->

---

<!--pan_doc:

The reason being that in a true random process $x(t)$ is uncorrelated
with $x(t + \tau )$ for any $\tau \neq 0$. If we use (6) we see
that

-->

---

$$\int{\delta(\tau)e^{-j 2 \pi f \tau} d\tau} = e^0 = 1$$

$$\begin{aligned}
  S_x(f) &=\: 2\int_{-\infty}^{\infty}{N_0\delta(\tau)e^{-j 2 \pi f \tau} d\tau} \\
&=\:2N_0 \int_{-\infty}^{\infty}{\delta(\tau)e^{-j 2 \pi f \tau}
    d\tau} \\
&= 2N_0
\end{aligned}$$



<!--pan_doc:

This means
that the power spectral density of a white noise source is flat, or in
other words, the same for all frequencies.
-->

---

<!--pan_doc:

> Maybe you think "but that can't be true, then the power of the noise would be infinite, since the 
> area under a flat spectral density would be infinite", and you'd be right. It's not entirely true. Quantum mechanics 
> does step in at multiple terahertz and start to roll off the spectrum. We'll see that later. 

-->




# Summing noise sources

<!--pan_doc:
Summing noise sources is usually trivial, but we need to know why and
when it is not. If we write the time dependent noise signals as
-->

$$v_{tot}^2(t) = (v_1(t) + v_2(t))^2 = v_1^2(t) + 2v_1(t)v_2(t) + v_2^2(t)$$
<!--pan_doc:

The average power is defined as
-->

$$\begin{aligned}
  \overline{e_{tot}^2} &= \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ v_{tot}^2(t) dt} \\
&= \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ v_1^2(t) dt} \\
&+  \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ v_2^2(t) dt} \\
&+ \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ 2v_1(t)v_2(t) dt} \\
&= \overline{e_{1}^2} + \overline{e_{2}^2}
+ \lim_{T\to\infty} \frac{1}{T}\int^{+T/2}_{-T/2}{ 2v_1(t)v_2(t) dt}
\end{aligned}$$

---

<!--pan_doc:

The last term is twice the co-variance of the two signals (for zero-mean signals). The co-variance is zero if the noise sources are uncorrelated.

That's why it's common to claim that noise sources "sum as the sum of the variances", but it's only true if the 
noise sources are uncorrelated.

-->

$$\overline{e_{tot}^2} = \overline{e_{1}^2} + \overline{e_{2}^2}$$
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
    &= 10 \log\left(\frac{\overline{v_{sig}^2}}{\overline{e_{n}^2}}\right)\\
  &=  20 \log\left(\frac{v_{rms}}{\sqrt{\overline{e_{n}^2}}}\right)
\end{aligned}$$

<!--pan_doc:

Signal to Noise and Distortion (SNDR) include the harmonics and intermodulation products that
come from non-linearities in the system.

There are multiple ways to calculate SNDR and SNR. If
we don’t know the expression for $\overline{e_{n}^2}$ we can do an FFT of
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
noise figure of the system is 
-->

---

$$F = 1 + F_1 - 1 + \frac{F_2 -1}{G_{1}} +
  \frac{F_3-1}{G_{1}G_{2}} + ....$$
  
<!--pan_doc:

Here $F_i$ is the noise factors of
the individual stages and $G_i$ is the available gain of each stage.

We can rewrite as

$$F = F_1 + \sum_{i=1}^{N-1}{\frac{F_{i+1} - 1}{\prod_{k=1}^{i}{G_{k}}}}$$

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

$$R_{x1}(\tau) = \frac{1}{2\pi}\int_{-\infty}^{\infty}{S_{x1}(f)e^{j\omega\tau}dw} = \int_{-\infty}^{\infty}{S_{x1}(f)e^{j\omega\tau}df}$$

,since $dw = df dw/df = 2\pi df$. And for $S_{x2}$

$$R_{x2}(\tau) = \frac{1}{2}\int_{-\infty}^{\infty}{S_{x2}(f)e^{jw\tau}df}$$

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

$$S_{th}(f) = 4kTR$$
<!--pan_doc:

where k is Boltzmann’s constant, T the temperature in
Kelvin and R the resistance. But that is the spectral density in the
one-sided $S_{x2}$ definition. 

If we were to use the two-sided
$S_{x1}$ definition, then the spectral density of thermal noise would
be
-->

$$S_{th}(f) = 2kTR$$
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

In weak inversion, with $\gamma = n/2$ and $g_m = I_D/nV_T$

$$ 4kT\gamma g_m = 4kT\frac{n}{2}\frac{I_D}{nV_T} = 2qI_D $$

<!--pan_doc:

-->

---

#[fit] Telegraph/Burst-noise and flicker noise

<!--pan_doc: 

If you have not read the "Refresher" chapter, then I highly recommend you look
at that now. To understand the following chapters you'll need to have a mental
concept of quantum states, bonds between atoms (sharing of electrons), crystal
lattice, band structures, energy bands, bound states, Hamiltonian. 

If you can't be bothered to read another chapter first, then here's a brief. 

The states of electrons are governed by the mathematics of quantum mechanics
(QED Lagrangian). The equations tell us that around atom nucleus the electron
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

These imperfections lead to atoms that do not share their electrons orbitals with all their neighbours. 
These "unshared orbitals" are dangling states, or traps, where electrons can jump to. 

Materials are inherently neutral. There is an equal number of protons 
and electrons. If we have dangling bonds that get occupied by an electron, then the material will have a negative charge. 
A negative charge in the oxide of a NMOS transistor will increase the threshold voltage as the field between gate and source has
to increase in order to keep the same inversion level. 

To limit the number of the dangling bonds it's common to introduce hydrogen to
nullify dangling bonds. Hydrogen will share its electron with the dangling bond,
and thus the available state is no more. 
During processing, however, there are high energy steps, like plasma etch, and
plasma deposition, that can introduce charges to MOSFET gates, or high impedance nodes,
and release the hydrogen, or indeed, break the silicon oxide co-valent bonds, and create new traps.

For any critical MOSFET gate it's a good idea to have an n-diode to the
substrate. It's ok to have a reverse diode only, because both plasma etch, and
plasma deposition happen at high temperatures, and the diode leakage is larger
than the injected charges per second. For chemical mechanical
polish the potential is often negative compared to the substrate, so an n-diode
would be forward biased, and protects the gate.

-->

<!--pan_skip: -->

- A broken bond at the Si/SiO2 interface, or a defect nms into the oxide
- A bound state: $\psi_T$ localized to an atom or two
- An energy $E_T$ inside the silicon bandgap

---

## The channel electron has a tail

<!--pan_doc: 

In the MOSFET chapter we learned that the inversion layer is a thin two
dimensional sheet underneath the gate, and that the probability density of where
you'll find the electrons is the magnitude squared of the wave function,
$\vert\psi\vert^2$, as seen in Figure 1.

-->

![inline](../media/mos_2deg_tikz.pdf)

<!--pan_doc:

<sub>Figure 1: The model of the inversion layer, how it usually is drawn.</sub>

-->

---

<!--pan_doc:

Although most of the electrons are away from the surface, there is a probability
that they can jump to states inside the oxide, should there be a state to jump
to. 

The equation below describe the exponential decay of a wave function as it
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

How do I know that? 

In Figure 2 we can see how the log of probability is a
linear function of distance into the oxide and how the probability of finding an
electron decreases. 

-->

![inline fit](../media/rtsq_tunnel_tikz.pdf)

<!--pan_doc:

<sub>Figure 2: The time constant for an electron to jump into a state, should a state exist. 
</sub>
-->

---

<!--pan_doc: 
I've annotated the mean time for an electron to jump into a state,
should there be one. The mean time equation below is from Paul Dirac [@dirac27], but often referred to as Fermi's golden rule.
There is an initial state ($\psi_{ch}$), a final state ($\psi_T$), the
perturbation ($H'$) that couples them, and the density of final states
$\rho(E)$. The probability (magnitude squared of the new wavefuntion) is the previous
equation, and we can see how it falls of with $\kappa$.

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
we can imagine that the atoms actually move a bit, or at least, that the electron orbitals move a bit. In Figure 3 we can see an illustration.


-->

![inline](../media/rtsq_ccd_tikz.pdf)

<!--pan_doc:
<sub>Figure 3: The configuration coordinate diagram. The trap is empty on the blue curve and full on the red one, and the atoms around a full trap sit somewhere else. The electron can only hop where the curves cross, so it waits for a thermal fluctuation of the lattice to get there</sub>

The total energy - electron plus lattice - is a parabola in the lattice
coordinate, and there is one parabola for the empty trap and another
for the full one, shifted sideways. 

The electron cannot drop straight from one to the other. 

At a fixed lattice position the full state
costs more energy than the electron has, and the lattice cannot absorb
the difference in one go. The hop happens where the two curves cross,
and the lattice reaches the crossing only by a thermal fluctuation.

That wait is $e^{E_B/kT}$. In golden-rule language, the density of
final states $\rho(E)$ now counts lattice vibrations - phonons - and
the overlap of lattice states before and after is what makes the rate
thermally activated. Henry and Lang worked out this multiphonon capture
in 1977 [@henry77].

-->

---

## Capture and emission

<!--pan_doc:

Capture needs an electron in the channel near the trap, so its rate
grows with the inversion density $n_s$. Beyond that it is the product
of the two factors we have: tunnel to depth $x_T$, and wait for the
lattice.

-->

$$ \frac{1}{\tau_c} \propto e^{-x_T/\lambda}\, e^{-E_B/kT}\, n_s $$

$$ \frac{\tau_c}{\tau_e} = \frac{1}{g}e^{(E_T - E_F)/kT}, \quad g = 2 $$

$$ \frac{\partial \ln(\tau_c/\tau_e)}{\partial V_{GS}} = -\frac{q}{kT}\frac{x_T}{t_{ox}} $$

<!--pan_doc:



Emission is the reverse trip, and the ratio of the two is fixed by
thermal equilibrium: the trap must be occupied with the Fermi-Dirac
probability. An empty trap can accept an electron of either spin, and
a second electron costs extra Coulomb energy, so it belongs to a
different level further up. "Full" is two quantum states and "empty" is
one: that is the factor $g = 2$.

A trap only switches if $E_T$ is within a few $kT$ of $E_F$. Far below,
it is always full; far above, always empty; either way it is silent.

The gate moves $E_F$ past $E_T$. In strong inversion the surface
potential is pinned, so extra gate voltage drops across the oxide, and
a trap a fraction $x_T/t_{ox}$ of the way to the gate sees that
fraction of it. Measure $\tau_c/\tau_e$ against $V_{GS}$, and the slope
tells you how deep the trap is. Kirton and Uren made a catalogue of
traps this way [@kirton89].

-->

---

#[fit] What one trap looks like

<!--pan_doc:

So far the trap has been theory. Before we work out how big its effect
is, here is one in a chip from this course.

-->

---

![fit](../media/jnwtt_rts_tikz.pdf)

<!--pan_doc:
<sub>Figure 4: Sixty seconds of the GR06 temperature sensor from the measurement chapter, slow drift removed. The reading sits on one level, drops by about 0.6 K to another, stays a second or two, and returns</sub>

The temperature sensor's output is
not a fuzzy band but two levels, which is what a single trap would do:
empty, or full. The sensor turns currents and voltages into a
temperature reading, so the step shows up in kelvin. Whether it really
is a trap, and in which transistor, is a question we come back to once
we know how big one trap's step can be.

Ralls and colleagues first saw the same thing in the drain current of
small MOSFETs in 1984 [@ralls84]. It goes by three names: random
telegraph noise, popcorn noise, and burst noise.

-->

---

<!--pan_doc:

If the lattice has to move before the electron can, the trap should
switch faster on a warmer chip. Figure 5 measures how long the trap
stays in one state at different temperatures.

-->

![fit](../media/jnwtt_rts_life_tikz.pdf)

<!--pan_doc:
<sub>Figure 5: The GR06 trap's mean time in the low state against inverse thermal energy. A straight line is an Arrhenius law, with an activation energy of 226 meV</sub>

It does. The time the trap stays in one state
falls exponentially with temperature: a straight line against $1/kT$,
slope 226 meV. Tunnelling alone would give a time constant almost
independent of temperature. The 226 meV is the $E_B$ of Figure 3 plus
the Fermi-Dirac shift of the previous slide - the lattice has to move
before the electron can.

-->

---

## Not one Gaussian

<!--pan_doc:

The central limit theorem of the first part says that many small
independent sources add up to a Gaussian. One trap is not many sources,
so its histogram should look different. Figure 6 is the histogram of
two hours of GR06.

-->

![inline fit](../media/jnwtt_trap_long_hist_tikz.pdf)

<!--pan_doc:
<sub>Figure 6: Two hours of the GR06 reading against its slow baseline. One trap gives two Gaussians, 534 mK apart, weighted 72 % and 28 % by the time spent in each state, each as wide as the 183 mK noise inside a state. The dashed line is that sum, not a fit</sub>

The trap's amplitude has two values, and the rest of the sensor's noise blurs
each of them into a Gaussian of its own. A histogram is the quickest
test there is for a telegraph signal hiding in a noisy reading.

-->

---

## Two states, one Lorentzian

<!--pan_doc:

From here on the quantum mechanics is done, and we are back in the
statistics of the first part. A trap has two states, and the time it
spends in each is random, with means $\tau_c$ and $\tau_e$. The
autocorrelation of such a signal, and its spectrum, are below.

-->

$$ R_x(\tau) = \Delta I^2 \frac{\tau_c\tau_e}{(\tau_c + \tau_e)^2} e^{-\vert\tau\vert/\tau_{rts}}, \quad \frac{1}{\tau_{rts}} = \frac{1}{\tau_c} + \frac{1}{\tau_e} $$

$$ S_x(f) = 4\int_0^\infty R_x(\tau)\cos(\omega\tau)d\tau = \frac{4\,\Delta I^2}{(\tau_c+\tau_e)\left[\left(\frac{1}{\tau_c}+\frac{1}{\tau_e}\right)^2 + (2\pi f)^2\right]} $$

<!--pan_doc:

Since the trap has no memory
of how long it has waited, the autocorrelation decays exponentially.
Fourier transform it with the one-sided definition from the first part
and you get a Lorentzian: flat below the corner
$f_0 = 1/(2\pi\tau_{rts})$, falling as $1/f^2$ above it. Machlup worked it
out in 1954 [@machlup54].

The factor $\tau_c\tau_e/(\tau_c+\tau_e)^2$ is the variance of a coin
that lands full a fraction $f_T$ of the time, $f_T(1-f_T)$. It is
largest when the coin is fair, $\tau_c = \tau_e$. With $g = 2$ that is
not at $E_T = E_F$, where the trap is full two thirds of the time, but at
$E_T - E_F = kT\ln 2$.

-->

---

## The Lorentzian, measured

<!--pan_doc:

The Lorentzian is a prediction we can test. Figure 7 is the spectrum of
the same two hours of GR06, with the formula drawn on top.

-->

![inline fit](../media/jnwtt_trap_long_psd_tikz.pdf)

<!--pan_doc:
<sub>Figure 7: The spectrum of the same two hours, as measured. The dashed line is Machlup's Lorentzian with the measured step and dwell times, not a fit: flat below 0.15 Hz, falling as $1/f^2$ above. The slow temperature drift rises below 30 mHz. Above 1 Hz the reading has more than one trap: short visits the detector misses, and the sensor's own noise</sub>

Put the step, 534 mK, and the two mean dwell times, 3.7 s and 1.4 s,
into the formula on the previous slide, and you have a prediction of
the spectrum with nothing left to adjust. It lands on the measurement:
the plateau, the corner and the $1/f^2$ slope. The dwell times come from
counting edges in the time domain, the spectrum from a Fourier
transform of the raw reading, and the Lorentzian ties the two together.

-->

---

## How big is one step?

<!--pan_doc:

The GR06 step is 0.53 K. To judge whether one electron can cause it, we
need the size of one electron's step in a transistor.

-->

$$ \Delta V_T = \frac{q}{C_{ox}WL}\left(1 - \frac{x_T}{t_{ox}}\right), \quad \Delta I_D = g_m \Delta V_T $$

---

| W x L | $\Delta V_T$ | $\Delta I_D/I_D$ at $g_m/I_D$ = 20 |
|:-----:|:-------:|:-------:|
| 0.42 µm x 0.15 µm | 305 µV | 0.6 % |
| 1 µm x 1 µm | 19 µV | 0.04 % |
| 10 µm x 10 µm | 0.19 µV | 0.0004 % |

<sub>sky130 nfet_01v8: $t_{oxe}$ = 4.148 nm, $C_{ox}$ = 8.3 fF/µm²</sub>

<!--pan_doc:

One electron in the oxide images one electron's worth of charge onto
the gate and the channel. Seen from the gate it is a threshold shift
$q/(C_{ox}WL)$, slightly less for a trap deep in the oxide, and the
drain current moves by $g_m$ times that. The oxide thickness is in the
model card: sky130's 1.8 V nfet has an electrical oxide thickness
$t_{oxe}$ of 4.148 nm, the pfet 4.23 nm, which with $\varepsilon_{ox} =
3.9\varepsilon_0$ is 8.3 and 8.2 fF/µm².

In a minimum-size sky130 transistor that is a third of a millivolt -
more than half a percent of the current, from a single electron. Measured steps are often larger
still, because the current does not flow evenly across the channel
and a trap sitting on a busy path blocks more than its share. The
charged trap also scatters the electrons that pass it, so mobility
fluctuates along with the number of carriers. Hung's unified model
combines the two effects [@hung90].

-->

---

## How many traps?

<!--pan_doc:

A small transistor may have one active trap, or none. To know which,
count the traps whose time constant falls in one decade.

-->

Per decade of time constant

$$ N \approx N_t \cdot kT \cdot W L \cdot \lambda \ln 10 $$

$N_t = 4 \times 10^{17}$ cm$^{-3}$eV$^{-1}$ (sky130 nfet), $kT$ = 26 meV, $\lambda$ = 0.1 nm

---

| W x L             | Active traps per decade |
|:-----------------:|:-----------------------:|
| 0.42 µm x 0.15 µm | 0.15                    |
| 1 µm x 1 µm       | 2.4                     |
| 10 µm x 10 µm     | 240                     |

<!--pan_doc:

A trap is only noisy if its level is near $E_F$ and its time constant
is inside the band you care about. Weighted by how noisy each one is,
the energy window is $kT$ wide (we will meet that integral again). A
decade of time constant is $\lambda\ln 10$ of depth. Here we use $\lambda$ =
0.1 nm rather than our 0.08 nm, because that is what the simulator assumes, and
the trap density below is read from the simulator's model. A decade is then
about a quarter of a nanometre. So count the traps in a slab that thick and $kT$ wide.

The trap density is in the model card too, if you know where to look.
Read through Hung's model, the flicker noise parameter NOIA of sky130's
nfet is 2.5e42 J$^{-1}$m$^{-3}$, which is $4 \times 10^{17}$
cm$^{-3}$eV$^{-1}$; the pfet's 1.5e42 is $2.4 \times 10^{17}$. The next
part of the chapter shows why the noise parameter is a trap density.

The count is the point. A minimum-size transistor has, on average,
about one active trap per seven decades of time constant. Most such devices are quiet, and
the unlucky one has a large telegraph signal. Noise on small devices is
not a number but a distribution, and it varies from device to device
like mismatch does. Large devices have hundreds of traps per decade, and
their steps blur into something smooth.

-->

---

## Does inversion matter?

<!--pan_doc:

So far the step has been $g_m \Delta V_T$, with $g_m$ taken as given.
But $g_m/I_D$ changes by a factor of ten from weak to strong inversion,
and the step changes with it. Two effects set its size.

-->

$$ \frac{\Delta I_D}{I_D} = \Delta V_T\left(\frac{g_m}{I_D} + \alpha\mu C_{ox}\right) $$

$$ \Delta V_G = \frac{\Delta I_D}{g_m} = \Delta V_T\left(1 + \alpha\mu C_{ox}\frac{I_D}{g_m}\right) $$

<!--pan_doc:

The trapped electron removes carriers from the channel, and it scatters
the ones that are left. The first is the $g_m \Delta V_T$ of the
previous slide. The second is a change in mobility, proportional to the
same trapped charge through a scattering coefficient $\alpha$, and it
does not care how the transistor is biased [@hung90].

Divide by the current, and the number term goes with $g_m/I_D$ while
the mobility term is flat. Divide by $g_m$ instead, to refer the step
to the gate, and the number term is a constant $\Delta V_T$ while the
mobility term grows as $I_D/g_m$.

So the step depends on where you look. At the drain, a trap is loudest
in weak inversion. At the gate, it is quietest there. Figure 8 puts
numbers on both for a sky130 nfet.

-->

---

![fit](../media/rts_inversion_tikz.pdf)

<!--pan_doc:
<sub>Figure 8: One electron in a 1 µm x 1 µm sky130 nfet. Top: the step in drain current, number fluctuation plus mobility fluctuation, against $g_m/I_D$. Bottom: the same step referred to the gate. $\alpha\mu C_{ox}$ = 2.5 /V is an assumed order of magnitude</sub>

From $g_m/I_D$ = 25 to 5, the current step falls from 530 ppm to
150 ppm, while the gate-referred step rises from 21 µV to 29 µV. The
mobility term sets a floor on the first and a rise on the second. With
$\alpha \approx 10^4$ Vs/C it only takes over in deep strong inversion,
so the number term dominates for most designs.

The model assumes a uniform channel. In weak inversion the current
crowds into the low spots of a lumpy barrier, and a trap over one of
them makes a step several times larger than $q/(C_{ox}WL)$. That
pushes both curves up on the right-hand side of the figure.

Bias also changes which traps you hear, not only how loud they are.
Figure 9 follows one trap's time constants across $V_{GS}$.

-->

---

![fit](../media/rts_activity_tikz.pdf)

<!--pan_doc:
<sub>Figure 9: Top: capture and emission time of one trap 1 nm into the oxide, against $V_{GS}$ for the simulated sky130 nfet. Bottom: the current-noise power of three traps, each half full at a different $V_{GS}$. Inversion charge from an EKV fit to the simulated $g_m/I_D$; the trap energies are chosen</sub>

Capture needs channel
electrons, so $\tau_c$ falls with the inversion charge: exponentially
in weak inversion, slowly in strong. Emission depends on where the trap
level sits against the conduction band, which only the oxide field
moves, so $\tau_e$ hardly changes in weak inversion and climbs in
strong.

A trap is loud where the two cross. In weak inversion the Fermi level
moves fast, so a trap switches on and off again within about 0.12 V.
In strong inversion the surface is pinned, only the fraction $x_T/t_{ox}$
of the gate voltage reaches the trap, and the window widens to 0.35 V.
Multiply by the step, and the weak-inversion trap is the loudest one by
far.

This is why a telegraph signal can appear or vanish when you change a
bias current. It is not a new trap. It is an old one moving through the
Fermi window.

-->

---

## Is there an optimal $g_m/I_D$?

<!--pan_doc:

Put the two figures together, and the best bias depends on what the
transistor does in the circuit.

-->

| The transistor sets | What matters | Best $g_m/I_D$ |
|:------|:-------:|:-------:|
| A current (mirror, bias, current source) | $\Delta I_D/I_D$ | low, as headroom allows |
| A voltage (input pair, gain stage) | $\Delta V_G$ | moderate to high |
| Either | $\Delta V_T = q/(C_{ox}WL)$ | large $WL$ |

<!--pan_doc:

There is no sharp optimum, but each job has a clear direction.

A transistor that sets a current should run at low $g_m/I_D$. Its step
falls in proportion until the mobility floor, which in practice is
further into strong inversion than headroom allows. This is the same
rule as for current mirror mismatch, and for the same reason: a
threshold error matters less when it is small against $V_{eff}$.

A transistor that senses a voltage should run at high $g_m/I_D$. The
gain is there, and the gate-referred step is close to its minimum. Deep
weak inversion buys little more and gives the percolation tail room to
bite, so moderate inversion is a reasonable target.

Neither choice beats area. $g_m/I_D$ moves the step by a factor of a
few; $WL$ moves it by $1/WL$, and with enough traps the telegraph
signal turns into smooth flicker noise. The GR06 ramp mirrors set a
current with single, small units in weak inversion - the worst place in
this table.

Pictures by Carsten, Written by model, Approved by Carsten

-->

---

#[fit] Which transistor in GR06?

<!--pan_doc:

We now know how big one trap's step can be. Back to GR06: which of its
transistors holds the trap?

-->

---

## How GR06 works

<!--pan_doc:

Before blaming a transistor, write down what the pulse width depends
on.

-->

- A PTAT current, divided by 100 in two tenfold mirrors, charges a 54 fF MIM capacitor and 26 fF of wiring
- A comparator trips when the ramp reaches $V_{ref} = V_{DD}/3$, from three poly resistors
- Pulse width $t = C V_{ref}/I \approx$ 7.1 µs, so $I \approx$ 7 nA
- Every analog transistor is a 3.2/0.94 µm unit, deep in weak inversion; the reset switch is 1.92/0.22

$$ \frac{\Delta t}{t} = \frac{\Delta V_{ref} + V_{os}}{V_{ref}} - \frac{\Delta I}{I} = 1760 \text{ ppm} $$

<!--pan_doc:

The wiring is a third of the capacitance, and it is not in the schematic.
With the MIM capacitor alone, a 7.1 µs pulse would mean 4.5 nA, and the
simulator says 6.95 nA. The netlist extracted from the layout settles
it: it gives a 7.5 µs pulse, within 6 % of the chip.

A step of 0.53 K at 304 K is a fractional step of 1760 ppm in the
pulse width. That is 1.06 mV at the comparator input, or 0.18 % of
the charging current.

The reference is a resistive divider from the supply. Anything that
steps the supply by 0.18 % - 3 mV - would look exactly like a trap. That
is the first suspect to rule out.

-->

---

## Is it the supply?

<!--pan_doc:

GR07, the other sensor on the die, can rule the supply in or out.
Figure 10 records both sensors at once.

-->

![inline fit](../media/jnwtt_trap_supply_tikz.pdf)

<!--pan_doc:
<sub>Figure 10: One minute of GR06 and GR07, recorded together on the same die, as fractional deviations on the same scale. While GR06 reads low, GR07 moves $-11 \pm 12$ ppm. A supply step would have moved it $-1763$ ppm</sub>

GR07 compares against $V_{DD}/4$ from its
own divider and reports a frequency instead of a width. A fractional
supply step moves both by the same amount, with opposite signs. So
record both at once, label each moment by GR06's state, and ask how
far GR07 moves between the two labels.

It moves $-11 \pm 12$ ppm. The error bar comes from the data: slide
GR06's labels 20 s to 400 s against GR07, where nothing real can line
up, and the same calculation scatters by 12 ppm. A supply step would
have given $-1763$ ppm. The supply is less than about 2 % of the step.

-->

---

## Memoryless

<!--pan_doc:

Machlup's Lorentzian assumes a trap with no memory. The two hours of
GR06 can test that directly: cut the record into visits to each level,
and look at how long they last.

-->

![inline fit](../media/jnwtt_trap_long_dwell_tikz.pdf)

$$ \tau_{rts} = \left(\frac{1}{3.7 \text{ s}} + \frac{1}{1.4 \text{ s}}\right)^{-1} = 1.0 \text{ s}, \quad f_0 = \frac{1}{2\pi\tau_{rts}} = 0.15 \text{ Hz} $$

<!--pan_doc:
<sub>Figure 11: Two hours of GR06 at about 31 °C, cut into 2797 visits to the two levels. The fraction of visits that lasted longer than $t$ falls as a straight line on a log axis, over three decades - an exponential. The dashed lines are exponentials with the measured means, not fits</sub>

A trap has no memory: the chance it lets go in the next millisecond does
not depend on how long it has held on. That makes the dwell times
exponential, and a log survival plot turns an exponential into a
straight line. Both levels give one, down to one visit in a thousand.

The two means put the Lorentzian corner at 0.15 Hz, the corner of
Figure 7.

-->

---

## The suspects

<!--pan_doc:

With the supply ruled out, the step must come from a transistor. The
table lists each candidate, its threshold step for one electron, and
how far that step would move the pulse width.

-->

| Device | W/L [µm] | $\Delta V_T$, one electron | $\Delta t/t$ |
|:------|:-------:|:-------:|:-------:|
| Comparator input pair | 4 x 3.2/0.94 | 1.6 µV | 3 ppm |
| Comparator load | 3.2/0.94 | 6.4 µV | 11 ppm |
| Reset switch, off leakage | 1.92/0.22 | 46 µV | < 1 ppm |
| PTAT amplifier input | 3.2/0.94 | 6.4 µV | 27 ppm |
| PTAT amplifier load | 3.2/0.94 | 6.4 µV | 130 ppm |
| PTAT current sources | 3.2/0.94 | 6.4 µV | 50, 150 ppm |
| Mirror, diode unit | 3.2/0.94 | 6.4 µV | 12-15 ppm |
| Mirror, output unit | 3.2/0.94 | 6.4 µV | 100-155 ppm |
| **Measured** | | | **1760 ppm** |

<sub>$C_{ox}$ = 8.2 fF/µm² (pfet), 8.3 fF/µm² (nfet), from $t_{oxe}$ in the sky130 model cards. PTAT and mirror rows from ngspice on the GR06 schematic</sub>

<!--pan_doc:

Every number in the last column is one electron's
$\Delta V_T = q/(C_{ox}WL)$, carried through to the pulse width.

The comparator is the least likely culprit. Its input pair is the
largest device in the sensor, so one electron shifts its offset by
1.6 µV, and the step needs 1.06 mV. Its load refers to the input at
about the same weight as the pair, because both run at the same current
in weak inversion.

The reset switch is small, but it is off during the ramp. It leaks
about 2 pA against 7 nA, and one electron changes that leakage by a
tenth of a percent.

The current path is the best candidate. Move one gate at a time in the
simulator, and see how far the ramp current moves. Six transistors stand
out: the three single units that carry the current from the core to the
capacitor, one current source in the core, and the two loads of the
core's amplifier. Each turns one electron into 100 to 155 ppm, at least
eleven times short of the measurement.

Eleven times is not a contradiction. The $\Delta V_T$ formula assumes the
charge is spread evenly over the gate. In weak inversion it is not:
the random dopants leave a lumpy barrier, the current crowds into the
low spots, and a trap above one of them removes more than its share.
The trapped charge also scatters the electrons that pass it [@hung90].
Both push the step up, and in weak inversion they can push it up a
lot. A 3 µm² pfet has about four active traps per decade of time
constant, so one near a second is no surprise.

-->

---

## How to tell

<!--pan_doc:

The table points at the current path, but it does not prove it. The
two remaining suspects respond differently to temperature and to the
supply, and that gives a test.

-->

| Source | Step $\Delta t/t$ vs $T$ | Step $\Delta t/t$ vs $V_{DD}$ |
|:------|:-------:|:-------:|
| Comparator offset | constant | $\propto 1/V_{DD}$ |
| Supply | ruled out | ruled out |
| Weak inversion current | $\propto 1/T$ or faster | constant |
| Measured | falls, 2500 to 1750 ppm from 5 °C to 45 °C | not measured |

<!--pan_doc:

A threshold step is a fixed voltage. At the comparator it is compared
with $V_{ref}$, so its fractional effect does not depend on temperature
and scales as $1/V_{DD}$. In a weak-inversion mirror it is compared with
$nkT/q$, so its fractional effect falls with temperature and does not
care about the supply.

The chamber sweep of the measurement chapter has the temperature
column. The fractional step falls from about 2500 ppm at 5 °C to
1750 ppm at 45 °C - faster than $1/T$, and the points scatter, but it
falls. That points at the current path. The two-hour run at 31 °C gave
1760 ppm, below the trend, which shows how large the scatter is. Above 50 °C the two levels
merge into the noise and the step estimate is biased low, so those
points are left out.

The supply column would settle it. Run the board's core supply at a
few voltages around 1.8 V: a step that stays at 1760 ppm is in the
current path, a step that scales as $1/V_{DD}$ is at the comparator.

-->

---

#[fit] Many traps

<!--pan_doc:

One trap gives a Lorentzian. A real transistor has many, at many
depths, and their sum is flicker noise.

-->

---

## McWhorter: uniform in depth is $1/f$

<!--pan_doc:

McWhorter asked what the traps add up to if they are spread evenly
through the oxide. The tunnelling time constant turns depth into
$\ln\tau$, and the sum becomes an integral.

-->

$$ \tau = \tau_0 e^{x/\lambda} \Rightarrow dx = \lambda\frac{d\tau}{\tau} $$

$$ S(f) \propto \int_{\tau_1}^{\tau_2} \frac{\tau}{1 + \omega^2\tau^2}\frac{d\tau}{\tau} = \frac{1}{\omega}\left[\arctan(\omega\tau)\right]_{\tau_1}^{\tau_2} \approx \frac{\pi}{2\omega} $$

for $1/\tau_2 \ll \omega \ll 1/\tau_1$

<!--pan_doc:

Spread the traps evenly in depth. Each one contributes a Lorentzian,
$\tau/(1+\omega^2\tau^2)$. Since $\tau$ is exponential in depth, an even
spread in depth is an even spread in $\ln\tau$: as many traps per
decade of time constant at a microsecond as at a second. Add up the
Lorentzians, and the sum is $1/f$ between the slowest and the
fastest trap.

This is McWhorter's model [@mcwhorter57]. It needs nothing exotic -
just traps scattered through the oxide, and the exponential that
Schrödinger put in the tail of the channel electron.

Figure 12 does the same sum numerically.

-->

---

![fit](../media/rts_noise_tikz.pdf)

<!--pan_doc:
<sub>Figure 12: A single trap gives a two-level random telegraph signal (top) whose spectrum is a Lorentzian, flat then falling as $1/f^2$ (middle). Forty traps with time constants spread over three decades sum to a straight $1/f$, measured slope $-1.02$ between 100 Hz and 10 kHz (bottom)</sub>

Nothing was fitted: forty
telegraph signals, time constants spread evenly in $\log\tau$, added. Above the corner of the
fastest trap the slope steepens back towards $1/f^2$, because there are
no faster traps left. A real flicker noise spectrum ends the same way,
for the same reason.

-->

---

## Back to the design equation

<!--pan_doc:

Keep every constant in the McWhorter integral, and the result is the
flicker noise formula of the MOSFET chapter.

-->

$$ S_{V_G}(f) = \frac{q^2\, kT\, \lambda\, N_t}{W L\, C_{ox}^2\, f} $$

- $\lambda$: Schrödinger, the tunnelling length
- $kT$: Fermi-Dirac, $\int f(1-f)\,dE = kT$
- $N_t$: the process, how broken the oxide is
- $1/WL$: more traps, each smaller - $WL \times (1/WL)^2$

<!--pan_doc:

This is the number-fluctuation model of flicker noise. It is the $K_f/(WLC_{ox}f)$
of the MOSFET chapter's noise equations, with $K_f$ opened up.

Every factor is a piece of this chapter. The $\lambda$ is the 0.08 nm
tunnelling length. The $kT$ is not thermal noise sneaking in: it is the
width of the energy window where traps switch, since only traps near
$E_F$ are noisy and the variance of each, $f_T(1-f_T)$, integrates over
energy to exactly $kT$. The $N_t$ is the process. And the $1/WL$ is
the competition between more traps and smaller steps: a bigger device
has more traps, proportional to $WL$, but each step in $V_T$ shrinks as
$1/WL$, and power goes as the step squared.

That is why flicker noise falls with gate area and nothing else in the
hand formula, and why a PMOS is often quieter: holes see a higher barrier
into the oxide, about 4.5 eV against 3.1 eV for electrons, so their tail is
shorter and fewer traps are in reach.

-->

---

## The model card knows

<!--pan_doc:

If the theory is right, the simulator should contain it. Here is the
flicker noise model ngspice uses for sky130, with the foundry's
parameters.

-->

BSIM4, flicker noise model 1, as used by ngspice:

$$ S_{I_D} \propto \frac{q^2\, kT\, \mu\, I_D}{10^{10}\, f^{EF} A_{bulk} C_{oxe} L^2} \left[\text{NOIA} \ln(\ldots) + \ldots\right] $$

| sky130 01v8 | $t_{oxe}$ | NOIA [J$^{-1}$m$^{-3}$] | $N_t$ [cm$^{-3}$eV$^{-1}$] | EF |
|:-----:|:-----:|:-----:|:-----:|:-----:|
| nfet | 4.148 nm | 2.5e42 | $4.0 \times 10^{17}$ | 0.84 |
| pfet | 4.23 nm | 1.5e42 | $2.4 \times 10^{17}$ | 1.0 |

<!--pan_doc:

The simulator's flicker noise model is this chapter, compiled. BSIM4's
unified model is Hung's [@hung90], and Hung's is McWhorter's number
fluctuation plus the mobility fluctuation of a charged trap. The
constant $10^{10}$ in the denominator is not a fudge: it is the
tunnelling attenuation coefficient, $1/\lambda$ in metres, so the
simulator assumes $\lambda$ = 0.1 nm, close to our 0.08 nm. The $kT$
is the Fermi-Dirac window. And NOIA, the parameter the foundry fits to
measured noise, is the trap density $N_t$ in J$^{-1}$m$^{-3}$ - multiply by
the electron charge, $1.602 \times 10^{-19}$ J/eV, to get eV$^{-1}$m$^{-3}$.

EF is the exponent of $f$. The pfet's is 1, McWhorter's ideal. The
nfet's is 0.84: its spectrum falls slower than $1/f$, so it has more
fast traps than an even spread would give. In the tunnelling picture
the traps are not uniform in depth - they crowd towards the interface,
where the time constants are short.

So the next time a simulation hands you a flicker noise corner, you
know what it is made of: a trap density, a tunnelling length, a Fermi
window and an area.

-->

---

## Can SPICE predict the GR06 trap?

<!--pan_doc:

If the model card is a trap density, the simulator should be able to
say something about GR06. It can answer two questions: how much flicker
noise the sensor should have, and how likely a trap as large as the one
we saw is.

Simulate the whole GR06 current generator, from the PTAT core to the
capacitor, and ngspice gives the noise of the ramp current. A fractional
current error is the same fractional error in temperature. Per
transistor, the flicker variance in one decade, $f S \ln 10$, is shared
among the $N$ active traps of the "How many traps?" slide. That gives
the size of a typical step.

-->

$$ S_T(f) = T^2 \frac{S_I(f)}{I^2}, \qquad \overline{\left(\frac{\Delta I}{I}\right)^2} = \frac{f S_I(f)}{I^2} \frac{\ln 10}{N} $$

| GR06 | ngspice | Trap active | Trap quiet |
|:------|:-------:|:-------:|:-------:|
| Noise at 1 Hz [K²/Hz] | 0.022 | 0.009 | 0.0024 |
| Noise at 10 Hz [K²/Hz] | 0.0028 | 0.0008 | 0.0007 |
| Step [ppm] | 84 to 135 rms | 1760 | none seen |

---

![fit](../media/rts_spice_tikz.pdf)

<!--pan_doc:
<sub>Figure 13: Top: two hours of GR06 in October with the trap active, two hours in December with it quiet, Machlup's Lorentzian for the trap, and the noise ngspice predicts for the current generator. Bottom: the expected number of traps on one chip at least as large as a given step, for step distributions that share the simulator's mean square</sub>

The trap went quiet. Two recordings, in October and on 19 December,
found the same one: 534 and 539 mK, with mean dwell times within 8 % of
each other. On 25 December it was gone. Two hours with both sensors, and
eight minutes of GR06 alone, show no 0.5 K step. It is the same chip:
GR06 and GR07 still agree with the August chamber calibration to
0.03 %. Nor is it the temperature: GR06 read 32.4 °C, between the 31.5
and 33.1 °C of the two runs with the trap, and the board stayed
connected in between. We do not know why it stopped, or whether it will
come back.

What is left is GR06 without its trap. Around 0.1 Hz the noise fell
14 to 18 times, so almost all of it was one trap. At 10 Hz it
barely moved.

It also shows how pessimistic the simulator is: 17 times too high near
0.1 Hz, 9 times at 1 Hz and 4 times at 10 Hz. With the trap active the
gap at 1 Hz looks like 2.5, because the trap fills it.

BSIM's flicker noise describes an average over many devices. The
process corners do not close the gap: they move both the current and
the noise by less than 15 %. This is one chip. If a few large steps
carry most of the noise, one chip can sit below the average, or, like
this one in October, be ruled by a single trap. Whether that covers a
factor of nine, one chip cannot tell.

The trap is where the simulator stops. BSIM knows the mean square of the
steps, not their spread. Measured steps are spread out, because the
current in weak inversion crowds into a few paths, and how far decides
the odds. If the steps are exponentially distributed, one as large as
GR06's turns up on fewer than one chip in a million. If they are as
skewed as a lognormal can be, we expect 0.08 per chip. Markov's
inequality caps the expected number at 0.8 for any spread with the
simulator's mean square.

So GR06 is an unlucky chip, but not an impossible one. Larger steps
across the board would make the trap likely, but they would also raise
the simulated flicker noise, and that is already too high. The real
test is more chips.

To see the trap in a transient simulation, add it by hand. ngspice has
a random telegraph source: in series with the gate of the last mirror
transistor, `trnoise(0 10m 0 0 92u 3.7 1.4)` steps by 92 µV, which is
1760 ppm divided by its $g_m/I_D$ of 19 /V, with the measured mean dwell
times. The simulator then reproduces the waveform, but only because we
put it there.

Pictures by Carsten, Written by model, Approved by Carsten

-->

---

# Summary

<!--pan_doc:

The one-page version of this chapter:

-->

- Noise is random: describe the amplitude by its distribution (usually Gaussian) and the power by its spectral density
- Integrate the density over the band you keep to get the power the signal must beat; uncorrelated sources add in power
- Friis: with gain up front, only the first stage's noise matters - spend your current there
- Thermal noise is Planck, $4kTR$ below 6 THz; in weak inversion it is shot noise, $2qI$
- Flicker noise comes from traps: a bound state in the oxide, reached by tunnelling, a decade of time constant per 0.18 nm of depth
- Capture also moves the lattice, which makes it Arrhenius - 226 meV on GR06
- One trap is a telegraph signal: two Gaussians, exponential dwell times, a Lorentzian - all three measured on GR06
- Bias a current source at low $g_m/I_D$ and an input pair at moderate to high; area helps both
- Many traps, even in depth, are $1/f$; small transistors have few, so their noise varies from device to device
- The simulator's flicker model is the same physics: sky130's NOIA is a trap density, 4e17 per cm³ per eV
- It predicts an average, not your chip: nine times too high for GR06 at 1 Hz with the trap quiet, and silent about the trap

---

# Would you like to know more?

<!--pan_doc:

The classic on noise in solid state devices, still the reference [@ziel]

Friis' original, short and still the clearest statement of why the first stage decides the noise figure [@friis]

Chapter-length treatments of circuit noise, either of which will do [@razavi] [@johns]

The autocorrelation and the spectral density, from the source [@einstein14], and thermal noise from Planck, in the original [@nyquist28]

The review of individual traps in MOSFETs, and the place to start [@kirton89]

The first clear observation of single traps in silicon inversion layers [@ralls84]

The tunnelling model of $1/f$ noise [@mcwhorter57], and the spectrum of a two-state signal [@machlup54]

Multiphonon capture, the reason traps are thermally activated [@henry77]

Number and mobility fluctuation combined into one flicker noise model [@hung90]

Dirac's golden rule [@dirac27]. The equation all of this physics comes from is the QED Lagrangian in the refresher chapter

A curiosity: the trapped electron has a spin, and with microwaves at its resonance it can be read out through the drain current of one transistor [@xiao04]

-->
