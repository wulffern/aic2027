footer: Carsten Wulff 2025
slidenumbers:true
autoscale:true
theme: Plain Jane, 1
text:  Helvetica
header:  Helvetica
date: 2025-10-25

<!--pan_title: The Tools -->

<!--pan_doc:

**Keywords:** WSL, Git, AICEX, ngspice, xschem, Magic, LibreLane, OpenROAD, ciel, SKY130, cicconf, cicsim, cicwave, cicpy

-->

# Tools

I would strongly recommend that you install all tools locally on your system.
There is a video that describes the install procedure. It's a few years old, but
should still be able to guide you <https://youtu.be/DRppsdjo2Rc?si=x8cJsa1lpncvSFmu>.

> NOTE: These days I'd strongly recommend some agent help. Go into the `aicex/tests` directory, start a agent (claude, codex, agent, etc)
and say "Install the tools"

<iframe width="400" height="315" src="https://www.youtube.com/embed/DRppsdjo2Rc" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>

For the analog toolchain we need some tools, and a process design kit (PDK).

- [SkyWater 130 nm PDK](https://github.com/google/skywater-pdk), installed with [ciel](https://github.com/fossi-foundation/ciel)
- [Magic VLSI](https://github.com/RTimothyEdwards/magic) for layout (8.3.714)
- [ngspice](https://git.code.sf.net/p/ngspice/ngspice) for simulation (47)
- [netgen](https://github.com/RTimothyEdwards/netgen.git) for LVS (1.5.336)
- [xschem](https://github.com/StefanSchippers/xschem) for schematics (3.4.8RC)
- [iverilog](https://github.com/steveicarus/iverilog) (13) and [yosys](https://github.com/YosysHQ/yosys) (0.71) for digital
- [verilator](https://www.veripool.org/verilator/), from apt or Homebrew
- [LibreLane](https://github.com/librelane/librelane) (3.0.19) takes RTL to GDS,
  with [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD) for place and
  route and [KLayout](https://www.klayout.de/) for the GDS
- python > 3.10

That is all the course needs. The versions live in one place, the top of
`aicex/tests/Makefile`.

You need about 15 GB of free disk. ciel downloads the PDK prebuilt, about 2 GB.
The OpenROAD build that LibreLane needs takes about 4 GB in `aicex/tests`, and
you can delete it after `make librelane`.

The install is tested on macOS, Ubuntu 24.04 and Ubuntu 26.04.

## Setup WSL (Applicable for Windows users)

Install a Linux distribution such as Ubuntu 26.04 LTS by running the following command in PowerShell on Windows and follow the instructions.
```bash
wsl --install -d Ubuntu-26.04
```

When you have installed the Linux distribution and  signed into it, install make

```bash
sudo apt install make
```

## Setup public key towards github

Do 

```bash
ssh-keygen -t rsa
```

And press "enter" on most things, or if you're paranoid, add a passphrase

Then 
```bash 
cat ~/.ssh/id_rsa.pub 
```

And add the public key to your github account. Settings - SSH and GPG keys 

## Provide git with author identity

There are interactions with git that require an author identity. You are supposed to use one of these interactions a lot during the project, namely, ```git commit```. What you need to provide is an email address and a name. If you would like to keep your real email address private/secret, read what it says on GitHub at your user settings page under [emails](https://github.com/settings/emails). Use the below commands to provide the author identity information to git.

```bash
git config --global user.email "you@example.com"
git config --global user.name "Your Name"
```

## Get AICEX and setup your shell 

You don't have to put aicex in `$HOME/pro`, but if you don't know where to put
it, choose that directory.

```bash
cd 
mkdir pro 
cd pro
git clone --recursive https://github.com/wulffern/aicex.git
```

You need to add the following to your `~/.bashrc` (note that `~` refers to your
home directory `$HOME/.bashrc` also works, or `$HOME/.bash_profile` on some
newer macs) 

```bash
export PDK_ROOT=/opt/pdk/share/pdk
export LD_LIBRARY_PATH=/opt/eda/lib
export PATH=/opt/eda/bin:$HOME/.local/bin:$PATH
```

## Install a python environment

Newer systems refuse `pip install` into the system python, because it is
externally managed. So we install the python packages into our own environment.

```bash 
sudo apt-get update
sudo apt install python3-venv
sudo mkdir /opt
sudo mkdir /opt/eda
sudo mkdir /opt/eda/python3
sudo chown -R $USER:$USER /opt/eda/python3/
python3 -m venv /opt/eda/python3
```

Modify the `~/.bashrc` to include the python environment

```bash
export PATH=/opt/eda/bin:/opt/eda/python3/bin:$HOME/.local/bin:$PATH
```


## Install Tools

Make sure you load the settings before you proceed

```bash
source ~/.bashrc
```

Everything installs from one Makefile. Run the steps in order, and stop at the
first one that fails. There is no point in continuing past an error.

```bash
cd aicex/tests/
make help          # what it detected (OS, version), and the steps
make requirements  # packages from apt or Homebrew
make tt            # macOS and Ubuntu 24.04 only: tcl/tk
make tools         # magic, netgen, xschem, ngspice, iverilog, yosys
make pdk           # the sky130A PDK, under a minute
make librelane     # OpenROAD, KLayout and LibreLane, the slowest step
make doctor        # list what is installed
make check         # simulate, and run LibreLane
```

`make check` simulates a sky130 transistor in ngspice, then takes LibreLane's
small example from RTL to GDS. It ends with `PASS librelane` when the install
works.

LibreLane runs natively, without Nix or Docker. The scripts in the IPs call it
as `openlane --manual-pdk ... --pdk sky130A config.json`. Keep `--manual-pdk`,
so LibreLane uses the PDK you installed instead of fetching its own.

Each tool can also be built alone, for example
`make ngspice_compile ngspice_install`. The install steps write to `/opt/eda`
with `sudo`. To stop the password prompts on your own machine, make the folder
yours once:

```bash
sudo chown -R $USER /opt/eda
```

If a step fails, read `aicex/tests/AGENTS.md`. It lists the known failures and
their fixes, and it is written so you can hand it to an AI agent with the error.

Install the python packages into the environment

```bash 
python3 -m pip install matplotlib numpy click svgwrite \
    pyyaml pandas tabulate wheel setuptools tikzplotlib
```



## Install cicconf 

cicconf is used for configuration. How the IPs are connected, and what version
of IPs to get. 

``` bash
cd
cd pro/aicex/ip/cicconf
git checkout main 
git pull
python3 -m pip install -e .
cd ../
```

Update IPs

```sh
cicconf clone --https 
cd ../..
```

## Install cicsim

cicsim is used for simulation orchestration. 

``` bash
cd aicex/ip/cicsim
git checkout main
git pull
python3 -m pip install -e .
cd ../..
```


## Install cicwave

cicwave is the waveform viewer.

``` bash
cd aicex/ip/cicwave
git checkout main
git pull
python3 -m pip install -e .
cd ../..
```

## Install cicpy

cicpy is used to generate layout

``` bash
cd aicex/ip/cicpy 
git checkout master
git pull
python3 -m pip install -e .
cd ../..
cd aicex/ip/cicspi 
git checkout main 
git pull
python3 -m pip install -e .
cd ../..

```

---


## Setup your ngspice settings

Edit `~/.spiceinit` and add

```bash
set ngbehavior=hsa     ; set compatibility for PDK libs
set ng_nomodcheck      ; don't check the model parameters
set num_threads=8      ; CPU hardware threads available
set skywaterpdk
option noinit          ; don't print operating point data
option klu
option opts
```

<!--pan_doc:

Do not put `optran` in this file. It makes ngspice find the operating point with
a transient, and how long that transient must be depends on the circuit. If you
need it, set it in the testbench.

-->

---

# Check that magic and xschem work

To check that magic and xschem work

``` sh
cd ~/pro/aicex/ip/sun_sar9b_sky130nm/work 
magic ../design/SUN_SAR9B_SKY130NM/SUNSAR_SAR9B_CV.mag &
xschem -b ../design/SUN_SAR9B_SKY130NM/SUNSAR_SAR9B_CV.sch &
```

---

## Optional: IHP SG13G2, OpenVAF and Xyce

You do not need these for the course. They add a second open PDK,
[IHP SG13G2 130 nm BiCMOS](https://github.com/IHP-GmbH/IHP-Open-PDK), and a
second simulator, [Xyce](https://github.com/Xyce/Xyce) (7.10).
[OpenVAF-Reloaded](https://github.com/OpenVAF/OpenVAF-Reloaded) (24.0.2)
compiles the IHP Verilog-A transistor models so ngspice can load them.

```bash
cd aicex/tests/
make simulators    # OpenVAF, ADMS, Trilinos and Xyce, the slowest step
make ihp           # the IHP PDK, then compile its models
make check         # now also simulates the IHP transistor in ngspice and Xyce
```

ngspice loads the compiled IHP models from a `.spiceinit`. Copy IHP's into the
folder where you simulate

```bash
cp $PDK_ROOT/ihp-sg13g2/libs.tech/ngspice/.spiceinit .
```

Xyce loads them as plugins instead

```bash
Xyce -plugin $PDK_ROOT/ihp-sg13g2/libs.tech/xyce/plugins/Xyce_Plugin_PSP103_VA.so tb.cir
```

The IHP xschem examples in `$PDK_ROOT/ihp-sg13g2/libs.tech/xschem` expect
`export PDK=ihp-sg13g2` in your `~/.bashrc`.

---

# Summary
<!--pan_doc:

The one-page version of this chapter:

-->

- The whole flow is open source: xschem, ngspice, magic, netgen, LibreLane, and the cic tools on top
- Everything installs from one Makefile in `aicex/tests`, and `make check` proves it with a simulation
- The SKY130 PDK comes prebuilt through ciel in about 2 GB; IHP SG13G2 and Xyce are optional extras

---

# Would you like to know more?

<!--pan_doc:

Each tool documents itself well: xschem, ngspice, magic, netgen and the SKY130 PDK

The tools chapter later in this book covers the cic layer built on top of them

-->
