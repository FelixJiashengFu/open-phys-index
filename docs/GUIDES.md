# Task routes

[简体中文](GUIDES.zh-CN.md)

35 routes through the catalog, grouped by field. Each lists a few tools in the order you use them. The [web atlas](https://felixjiashengfu.github.io/open-phys-index/?tab=guides) shows the same routes with stars, licences and install commands.

Generated from [`data/guides.json`](../data/guides.json) by `scripts/render_guides.py`. Edit the JSON, not this file.

## Particle & High-Energy Physics

### [From a ROOT file to a statistical result](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=lhc-open-data)

Read collider data in Python, select events, plot histograms and set a limit.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Read ROOT files without installing ROOT | [scikit-hep/uproot](https://github.com/scikit-hep/uproot) |
| 2 | Work with events that hold varying numbers of particles | [scikit-hep/awkward](https://github.com/scikit-hep/awkward) |
| 3 | Compute masses, angles and boosts of four-vectors | [scikit-hep/vector](https://github.com/scikit-hep/vector) |
| 4 | Fill and slice histograms | [scikit-hep/hist](https://github.com/scikit-hep/hist) |
| 5 | Plot in the style of the LHC experiments | [scikit-hep/mplhep](https://github.com/scikit-hep/mplhep) |
| 6 | Scale the same selection to many files | [scikit-hep/coffea](https://github.com/scikit-hep/coffea) |
| 7 | Build the likelihood and extract a limit or signal strength | [scikit-hep/pyhf](https://github.com/scikit-hep/pyhf) |

### [Simulate a collision up to the detector](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=collision-to-detector)

Generate events for a process, decay and shower them, then see what a detector records.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Compute the matrix element and generate parton-level events | [mg5amcnlo/mg5amcnlo](https://github.com/mg5amcnlo/mg5amcnlo) |
| 2 | Read and draw HepMC3 event records | [scikit-hep/pyhepmc](https://github.com/scikit-hep/pyhepmc) |
| 3 | Cluster particles into jets | [scikit-hep/fastjet](https://github.com/scikit-hep/fastjet) |
| 4 | Apply a fast parametric detector response | [delphes/delphes](https://github.com/delphes/delphes) |
| 5 | Track every particle through matter when Delphes is too coarse | [Geant4/geant4](https://github.com/Geant4/geant4) |
| 6 | Reconstruct charged tracks from detector hits | [acts-project/acts](https://github.com/acts-project/acts) |

## Nuclear & Radiation Physics

### [Reactor cores and radiation shielding](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=reactor-and-shielding)

Go from nuclear data to a transport calculation on a realistic geometry.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Process evaluated nuclear data into transport libraries | [njoy/NJOY2016](https://github.com/njoy/NJOY2016) |
| 2 | Run Monte Carlo neutron and photon transport | [openmc-dev/openmc](https://github.com/openmc-dev/openmc) |
| 3 | Transport particles directly on CAD models | [svalinn/DAGMC](https://github.com/svalinn/DAGMC) |
| 4 | Follow decay chains and activities | [radioactivedecay/radioactivedecay](https://github.com/radioactivedecay/radioactivedecay) |
| 5 | Add thermal neutron scattering in crystals | [mctools/ncrystal](https://github.com/mctools/ncrystal) |
| 6 | Script the glue between nuclear engineering codes | [pyne/pyne](https://github.com/pyne/pyne) |

### [Dose planning for radiotherapy](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=radiotherapy-dose)

Compute dose in a patient geometry and check it against measurement standards. For research and teaching, not clinical use.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Plan photon, proton and carbon treatments in MATLAB | [e0404/matRad](https://github.com/e0404/matRad) |
| 2 | Simulate the beam and patient with Geant4 from Python | [OpenGATE/opengate](https://github.com/OpenGATE/opengate) |
| 3 | Model electron and photon transport in detail | [nrc-cnrc/EGSnrc](https://github.com/nrc-cnrc/EGSnrc) |
| 4 | Compare dose maps with gamma analysis | [pymedphys/pymedphys](https://github.com/pymedphys/pymedphys) |
| 5 | Analyse linac quality-assurance images | [jrkerns/pylinac](https://github.com/jrkerns/pylinac) |

## Accelerator & Beam Physics

### [Design a storage ring and track the beam](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=storage-ring-design)

Match the optics, track particles for many turns and add collective effects.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Match lattice optics with MAD-X from Python | [hibtc/cpymad](https://github.com/hibtc/cpymad) |
| 2 | Study linear optics and dynamic aperture | [atcollab/at](https://github.com/atcollab/at) |
| 3 | Track millions of particles on CPU or GPU | [xsuite/xsuite](https://github.com/xsuite/xsuite) |
| 4 | Add wakefields and instabilities | [PyCOMPLETE/PyHEADTAIL](https://github.com/PyCOMPLETE/PyHEADTAIL) |
| 5 | Optimise the machine settings | [xopt-org/Xopt](https://github.com/xopt-org/Xopt) |

### [Accelerate electrons with a laser in plasma](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=laser-wakefield)

Start with a teaching code, then move to production particle-in-cell simulations.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Learn the method in a notebook | [zpic-plasma/zpic](https://github.com/zpic-plasma/zpic) |
| 2 | Build a realistic laser pulse | [LASY-org/lasy](https://github.com/LASY-org/lasy) |
| 3 | Run quasi-3D simulations on one GPU | [fbpic/fbpic](https://github.com/fbpic/fbpic) |
| 4 | Scale to full 3D with mesh refinement | [BLAST-WarpX/warpx](https://github.com/BLAST-WarpX/warpx) |
| 5 | Cover long plasma stages with the quasi-static model | [Hi-PACE/hipace](https://github.com/Hi-PACE/hipace) |
| 6 | Inspect the output of any of these codes | [openPMD/openPMD-viewer](https://github.com/openPMD/openPMD-viewer) |

## Astrophysics & Cosmology

### [Find and characterise a transiting exoplanet](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=exoplanet-transit)

From a public light curve to a planet radius, a mass and an atmosphere.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Download and clean Kepler and TESS light curves | [lightkurve/lightkurve](https://github.com/lightkurve/lightkurve) |
| 2 | Look up the host star in public archives | [astropy/astroquery](https://github.com/astropy/astroquery) |
| 3 | Compute transit light curves | [lkreidberg/batman](https://github.com/lkreidberg/batman) |
| 4 | Fit the transit with stellar noise included | [exoplanet-dev/exoplanet](https://github.com/exoplanet-dev/exoplanet) |
| 5 | Fit radial velocities to get the mass | [California-Planet-Search/radvel](https://github.com/California-Planet-Search/radvel) |
| 6 | Model the atmospheric spectrum | [HajimeKawahara/exojax](https://github.com/HajimeKawahara/exojax) |

### [Constrain cosmological parameters](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=cosmological-parameters)

Compute the power spectra of a model and compare them with CMB and galaxy data.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Solve the Boltzmann equations for CMB and matter spectra | [cmbant/CAMB](https://github.com/cmbant/CAMB) |
| 2 | Cross-check with an independent Boltzmann code | [lesgourg/class_public](https://github.com/lesgourg/class_public) |
| 3 | Predict lensing and clustering observables | [LSSTDESC/CCL](https://github.com/LSSTDESC/CCL) |
| 4 | Sample the posterior with real likelihoods | [CobayaSampler/cobaya](https://github.com/CobayaSampler/cobaya) |
| 5 | Plot the parameter contours | [cmbant/getdist](https://github.com/cmbant/getdist) |
| 6 | Work with full-sky maps | [healpy/healpy](https://github.com/healpy/healpy) |

### [From planetary orbits to galaxies](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=galaxy-dynamics)

Integrate orbits, build gravitational potentials and analyse large simulations.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Integrate few-body and planetary systems | [hannorein/rebound](https://github.com/hannorein/rebound) |
| 2 | Compute orbits in galactic potentials | [jobovy/galpy](https://github.com/jobovy/galpy) |
| 3 | Model streams and potentials with astropy units | [adrn/gala](https://github.com/adrn/gala) |
| 4 | Run a cosmological or galaxy simulation | [SWIFTSIM/SWIFT](https://github.com/SWIFTSIM/SWIFT) |
| 5 | Analyse output of dozens of simulation codes | [yt-project/yt](https://github.com/yt-project/yt) |
| 6 | Analyse particle snapshots | [pynbody/pynbody](https://github.com/pynbody/pynbody) |

### [Search and time a pulsar](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=pulsar-timing)

Find periodic signals in radio data, then use the pulsar as a clock.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Search radio data for pulsars | [scottransom/presto](https://github.com/scottransom/presto) |
| 2 | Search for long periods with fast folding | [v-morello/riptide](https://github.com/v-morello/riptide) |
| 3 | Fit a timing model to arrival times | [nanograv/PINT](https://github.com/nanograv/PINT) |
| 4 | Search timing arrays for gravitational waves | [nanograv/enterprise](https://github.com/nanograv/enterprise) |
| 5 | Study variability of X-ray sources | [StingraySoftware/stingray](https://github.com/StingraySoftware/stingray) |

## Gravitation, Relativity & Gravitational Waves

### [Analyse a gravitational-wave event](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=gravitational-wave-event)

Get public strain data, find the signal and infer the masses of the black holes.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Download strain data and make spectrograms | [gwpy/gwpy](https://github.com/gwpy/gwpy) |
| 2 | Recover the signal with matched filtering | [gwastro/pycbc](https://github.com/gwastro/pycbc) |
| 3 | Infer masses, spins and distance | [bilby-dev/bilby](https://github.com/bilby-dev/bilby) |
| 4 | Speed up inference on a GPU with JAX | [GW-JAX-Team/Jim](https://github.com/GW-JAX-Team/Jim) |
| 5 | Combine many events into a population | [ColmTalbot/gwpopulation](https://github.com/ColmTalbot/gwpopulation) |

### [Compute in curved spacetime](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=curved-spacetime)

Derive tensors symbolically, trace light rays, then evolve black holes.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Compute connections and curvature symbolically | [sagemath/sage](https://github.com/sagemath/sage) |
| 2 | Plot geodesics around black holes | [einsteinpy/einsteinpy](https://github.com/einsteinpy/einsteinpy) |
| 3 | Get analytic orbits in Kerr spacetime | [BlackHolePerturbationToolkit/KerrGeodesics](https://github.com/BlackHolePerturbationToolkit/KerrGeodesics) |
| 4 | Ray-trace discs and spectral lines | [astro-group-bristol/Gradus.jl](https://github.com/astro-group-bristol/Gradus.jl) |
| 5 | Evolve the full Einstein equations | [GRTLCollaboration/GRChombo](https://github.com/GRTLCollaboration/GRChombo) |
| 6 | Follow the next-generation relativity code | [sxs-collaboration/spectre](https://github.com/sxs-collaboration/spectre) |

## Condensed Matter & Many-Body Physics

### [Band structure and phonons of a crystal](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=dft-bands-phonons)

Run density functional theory, then post-process bands, symmetry and vibrations.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Prepare structures and parse results | [materialsproject/pymatgen](https://github.com/materialsproject/pymatgen) |
| 2 | Find the space group and k-points | [spglib/spglib](https://github.com/spglib/spglib) |
| 3 | Run plane-wave DFT | [QEF/q-e](https://github.com/QEF/q-e) |
| 4 | Try atomic orbitals for larger cells | [deepmodeling/abacus-develop](https://github.com/deepmodeling/abacus-develop) |
| 5 | Compute phonons and thermal properties | [phonopy/phonopy](https://github.com/phonopy/phonopy) |
| 6 | Plot projected bands and Fermi surfaces | [romerogroup/pyprocar](https://github.com/romerogroup/pyprocar) |

### [Topological bands and transport](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=topological-bands)

Build a tight-binding model, find its invariants and compute its conductance.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Compute transport through nanostructures | [kwant-project/kwant](https://github.com/kwant-project/kwant) |
| 2 | Set up large tight-binding systems | [dean0x7d/pybinding](https://github.com/dean0x7d/pybinding) |
| 3 | Get a tight-binding model from DFT | [wannier-developers/wannier90](https://github.com/wannier-developers/wannier90) |
| 4 | Compute topological invariants | [Z2PackDev/Z2Pack](https://github.com/Z2PackDev/Z2Pack) |
| 5 | Plot surface states and search for nodes | [quanshengwu/wannier_tools](https://github.com/quanshengwu/wannier_tools) |
| 6 | Integrate Berry curvature for Hall responses | [wannier-berri/wannier-berri](https://github.com/wannier-berri/wannier-berri) |

### [Ground states of spin chains](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=spin-chains-dmrg)

Start exact on small chains, then use tensor networks and neural states.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Diagonalise small systems exactly | [weinbe58/QuSpin](https://github.com/weinbe58/QuSpin) |
| 2 | Run DMRG in Julia | [ITensor/ITensorMPS.jl](https://github.com/ITensor/ITensorMPS.jl) |
| 3 | Run DMRG and time evolution in Python | [tenpy/tenpy](https://github.com/tenpy/tenpy) |
| 4 | Contract arbitrary tensor networks | [jcmgray/quimb](https://github.com/jcmgray/quimb) |
| 5 | Use neural networks as wave functions | [netket/netket](https://github.com/netket/netket) |
| 6 | Move to continuum electrons with quantum Monte Carlo | [QMCPACK/qmcpack](https://github.com/QMCPACK/qmcpack) |

### [Magnets, spin waves and skyrmions](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=magnets-and-skyrmions)

Simulate magnetization from atoms to micrometres.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Define micromagnetic problems in Jupyter | [ubermag/ubermag](https://github.com/ubermag/ubermag) |
| 2 | Run micromagnetics on a GPU | [mumax/3](https://github.com/mumax/3) |
| 3 | Explore atomistic spins interactively | [spirit-code/spirit](https://github.com/spirit-code/spirit) |
| 4 | Compute spin waves and compare with neutron data | [SunnySuite/Sunny.jl](https://github.com/SunnySuite/Sunny.jl) |
| 5 | Include temperature with atomistic dynamics | [richard-evans/vampire](https://github.com/richard-evans/vampire) |

## Quantum Information & Computing

### [From a noisy circuit to error correction](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=quantum-error-correction)

Write a circuit, add noise, reduce it, then simulate a real code.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Write and transpile circuits | [Qiskit/qiskit](https://github.com/Qiskit/qiskit) |
| 2 | Simulate them with noise | [Qiskit/qiskit-aer](https://github.com/Qiskit/qiskit-aer) |
| 3 | Reduce errors without extra qubits | [unitaryfoundation/mitiq](https://github.com/unitaryfoundation/mitiq) |
| 4 | Sample stabilizer codes at high speed | [quantumlib/Stim](https://github.com/quantumlib/Stim) |
| 5 | Decode surface codes | [oscarhiggott/PyMatching](https://github.com/oscarhiggott/PyMatching) |
| 6 | Decode quantum LDPC codes | [quantumgizmos/ldpc](https://github.com/quantumgizmos/ldpc) |

### [Design and measure a superconducting qubit](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=qubit-hardware)

Find its spectrum, simulate its dynamics, then run the lab.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Compute spectra and matrix elements | [scqubits/scqubits](https://github.com/scqubits/scqubits) |
| 2 | Lay out the chip | [qiskit-community/qiskit-metal](https://github.com/qiskit-community/qiskit-metal) |
| 3 | Simulate decoherence | [qutip/qutip](https://github.com/qutip/qutip) |
| 4 | Optimise pulses with gradients on a GPU | [dynamiqs/dynamiqs](https://github.com/dynamiqs/dynamiqs) |
| 5 | Control the instruments | [microsoft/Qcodes](https://github.com/microsoft/Qcodes) |
| 6 | Drive qubits with an RFSoC board | [openquantumhardware/qick](https://github.com/openquantumhardware/qick) |

## Optics, Photonics & AMO Physics

### [Design a photonic chip component](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=photonic-chip)

Solve Maxwell's equations, draw the layout and simulate the circuit.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Find the modes and bands | [NanoComp/mpb](https://github.com/NanoComp/mpb) |
| 2 | Run finite-difference time-domain simulations | [NanoComp/meep](https://github.com/NanoComp/meep) |
| 3 | Optimise the shape with differentiable FDTD | [ymahlau/fdtdx](https://github.com/ymahlau/fdtdx) |
| 4 | Draw and check the layout | [gdsfactory/gdsfactory](https://github.com/gdsfactory/gdsfactory) |
| 5 | Simulate the whole circuit | [gdsfactory/sax](https://github.com/gdsfactory/sax) |

### [Lenses, telescopes and wavefronts](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=lens-and-telescope)

Trace rays through a lens, then propagate waves through a telescope.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Build intuition in the browser | [ricktu288/ray-optics](https://github.com/ricktu288/ray-optics) |
| 2 | Analyse real lens prescriptions | [mjhoptics/ray-optics](https://github.com/mjhoptics/ray-optics) |
| 3 | Design and optimise lenses in Python | [optiland/optiland](https://github.com/optiland/optiland) |
| 4 | Model diffraction and interferometry | [brandondube/prysm](https://github.com/brandondube/prysm) |
| 5 | Simulate adaptive optics and coronagraphs | [ehpor/hcipy](https://github.com/ehpor/hcipy) |

### [Rydberg atoms and trapped ions](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=cold-atoms)

Look up atomic properties, simulate cooling and run the experiment.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Compute alkali Rydberg properties | [nikolasibalic/ARC-Alkali-Rydberg-Calculator](https://github.com/nikolasibalic/ARC-Alkali-Rydberg-Calculator) |
| 2 | Compute interactions between Rydberg atoms | [pairinteraction/pairinteraction](https://github.com/pairinteraction/pairinteraction) |
| 3 | Simulate laser cooling and trapping | [JQIamo/pylcp](https://github.com/JQIamo/pylcp) |
| 4 | Program neutral-atom arrays | [pasqal-io/Pulser](https://github.com/pasqal-io/Pulser) |
| 5 | Control the experiment with nanosecond timing | [m-labs/artiq](https://github.com/m-labs/artiq) |

## Plasma Physics & Fusion

### [Confine a fusion plasma](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=fusion-equilibrium)

Compute an equilibrium, optimise the coils and predict the temperature.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Compute basic plasma parameters | [PlasmaPy/PlasmaPy](https://github.com/PlasmaPy/PlasmaPy) |
| 2 | Solve a tokamak equilibrium | [freegs-plasma/freegs](https://github.com/freegs-plasma/freegs) |
| 3 | Optimise a stellarator equilibrium | [PlasmaControl/DESC](https://github.com/PlasmaControl/DESC) |
| 4 | Design the coils | [hiddenSymmetries/simsopt](https://github.com/hiddenSymmetries/simsopt) |
| 5 | Evolve core temperature and density | [google-deepmind/torax](https://github.com/google-deepmind/torax) |
| 6 | Simulate edge turbulence | [boutproject/BOUT-dev](https://github.com/boutproject/BOUT-dev) |

## Fluid Dynamics, Turbulence & CFD

### [Your first CFD simulation](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=first-cfd)

Learn the numerics, run a solver, plot the flow, then couple it.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Learn Navier-Stokes in twelve steps | [barbagroup/CFDPython](https://github.com/barbagroup/CFDPython) |
| 2 | Run industrial finite-volume cases | [OpenFOAM/OpenFOAM-dev](https://github.com/OpenFOAM/OpenFOAM-dev) |
| 3 | Simulate and optimise aerodynamic shapes | [su2code/SU2](https://github.com/su2code/SU2) |
| 4 | Plot fields and streamlines | [pyvista/pyvista](https://github.com/pyvista/pyvista) |
| 5 | Couple the flow to a solid | [precice/precice](https://github.com/precice/precice) |

### [Resolve turbulence on a GPU](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=turbulence-dns)

Compare spectral, finite-difference and lattice Boltzmann methods.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Type in equations and solve them spectrally | [DedalusProject/dedalus](https://github.com/DedalusProject/dedalus) |
| 2 | Simulate flow past moving bodies in Julia | [WaterLily-jl/WaterLily.jl](https://github.com/WaterLily-jl/WaterLily.jl) |
| 3 | Run channel-flow direct simulations | [CaNS-World/CaNS](https://github.com/CaNS-World/CaNS) |
| 4 | Use spectral elements on supercomputers | [ExtremeFLOW/neko](https://github.com/ExtremeFLOW/neko) |
| 5 | Fill one GPU with lattice Boltzmann cells | [ProjectPhysX/FluidX3D](https://github.com/ProjectPhysX/FluidX3D) |

## Continuum Mechanics, FEM & Multiphysics

### [Solve a PDE with finite elements](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=finite-elements)

Make a mesh, write the weak form, solve and look at the result.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Generate the mesh | [meshpro/pygmsh](https://github.com/meshpro/pygmsh) |
| 2 | Learn assembly in pure Python | [kinnala/scikit-fem](https://github.com/kinnala/scikit-fem) |
| 3 | Write weak forms almost as on paper | [FEniCS/dolfinx](https://github.com/FEniCS/dolfinx) |
| 4 | Solve large linear systems | [petsc/petsc](https://github.com/petsc/petsc) |
| 5 | Go to high order and GPUs | [mfem/mfem](https://github.com/mfem/mfem) |
| 6 | Couple several physics in one model | [idaholab/moose](https://github.com/idaholab/moose) |

## Geophysics, Space & Atmospheric Physics

### [Detect and locate earthquakes](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=earthquakes)

Fetch waveforms, pick arrivals and simulate wave propagation.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Download and process seismograms | [obspy/obspy](https://github.com/obspy/obspy) |
| 2 | Pick phases with machine learning | [seisbench/seisbench](https://github.com/seisbench/seisbench) |
| 3 | Find repeating events with templates | [eqcorrscan/EQcorrscan](https://github.com/eqcorrscan/EQcorrscan) |
| 4 | Inspect waveforms and model sources | [pyrocko/pyrocko](https://github.com/pyrocko/pyrocko) |
| 5 | Simulate waves in 3D Earth models | [SPECFEM/specfem3d](https://github.com/SPECFEM/specfem3d) |

### [Work with weather and climate data](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=weather-and-climate)

Open gridded data, compute diagnostics, then run physical and AI models.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Open NetCDF and GRIB as labelled arrays | [pydata/xarray](https://github.com/pydata/xarray) |
| 2 | Draw maps | [SciTools/cartopy](https://github.com/SciTools/cartopy) |
| 3 | Compute meteorological diagnostics | [Unidata/MetPy](https://github.com/Unidata/MetPy) |
| 4 | Learn with simple climate models | [climlab/climlab](https://github.com/climlab/climlab) |
| 5 | Simulate ocean and atmosphere flows on a GPU | [CliMA/Oceananigans.jl](https://github.com/CliMA/Oceananigans.jl) |
| 6 | Run AI forecast models | [NVIDIA/earth2studio](https://github.com/NVIDIA/earth2studio) |

### [From the Sun to near-Earth space](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=space-weather)

Get solar images, extrapolate the magnetic field and follow the solar wind.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Find and plot solar data | [sunpy/sunpy](https://github.com/sunpy/sunpy) |
| 2 | Extrapolate the coronal magnetic field | [predsci/POT3D](https://github.com/predsci/POT3D) |
| 3 | Load data of heliophysics missions | [spedas/pyspedas](https://github.com/spedas/pyspedas) |
| 4 | Analyse radiation-belt data | [spacepy/spacepy](https://github.com/spacepy/spacepy) |
| 5 | Simulate the magnetosphere kinetically | [fmihpc/vlasiator](https://github.com/fmihpc/vlasiator) |

## Statistical, Nonlinear & Mathematical Physics

### [Molecular dynamics of matter](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=molecular-dynamics)

Run particles, sample rare events and measure structure.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Simulate solids, liquids and soft matter | [lammps/lammps](https://github.com/lammps/lammps) |
| 2 | Run particle simulations on a GPU from Python | [glotzerlab/hoomd-blue](https://github.com/glotzerlab/hoomd-blue) |
| 3 | Add electrostatics and hydrodynamics | [espressomd/espresso](https://github.com/espressomd/espresso) |
| 4 | Compute free energies | [plumed/plumed2](https://github.com/plumed/plumed2) |
| 5 | Measure order parameters | [glotzerlab/freud](https://github.com/glotzerlab/freud) |
| 6 | Analyse trajectories | [MDAnalysis/mdanalysis](https://github.com/MDAnalysis/mdanalysis) |

### [Explore chaos and bifurcations](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=chaos)

Integrate a system, measure how chaotic it is and find its equations.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Compute Lyapunov exponents and attractors | [JuliaDynamics/DynamicalSystems.jl](https://github.com/JuliaDynamics/DynamicalSystems.jl) |
| 2 | Pick from hundreds of chaotic systems | [GilpinLab/dysts](https://github.com/GilpinLab/dysts) |
| 3 | Follow solutions through bifurcations | [bifurcationkit/BifurcationKit.jl](https://github.com/bifurcationkit/BifurcationKit.jl) |
| 4 | Integrate large networks fast | [neurophysik/jitcode](https://github.com/neurophysik/jitcode) |
| 5 | Discover equations from data | [dynamicslab/pysindy](https://github.com/dynamicslab/pysindy) |

## AI4Physics & Scientific ML

### [Solve PDEs with neural networks](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=physics-informed-ml)

Fit one problem, learn a whole family, then train on public data.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Start with physics-informed networks | [lululxvi/deepxde](https://github.com/lululxvi/deepxde) |
| 2 | Apply training strategies that make them converge | [PredictiveIntelligenceLab/jaxpi](https://github.com/PredictiveIntelligenceLab/jaxpi) |
| 3 | Learn solution operators | [neuraloperator/neuraloperator](https://github.com/neuraloperator/neuraloperator) |
| 4 | Benchmark on standard problems | [pdebench/PDEBench](https://github.com/pdebench/PDEBench) |
| 5 | Train on 15 TB of simulations | [PolymathicAI/the_well](https://github.com/PolymathicAI/the_well) |
| 6 | Scale to industrial geometries | [NVIDIA/physicsnemo](https://github.com/NVIDIA/physicsnemo) |

### [Infer parameters and discover formulas](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=infer-and-discover)

When the likelihood has no formula, or the law is unknown.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Infer parameters from a simulator | [sbi-dev/sbi](https://github.com/sbi-dev/sbi) |
| 2 | Compute evidence with nested sampling | [joshspeagle/dynesty](https://github.com/joshspeagle/dynesty) |
| 3 | Cross-check difficult posteriors | [JohannesBuchner/UltraNest](https://github.com/JohannesBuchner/UltraNest) |
| 4 | Search for compact formulas | [astroautomata/PySR](https://github.com/astroautomata/PySR) |
| 5 | Keep the units consistent while searching | [WassimTenachi/PhySO](https://github.com/WassimTenachi/PhySO) |
| 6 | Differentiate through ODE solvers | [patrick-kidger/diffrax](https://github.com/patrick-kidger/diffrax) |

## Instrumentation, DAQ & Data Analysis

### [Automate a lab experiment](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=lab-automation)

Talk to instruments, run scans, then fit the data with uncertainties.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Send commands to an instrument | [pyvisa/pyvisa](https://github.com/pyvisa/pyvisa) |
| 2 | Use ready-made drivers and live plots | [pymeasure/pymeasure](https://github.com/pymeasure/pymeasure) |
| 3 | Get a full scanning GUI | [PyMoDAQ/PyMoDAQ](https://github.com/PyMoDAQ/PyMoDAQ) |
| 4 | Run scans at a beamline | [bluesky/bluesky](https://github.com/bluesky/bluesky) |
| 5 | Fit models to the data | [lmfit/lmfit-py](https://github.com/lmfit/lmfit-py) |
| 6 | Propagate the errors | [lmfit/uncertainties](https://github.com/lmfit/uncertainties) |

### [Reduce X-ray and neutron data](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=xray-and-neutron)

From detector images to a structural model.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Integrate detector images into curves | [silx-kit/pyFAI](https://github.com/silx-kit/pyFAI) |
| 2 | Reduce neutron scattering data | [mantidproject/mantid](https://github.com/mantidproject/mantid) |
| 3 | Fit small-angle scattering | [SasView/sasview](https://github.com/SasView/sasview) |
| 4 | Fit reflectivity | [refnx/refnx](https://github.com/refnx/refnx) |
| 5 | Simulate the instrument itself | [mccode-dev/McCode](https://github.com/mccode-dev/McCode) |
| 6 | Reconstruct tomograms | [tomopy/tomopy](https://github.com/tomopy/tomopy) |

## General Physics, Education & Curated Lists

### [Teach physics with simulations](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=teach-physics)

Show it in 3D, measure it on video and animate the derivation.

| Step | What you do | Tool |
|---:|---|---|
| 1 | Script 3D scenes in a few lines | [vpython/vpython-jupyter](https://github.com/vpython/vpython-jupyter) |
| 2 | Open ready-made simulations in the browser | [myphysicslab/myphysicslab](https://github.com/myphysicslab/myphysicslab) |
| 3 | Measure motion from a video | [OpenSourcePhysics/tracker](https://github.com/OpenSourcePhysics/tracker) |
| 4 | Build circuits that move | [pfalstad/circuitjs1](https://github.com/pfalstad/circuitjs1) |
| 5 | Animate equations | [ManimCommunity/manim](https://github.com/ManimCommunity/manim) |
| 6 | Let the computer check units | [hgrecco/pint](https://github.com/hgrecco/pint) |
