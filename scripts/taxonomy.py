"""
OpenPhysIndex 16-Domain Physics Taxonomy, Disambiguator & Quality Scorer.

Classifies open-source physics software across 16 physics domains and 80 subfields,
while filtering out the many software products that merely borrow physics words:
Electron/Atom/Meson/Proton/Neutron/Quasar/Meteor/Pulsar/Telescope.nvim, KDE Plasma,
Fusion 360, functional-programming "optics", MXNet Gluon, the Muon optimizer,
Photon game networking, particles.js, post-quantum cryptography, Quantumult proxy
rules, laser engravers, weather widgets, game-only physics engines, and more.
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any

# ---------------------------------------------------------------------------
# 16 Primary Physics Domains + 80 Subfields
# ---------------------------------------------------------------------------

DOMAINS: list[dict[str, Any]] = [
    {
        "id": "hep-particle",
        "name_zh": "粒子物理与高能物理",
        "name_en": "Particle & High-Energy Physics",
        "desc_zh": "事件产生器、探测器模拟与重建、列式数据分析、唯象学与新物理、中微子、格点 QCD 与散射振幅。",
        "desc_en": "Event generators, detector simulation & reconstruction, columnar analysis, phenomenology & BSM, neutrinos, lattice QCD and amplitudes.",
        "icon": "Atom",
        "subcategories": [
            {"id": "event-generators", "name_zh": "事件产生器与矩阵元", "name_en": "Event Generators & Matrix Elements"},
            {"id": "detector-simulation", "name_zh": "探测器模拟与重建", "name_en": "Detector Simulation & Reconstruction"},
            {"id": "hep-analysis", "name_zh": "高能数据分析与列式处理", "name_en": "HEP Data Analysis & Columnar Tools"},
            {"id": "pheno-bsm", "name_zh": "唯象学与超出标准模型", "name_en": "Phenomenology & BSM"},
            {"id": "neutrino-astroparticle", "name_zh": "中微子与天体粒子物理", "name_en": "Neutrino & Astroparticle"},
            {"id": "lattice-qcd", "name_zh": "格点 QCD 与格点场论", "name_en": "Lattice QCD & Field Theory"},
            {"id": "amplitudes-loops", "name_zh": "费曼图、圈积分与散射振幅", "name_en": "Feynman Diagrams, Loops & Amplitudes"},
        ],
    },
    {
        "id": "nuclear-radiation",
        "name_zh": "核物理与辐射输运",
        "name_en": "Nuclear & Radiation Physics",
        "desc_zh": "核结构与核反应、反应堆物理与中子输运、辐射剂量与医学物理、核数据与衰变链。",
        "desc_en": "Nuclear structure & reactions, reactor physics & neutron transport, dosimetry & medical physics, nuclear data & decay.",
        "icon": "Radiation",
        "subcategories": [
            {"id": "nuclear-structure", "name_zh": "核结构与核反应", "name_en": "Nuclear Structure & Reactions"},
            {"id": "reactor-neutronics", "name_zh": "反应堆物理与中子输运", "name_en": "Reactor Physics & Neutron Transport"},
            {"id": "radiation-medical", "name_zh": "辐射输运与医学物理", "name_en": "Radiation Transport & Medical Physics"},
            {"id": "nuclear-data", "name_zh": "核数据与放射性衰变", "name_en": "Nuclear Data & Decay"},
        ],
    },
    {
        "id": "accelerator-beam",
        "name_zh": "加速器与束流物理",
        "name_en": "Accelerator & Beam Physics",
        "desc_zh": "束流动力学与粒子追踪、空间电荷与集体效应、自由电子激光与同步辐射、激光等离子体尾场加速。",
        "desc_en": "Beam dynamics & tracking, space charge & collective effects, FELs & synchrotron light, laser-plasma wakefield acceleration.",
        "icon": "Orbit",
        "subcategories": [
            {"id": "beam-dynamics", "name_zh": "束流动力学与粒子追踪", "name_en": "Beam Dynamics & Tracking"},
            {"id": "collective-effects", "name_zh": "空间电荷与集体效应", "name_en": "Space Charge & Collective Effects"},
            {"id": "light-sources-fel", "name_zh": "自由电子激光与同步辐射光源", "name_en": "FELs & Synchrotron Light Sources"},
            {"id": "laser-plasma-accel", "name_zh": "激光等离子体与尾场加速", "name_en": "Laser-Plasma & Wakefield Acceleration"},
        ],
    },
    {
        "id": "astro-cosmo",
        "name_zh": "天体物理与宇宙学",
        "name_en": "Astrophysics & Cosmology",
        "desc_zh": "天文核心库与数据处理、宇宙学与大尺度结构、天体流体与 N 体模拟、恒星行星与天体力学、射电与高能天文。",
        "desc_en": "Astronomy core libraries, cosmology & large-scale structure, astrophysical simulation, stars, planets & celestial mechanics, radio & high-energy astronomy.",
        "icon": "Telescope",
        "subcategories": [
            {"id": "astro-core", "name_zh": "天文核心库与数据处理", "name_en": "Astronomy Core Libraries & Data"},
            {"id": "cosmology", "name_zh": "宇宙学与大尺度结构", "name_en": "Cosmology & Large-Scale Structure"},
            {"id": "astro-simulation", "name_zh": "天体流体与 N 体模拟", "name_en": "Astrophysical Simulation & N-Body"},
            {"id": "stars-planets-celestial", "name_zh": "恒星、系外行星与天体力学", "name_en": "Stars, Exoplanets & Celestial Mechanics"},
            {"id": "radio-highenergy-instr", "name_zh": "射电、高能天文与仪器", "name_en": "Radio, High-Energy & Instrumentation"},
        ],
    },
    {
        "id": "gravitation-gw",
        "name_zh": "引力、相对论与引力波",
        "name_en": "Gravitation, Relativity & Gravitational Waves",
        "desc_zh": "引力波数据分析与参数估计、数值相对论、波形模型与后牛顿、广义相对论工具、测地线与黑洞成像。",
        "desc_en": "GW data analysis & parameter estimation, numerical relativity, waveform models & PN, GR tools, geodesics and black-hole imaging.",
        "icon": "Waves",
        "subcategories": [
            {"id": "gw-data-analysis", "name_zh": "引力波数据分析与参数估计", "name_en": "GW Data Analysis & Inference"},
            {"id": "numerical-relativity", "name_zh": "数值相对论与 GRMHD", "name_en": "Numerical Relativity & GRMHD"},
            {"id": "waveforms-pn", "name_zh": "波形模型、后牛顿与微扰", "name_en": "Waveforms, PN & Perturbation Theory"},
            {"id": "gr-tools-blackholes", "name_zh": "广义相对论工具与黑洞", "name_en": "GR Tools, Geodesics & Black Holes"},
        ],
    },
    {
        "id": "condensed-matter",
        "name_zh": "凝聚态与量子多体",
        "name_en": "Condensed Matter & Many-Body Physics",
        "desc_zh": "张量网络与 DMRG、量子蒙卡与多体方法、拓扑与量子输运、能带与第一性原理固体、磁性与超导。",
        "desc_en": "Tensor networks & DMRG, QMC & many-body methods, topology & quantum transport, band structure & first-principles solids, magnetism & superconductivity.",
        "icon": "Grid3x3",
        "subcategories": [
            {"id": "tensor-networks", "name_zh": "张量网络与 DMRG", "name_en": "Tensor Networks & DMRG"},
            {"id": "qmc-manybody", "name_zh": "量子蒙卡与多体方法", "name_en": "Quantum Monte Carlo & Many-Body Methods"},
            {"id": "topology-transport", "name_zh": "拓扑物态与量子输运", "name_en": "Topology & Quantum Transport"},
            {"id": "band-structure-solids", "name_zh": "能带与第一性原理固体", "name_en": "Band Structure & First-Principles Solids"},
            {"id": "magnetism-superconductivity", "name_zh": "磁性、自旋与超导", "name_en": "Magnetism, Spin & Superconductivity"},
        ],
    },
    {
        "id": "quantum-information",
        "name_zh": "量子信息与量子计算",
        "name_en": "Quantum Information & Computing",
        "desc_zh": "量子计算框架与线路、量子模拟器、开放量子系统、量子纠错与控制、量子比特硬件与量子网络。",
        "desc_en": "Quantum SDKs & circuits, simulators, open quantum systems, error correction & control, qubit hardware and quantum networks.",
        "icon": "Cpu",
        "subcategories": [
            {"id": "qc-frameworks", "name_zh": "量子计算框架与算法", "name_en": "Quantum SDKs, Circuits & Algorithms"},
            {"id": "quantum-simulators", "name_zh": "量子线路模拟器", "name_en": "Quantum Circuit Simulators"},
            {"id": "open-quantum-systems", "name_zh": "开放量子系统与量子动力学", "name_en": "Open Quantum Systems & Dynamics"},
            {"id": "qec-control", "name_zh": "量子纠错、表征与控制", "name_en": "Error Correction, Characterization & Control"},
            {"id": "hardware-networks", "name_zh": "量子比特硬件与量子网络", "name_en": "Qubit Hardware & Quantum Networks"},
        ],
    },
    {
        "id": "optics-amo",
        "name_zh": "光学、光子学与原子分子物理",
        "name_en": "Optics, Photonics & AMO Physics",
        "desc_zh": "电磁场求解、光学设计与光线追迹、激光与非线性超快光学、集成光子学、原子结构与谱线、冷原子与量子光学。",
        "desc_en": "EM solvers, optical design & ray tracing, lasers & ultrafast nonlinear optics, integrated photonics, atomic structure & line lists, cold atoms & quantum optics.",
        "icon": "Aperture",
        "subcategories": [
            {"id": "em-solvers", "name_zh": "电磁场求解 (FDTD/FEM/RCWA)", "name_en": "Electromagnetic Solvers (FDTD/FEM/RCWA)"},
            {"id": "optical-design", "name_zh": "光学设计、衍射与波前", "name_en": "Optical Design, Diffraction & Wavefronts"},
            {"id": "lasers-nonlinear-ultrafast", "name_zh": "激光、非线性与超快光学", "name_en": "Lasers, Nonlinear & Ultrafast Optics"},
            {"id": "integrated-photonics", "name_zh": "集成光子学与硅光", "name_en": "Integrated & Silicon Photonics"},
            {"id": "atomic-spectra", "name_zh": "原子结构、谱线与光谱数据库", "name_en": "Atomic Structure, Spectra & Line Lists"},
            {"id": "cold-atoms-quantum-optics", "name_zh": "冷原子、离子阱与量子光学", "name_en": "Cold Atoms, Ions & Quantum Optics"},
        ],
    },
    {
        "id": "plasma-fusion",
        "name_zh": "等离子体物理与聚变",
        "name_en": "Plasma Physics & Fusion",
        "desc_zh": "粒子网格与动理学模拟、回旋动理学与输运、磁流体平衡与仿星器优化、等离子体诊断与集成建模。",
        "desc_en": "Particle-in-cell & kinetic codes, gyrokinetics & transport, MHD equilibrium & stellarator optimization, diagnostics & integrated modeling.",
        "icon": "Zap",
        "subcategories": [
            {"id": "pic-kinetic", "name_zh": "粒子网格 (PIC) 与动理学", "name_en": "Particle-in-Cell & Kinetic"},
            {"id": "gyrokinetic-transport", "name_zh": "回旋动理学与边界输运", "name_en": "Gyrokinetics & Edge Transport"},
            {"id": "mhd-equilibrium", "name_zh": "磁流体、平衡与仿星器", "name_en": "MHD, Equilibrium & Stellarators"},
            {"id": "plasma-diagnostics", "name_zh": "等离子体诊断与集成建模", "name_en": "Plasma Diagnostics & Integrated Modeling"},
        ],
    },
    {
        "id": "fluids-cfd",
        "name_zh": "流体力学、湍流与 CFD",
        "name_en": "Fluid Dynamics, Turbulence & CFD",
        "desc_zh": "通用 CFD 求解器、谱方法与湍流、格子玻尔兹曼与粒子方法、多相流与燃烧、空气与气体动力学。",
        "desc_en": "General CFD solvers, spectral methods & turbulence, lattice Boltzmann & particle methods, multiphase & reacting flows, aero & gas dynamics.",
        "icon": "Wind",
        "subcategories": [
            {"id": "cfd-solvers", "name_zh": "通用 CFD 求解器", "name_en": "General CFD Solvers"},
            {"id": "spectral-turbulence", "name_zh": "谱方法、湍流与流动稳定性", "name_en": "Spectral Methods, Turbulence & Stability"},
            {"id": "lbm-particle-methods", "name_zh": "格子玻尔兹曼与粒子方法", "name_en": "Lattice Boltzmann & Particle Methods"},
            {"id": "multiphase-combustion", "name_zh": "多相流、燃烧与复杂流体", "name_en": "Multiphase, Combustion & Complex Fluids"},
            {"id": "aero-gas-dynamics", "name_zh": "空气动力学与气体动力学", "name_en": "Aerodynamics & Gas Dynamics"},
        ],
    },
    {
        "id": "continuum-multiphysics",
        "name_zh": "连续介质、有限元与多物理场",
        "name_en": "Continuum Mechanics, FEM & Multiphysics",
        "desc_zh": "有限元与 PDE 框架、固体与结构力学、声学与振动、网格与数值求解器、经典力学与多体动力学。",
        "desc_en": "FEM & PDE frameworks, solid & structural mechanics, acoustics & vibration, meshing & numerical solvers, classical & multibody dynamics.",
        "icon": "Boxes",
        "subcategories": [
            {"id": "fem-pde-frameworks", "name_zh": "有限元与 PDE 框架", "name_en": "FEM & PDE Frameworks"},
            {"id": "solid-structural", "name_zh": "固体、断裂与结构力学", "name_en": "Solid, Fracture & Structural Mechanics"},
            {"id": "acoustics-vibration", "name_zh": "声学、波动与振动", "name_en": "Acoustics, Waves & Vibration"},
            {"id": "meshing-numerics", "name_zh": "网格生成与数值求解器", "name_en": "Meshing & Numerical Solvers"},
            {"id": "multibody-classical", "name_zh": "经典力学与多体动力学", "name_en": "Classical & Multibody Dynamics"},
        ],
    },
    {
        "id": "geo-space",
        "name_zh": "地球、空间与大气物理",
        "name_en": "Geophysics, Space & Atmospheric Physics",
        "desc_zh": "地震学与地球动力学、太阳与日球物理、空间等离子体与磁层电离层、大气海洋与气候物理、地球物理反演与成像。",
        "desc_en": "Seismology & geodynamics, solar & heliophysics, space plasma & magnetosphere, atmosphere-ocean-climate physics, geophysical inversion & imaging.",
        "icon": "Globe",
        "subcategories": [
            {"id": "seismology-geodynamics", "name_zh": "地震学与地球动力学", "name_en": "Seismology & Geodynamics"},
            {"id": "solar-heliophysics", "name_zh": "太阳与日球物理", "name_en": "Solar & Heliophysics"},
            {"id": "space-magnetosphere", "name_zh": "空间物理、磁层与电离层", "name_en": "Space Physics, Magnetosphere & Ionosphere"},
            {"id": "atmos-ocean-climate", "name_zh": "大气、海洋与气候物理", "name_en": "Atmosphere, Ocean & Climate Physics"},
            {"id": "geophysical-inversion", "name_zh": "地球物理反演与成像", "name_en": "Geophysical Inversion & Imaging"},
        ],
    },
    {
        "id": "stat-nonlinear",
        "name_zh": "统计、非线性与数学物理",
        "name_en": "Statistical, Nonlinear & Mathematical Physics",
        "desc_zh": "物理符号计算与数学物理、统计力学与蒙特卡洛、非线性动力学与复杂系统、软物质、活性物质与生物物理。",
        "desc_en": "Symbolic & mathematical physics, statistical mechanics & Monte Carlo, nonlinear dynamics & complex systems, soft, active & biological physics.",
        "icon": "Sigma",
        "subcategories": [
            {"id": "symbolic-math-physics", "name_zh": "符号计算、场论与数学物理", "name_en": "Symbolic, Field Theory & Mathematical Physics"},
            {"id": "stat-mech-mc", "name_zh": "统计力学与蒙特卡洛", "name_en": "Statistical Mechanics & Monte Carlo"},
            {"id": "nonlinear-chaos", "name_zh": "非线性动力学、混沌与复杂系统", "name_en": "Nonlinear Dynamics, Chaos & Complex Systems"},
            {"id": "soft-active-bio", "name_zh": "软物质、活性物质与生物物理", "name_en": "Soft, Active & Biological Physics"},
        ],
    },
    {
        "id": "ai4physics",
        "name_zh": "物理 AI 与科学机器学习",
        "name_en": "AI4Physics & Scientific ML",
        "desc_zh": "物理信息神经网络与神经算子、基于模拟的推断、高能与天体机器学习、可微物理模拟、物理数据集与基础模型、符号回归。",
        "desc_en": "PINNs & neural operators, simulation-based inference, ML for HEP & astro, differentiable simulators, physics datasets & foundation models, symbolic regression.",
        "icon": "Sparkles",
        "subcategories": [
            {"id": "pinn-neural-operators", "name_zh": "物理信息神经网络与神经算子", "name_en": "PINNs & Neural Operators"},
            {"id": "sbi-bayesian", "name_zh": "基于模拟的推断与贝叶斯采样", "name_en": "Simulation-Based Inference & Sampling"},
            {"id": "ml-hep-astro", "name_zh": "高能与天体物理机器学习", "name_en": "ML for HEP & Astrophysics"},
            {"id": "differentiable-simulation", "name_zh": "可微物理与 GPU 模拟", "name_en": "Differentiable & GPU Physics Simulation"},
            {"id": "physics-datasets-fm", "name_zh": "物理数据集、基准与基础模型", "name_en": "Physics Datasets, Benchmarks & Foundation Models"},
            {"id": "symbolic-regression", "name_zh": "符号回归与方程发现", "name_en": "Symbolic Regression & Equation Discovery"},
        ],
    },
    {
        "id": "instrumentation-data",
        "name_zh": "实验仪器、数据采集与分析",
        "name_en": "Instrumentation, DAQ & Data Analysis",
        "desc_zh": "实验控制与测量框架、实时控制与 FPGA、大科学装置控制系统、探测器读出、中子与 X 射线散射、拟合与不确定度。",
        "desc_en": "Lab control & measurement, real-time control & FPGA, facility control systems, detector readout & DAQ, neutron & X-ray scattering, fitting & uncertainty.",
        "icon": "Gauge",
        "subcategories": [
            {"id": "lab-control", "name_zh": "实验控制与测量框架", "name_en": "Lab Control & Measurement Frameworks"},
            {"id": "realtime-fpga", "name_zh": "实时控制、锁相与 FPGA", "name_en": "Real-Time Control, Locking & FPGA"},
            {"id": "facility-control", "name_zh": "大科学装置控制系统", "name_en": "Facility & Beamline Control Systems"},
            {"id": "detector-daq", "name_zh": "探测器读出与数据采集", "name_en": "Detector Readout & DAQ"},
            {"id": "scattering-imaging", "name_zh": "中子/X 射线散射与成像", "name_en": "Neutron & X-ray Scattering and Imaging"},
            {"id": "fitting-uncertainty", "name_zh": "拟合、统计与不确定度", "name_en": "Fitting, Statistics & Uncertainty"},
        ],
    },
    {
        "id": "general-education",
        "name_zh": "通用物理、教学与资源导航",
        "name_en": "General Physics, Education & Curated Lists",
        "desc_zh": "交互仿真与课件、物理可视化、单位与物理常数、资源导航清单，以及通用计算物理代码。",
        "desc_en": "Interactive simulations & courseware, physics visualization, units & constants, curated lists, and general computational physics code.",
        "icon": "BookOpen",
        "subcategories": [
            {"id": "edu-simulations", "name_zh": "交互仿真、课件与教材代码", "name_en": "Interactive Simulations & Courseware"},
            {"id": "physics-viz", "name_zh": "物理与科学可视化", "name_en": "Physics & Scientific Visualization"},
            {"id": "units-constants", "name_zh": "单位、物理常数与计算器", "name_en": "Units, Constants & Calculators"},
            {"id": "awesome-directories", "name_zh": "资源导航与学习清单", "name_en": "Awesome Lists & Learning Resources"},
            {"id": "general-computational", "name_zh": "通用计算物理代码", "name_en": "General Computational Physics"},
        ],
    },
]

DOMAIN_INDEX = {d["id"]: i for i, d in enumerate(DOMAINS)}
SUBCATEGORY_LIST: list[dict[str, str]] = []
SUBCATEGORY_INDEX: dict[str, int] = {}
for _dom in DOMAINS:
    for _sub in _dom["subcategories"]:
        SUBCATEGORY_INDEX[_sub["id"]] = len(SUBCATEGORY_LIST)
        SUBCATEGORY_LIST.append({**_sub, "domain_id": _dom["id"]})

GENERIC_SUBCATEGORIES = {"general-computational"}
FALLBACK_DOMAIN = "general-education"
FALLBACK_SUBCATEGORY = "general-computational"

# ---------------------------------------------------------------------------
# 13 Platforms & 29 Discovery Sources (29-bit safe for JS bitwise ops)
# ---------------------------------------------------------------------------

PLATFORMS: list[dict[str, str]] = [
    {"id": "github", "name_zh": "GitHub", "name_en": "GitHub"},
    {"id": "gitlab", "name_zh": "GitLab（含 CERN/LIGO 等机构）", "name_en": "GitLab & Institutional Forges"},
    {"id": "hepforge", "name_zh": "HepForge 高能软件托管", "name_en": "HepForge"},
    {"id": "ascl", "name_zh": "ASCL 天体物理源码库", "name_en": "ASCL Astrophysics Library"},
    {"id": "physics-dir", "name_zh": "物理垂直目录与 RSD", "name_en": "Physics Directories & RSDs"},
    {"id": "swmath", "name_zh": "swMATH / zbMATH 软件", "name_en": "swMATH / zbMATH Open"},
    {"id": "conda-pypi", "name_zh": "PyPI / Conda / Spack / Debian", "name_en": "PyPI, Conda, Spack & Debian"},
    {"id": "julia-matlab", "name_zh": "Julia / MATLAB 生态", "name_en": "Julia & MATLAB"},
    {"id": "zenodo", "name_zh": "Zenodo / Figshare 归档", "name_en": "Zenodo & Figshare"},
    {"id": "huggingface", "name_zh": "Hugging Face 模型/数据集", "name_en": "Hugging Face Hub"},
    {"id": "journals", "name_zh": "同行评议软件期刊", "name_en": "Peer-Reviewed Journals"},
    {"id": "sourceforge", "name_zh": "SourceForge 经典软件", "name_en": "SourceForge"},
    {"id": "academic-web", "name_zh": "学术官网与独立软件", "name_en": "Academic & Standalone"},
]

PLATFORM_INDEX: dict[str, int] = {p["id"]: i for i, p in enumerate(PLATFORMS)}

PLATFORM_ALIASES: dict[str, str] = {
    "codeberg": "gitlab",
    "bitbucket": "gitlab",
    "gitlab-inst": "gitlab",
    "cern-gitlab": "gitlab",
    "ligo-gitlab": "gitlab",
    "hf": "huggingface",
    "figshare": "zenodo",
    "conda": "conda-pypi",
    "conda-forge": "conda-pypi",
    "pypi": "conda-pypi",
    "spack": "conda-pypi",
    "debian": "conda-pypi",
    "cran": "conda-pypi",
    "crates": "conda-pypi",
    "npm": "conda-pypi",
    "hsf": "physics-dir",
    "astropy": "physics-dir",
    "qiskit": "physics-dir",
    "rsd": "physics-dir",
    "helmholtz": "physics-dir",
    "zbmath": "swmath",
    "openalex": "journals",
    "journal": "journals",
    "julia": "julia-matlab",
    "matlab": "julia-matlab",
    "academic": "academic-web",
    "standalone": "academic-web",
}

SOURCES: list[str] = [
    "topic", "readme", "org", "awesome", "joss", "crates", "npm", "seed", "arxiv",
    "gitlab", "hepforge", "ascl", "hsf", "astropy", "qiskit", "rsd", "swmath",
    "conda", "pypi", "spack", "debian", "julia", "matlab",
    "zenodo", "figshare", "huggingface", "openalex", "sourceforge", "academic",
]

SOURCE_BIT: dict[str, int] = {s: (1 << i) for i, s in enumerate(SOURCES)}

SOURCE_ALIASES: dict[str, str] = {
    "codeberg": "gitlab",
    "bitbucket": "gitlab",
    "cern-gitlab": "gitlab",
    "conda-forge": "conda",
    "ecosystems": "pypi",
    "cran": "pypi",
    "helmholtz": "rsd",
    "scikit-hep": "hsf",
    "zbmath": "swmath",
    "juliahub": "julia",
    "hf": "huggingface",
    "inspire": "arxiv",
    "non_github_seed": "seed",
    "curated": "seed",
}


def normalize_platform(platform: str | None) -> str:
    p = (platform or "github").strip().lower()
    if p in PLATFORM_INDEX:
        return p
    return PLATFORM_ALIASES.get(p, "academic-web")


def normalize_source(source: str | None) -> str | None:
    if not source:
        return None
    base = source.strip().lower().split(":")[0]
    if base in SOURCE_BIT:
        return base
    return SOURCE_ALIASES.get(base)


# ---------------------------------------------------------------------------
# Strict Topics vs Ambiguous Topics & False-Positive Traps
# ---------------------------------------------------------------------------

STRICT_PHYS_TOPICS = {
    # General
    "physics", "computational-physics", "theoretical-physics", "experimental-physics",
    "physics-simulation", "physics-simulations", "mathematical-physics", "applied-physics",
    "physics-education", "physics-informed-neural-networks", "physics-informed", "pinn", "pinns",
    "scientific-machine-learning", "sciml", "neural-operators", "neural-operator",
    "simulation-based-inference", "symbolic-regression", "differentiable-physics",
    # HEP & nuclear
    "particle-physics", "high-energy-physics", "hep", "hep-ex", "hep-ph", "hep-th", "hep-lat",
    "scikit-hep", "root-cern", "cern-root", "cern", "lhc", "atlas-experiment", "lhcb", "alice-experiment",
    "geant4", "pythia", "pythia8", "madgraph", "delphes", "event-generator", "monte-carlo-event-generator",
    "jet-tagging", "collider-physics", "phenomenology", "beyond-standard-model", "dark-matter",
    "neutrino", "neutrinos", "neutrino-physics", "cosmic-rays", "astroparticle-physics", "lattice-qcd", "qcd",
    "lattice-field-theory", "lattice-gauge-theory", "quantum-field-theory", "feynman-diagrams", "scattering-amplitudes",
    "nuclear-physics", "nuclear-engineering", "nuclear-data", "neutronics", "reactor-physics", "medical-physics",
    "radiation-transport", "dosimetry", "radiotherapy", "openmc",
    "accelerator-physics", "beam-dynamics", "particle-accelerator", "particle-accelerators", "free-electron-laser",
    "synchrotron-radiation", "wakefield-acceleration",
    # Astro / GR
    "astronomy", "astrophysics", "astrophysical", "cosmology", "astropy", "astroquery", "astronomical-data",
    "radio-astronomy", "exoplanet", "exoplanets", "exoplanet-detection", "stellar-evolution", "galaxies",
    "galaxy-formation", "n-body", "nbody", "n-body-simulation", "celestial-mechanics", "orbital-mechanics",
    "astrodynamics", "gravitational-waves", "gravitational-wave", "ligo", "pulsar-timing", "pulsars",
    "general-relativity", "numerical-relativity", "black-holes", "black-hole", "einstein-equations",
    "cmb", "large-scale-structure", "weak-lensing", "gravitational-lensing", "heliophysics", "solar-physics",
    "space-physics", "space-weather", "magnetosphere", "ionosphere", "sunpy", "spacepy", "planetary-science",
    # Condensed matter / quantum
    "condensed-matter", "condensed-matter-physics", "solid-state-physics", "many-body-physics", "quantum-many-body",
    "tensor-networks", "tensor-network", "dmrg", "matrix-product-states", "quantum-monte-carlo", "dmft",
    "exact-diagonalization", "hubbard-model", "ising-model", "spin-chains", "topological-insulators",
    "topological-materials", "quantum-transport", "band-structure", "wannier-functions", "phonons",
    "micromagnetics", "spintronics", "magnetism", "superconductivity", "superconductors",
    "quantum-computing", "quantum-computation", "quantum-information", "quantum-algorithms", "quantum-circuit",
    "quantum-circuits", "quantum-simulator", "quantum-simulation", "quantum-machine-learning", "quantum-programming",
    "qiskit", "cirq", "pennylane", "qutip", "quantum-error-correction", "quantum-control", "quantum-optimal-control",
    "superconducting-qubits", "trapped-ions", "neutral-atoms", "quantum-networks", "quantum-key-distribution",
    "quantum-mechanics", "quantum-physics", "quantum-optics", "open-quantum-systems", "quantum-dynamics",
    # Optics / AMO / plasma
    "optics", "photonics", "nanophotonics", "silicon-photonics", "integrated-photonics", "fdtd", "metasurfaces",
    "metamaterials", "computational-electromagnetics", "electromagnetism", "electromagnetics", "electrodynamics",
    "maxwell-equations", "laser-physics", "nonlinear-optics", "ultrafast-optics", "fiber-optics",
    "optical-design", "ray-optics", "adaptive-optics", "diffraction", "atomic-physics", "amo-physics",
    "cold-atoms", "ultracold-atoms", "bose-einstein-condensate", "rydberg-atoms", "spectral-lines",
    "plasma-physics", "fusion-energy", "nuclear-fusion", "tokamak", "stellarator", "particle-in-cell",
    "magnetohydrodynamics", "mhd", "gyrokinetics", "plasmapy",
    # Fluids / continuum / geo
    "fluid-dynamics", "fluid-mechanics", "computational-fluid-dynamics", "cfd", "openfoam", "turbulence",
    "navier-stokes", "lattice-boltzmann", "lattice-boltzmann-method", "smoothed-particle-hydrodynamics", "sph",
    "multiphase-flow", "aerodynamics", "fluid-simulation", "continuum-mechanics", "solid-mechanics",
    "finite-element-method", "finite-element-analysis", "fenics", "acoustics", "computational-acoustics",
    "classical-mechanics", "multibody-dynamics", "rigid-body-dynamics", "geophysics", "seismology",
    "geodynamics", "seismic-imaging", "obspy", "atmospheric-physics", "atmospheric-science", "meteorology",
    "climate-modeling", "physical-oceanography", "geophysical-fluid-dynamics",
    # Stat / nonlinear / bio
    "statistical-physics", "statistical-mechanics", "nonlinear-dynamics", "chaos-theory", "dynamical-systems",
    "complex-systems", "soft-matter", "active-matter", "granular-materials", "biophysics", "biological-physics",
    "thermodynamics", "statistical-thermodynamics",
    # Instrumentation
    "neutron-scattering", "x-ray-scattering", "small-angle-scattering", "synchrotron", "epics",
    "tango-controls", "qcodes", "experiment-control", "instrument-control",
    "physical-constants", "physical-units", "units-of-measurement",
}

AMBIGUOUS_TOPICS = {
    "quantum", "particle", "particles", "plasma", "fusion", "laser", "lasers", "photon", "photons",
    "electron", "electrons", "gravity", "relativity", "orbit", "orbits", "simulation", "simulations",
    "monte-carlo", "monte-carlo-simulation", "physics-engine", "physics-2d", "physics-3d", "rigid-body",
    "spectroscopy", "spectrum", "waves", "wave", "lattice", "spin", "magnetic", "nuclear", "radiation",
    "telescope", "space", "solar", "weather", "climate", "ocean", "optimization", "fem", "mesh",
    "fourier", "signal-processing", "numerical-methods", "scientific-computing", "hpc", "pde", "ode",
}

MEGA_NON_PHYS_ORGS = {
    "bytedance", "google-deepmind", "facebookresearch", "google", "google-research", "microsoft",
    "facebook", "meta", "openai", "anthropic", "ollama", "langchain-ai", "vllm-project",
    "paddlepaddle", "sindresorhus", "vinta", "karpathy", "nvidia", "adobe", "apache", "aws",
    "amazon", "aws-samples", "apple", "ibm", "intel", "huggingface", "pytorch", "tensorflow",
    "significant-gravitas", "run-llama", "ocornut", "geerlingguy", "practical-tutorials",
    "awesomedata", "josephmisiti", "fffaraz", "vsouza", "kde", "gnome", "electron", "mozilla",
    "unity-technologies", "godotengine", "epicgames", "valvesoftware", "quasarframework",
    "meteor", "mesonbuild", "nvim-telescope", "comet-ml", "dotnet", "azure", "azure-samples",
    "googlecloudplatform", "kubernetes", "hashicorp", "vercel", "jetbrains", "github",
}

HARD_BLOCKED_REPOS = {
    "electron/electron", "atom/atom", "mesonbuild/meson", "apache/pulsar", "apache/pulsar-client-go",
    "quasarframework/quasar", "meteor/meteor", "nvim-telescope/telescope.nvim", "valvesoftware/proton",
    "protonmail/webclients", "protonvpn/linux-app", "openstack/neutron", "openstack/nova",
    "kde/plasma-desktop", "kde/plasma-workspace", "slackhq/nebula", "vesoft-inc/nebula",
    "vincentgarreau/particles.js", "matteobruni/tsparticles", "comet-ml/opik", "cometbft/cometbft",
    "ionic-team/ionic-framework", "inertiajs/inertia", "gravityforms/gravityforms", "dropbox/lepton",
    "leptonai/leptonai", "kellerjordan/muon", "neutralinojs/neutralinojs", "tauri-apps/tauri",
    "photonstorm/phaser", "lens/lens", "lensapp/lens", "prismjs/prism", "adobe/react-spectrum",
    "quantumultx/quantumultx", "lasergrbl/lasergrbl", "luxonis/depthai", "home-assistant/core",
    "quarkusio/quarkus", "warpdotdev/warp", "eclipse/che", "eclipse-theia/theia",
    # Popular repos that a topic, an arXiv link or one physics word let in, with no physics software inside
    "hesreallyhim/awesome-claude-code", "developer-y/cs-video-courses", "thealgorithms/c", "thealgorithms/c-plus-plus",
    "google-research/google-research", "terryyin/lizard", "nextflow-io/nextflow", "misakago/langcore-live2d-studio",
    "facebookarchive/rebound", "facebookarchive/pop", "kylecorry31/trail-sense", "hongbo-miao/lab", "janosh/blog",
    "quipnetwork/quip-solver", "s0xdk/ghostty-blackhole", "openintrostat/ims", "neokrasav4ik/aibrush",
    "gigahidjrikaaa/engineering-books", "cheyanneshariat/overcite", "sahandha/eif", "gopala-kr/summary",
}

TRAP_KEYWORDS = [
    # Content farms: API directory profiles and "quantum" lottery predictors
    "third-party profile of a public api", "lottery prediction", "lottery predictor", "lotto",
    # Product homonyms
    "electron app", "electron-app", "electronjs", "electron framework", "electron-builder", "atom editor",
    "atom package", "meson build", "meson-build", "apache pulsar", "pulsar client", "pulsar functions",
    "quasar framework", "quasar-framework", "meteor.js", "meteorjs", "telescope.nvim", "neovim plugin",
    "proton vpn", "protonvpn", "protonmail", "proton mail", "steam play", "proton-ge", "wine proton",
    "openstack neutron", "openstack nova", "kde plasma", "plasma desktop", "plasma widget", "plasmoid",
    "plasma-applet", "kde-plasma", "plasma 6", "fusion 360", "fusion360", "autodesk fusion",
    "fusionauth", "sensor fusion", "data fusion", "slack nebula", "nebula graph", "nebulagraph",
    "inertia.js", "inertiajs", "gravity forms", "gravityforms", "lepton ai", "leptonai",
    "mxnet", "gluonts", "gluoncv", "gluonnlp", "gluon api", "muon optimizer", "newton-schulz",
    "photon unity", "photon engine", "photon pun", "pun2", "photon fusion", "photon os", "photonkit",
    "particles.js", "tsparticles", "particle effect", "particle effects", "particle system for games",
    "particle photon", "particle argon", "particle.io", "particle boron", "comet ml", "comet.ml",
    "cometbft", "amazon aurora", "aurora mysql", "aurora postgresql", "eclipse ide", "eclipse plugin",
    "eclipse rcp", "lens ide", "kubernetes lens", "prism.js", "prismjs", "react spectrum",
    "adobe spectrum", "quantumult", "quantumultx", "quantumult x", "surge module", "loon plugin",
    "shadowrocket", "clash rules", "quantum resistant", "quantum-resistant", "post-quantum",
    "post quantum", "pqcrypto", "pqc", "kyber", "dilithium", "falcon signature", "quantum-safe",
    "quantum safe", "qrl wallet", "qtum", "quantconnect", "quant trading", "quantitative trading",
    "algorithmic trading", "trading bot", "stock prediction", "crypto trading", "forex",
    "cryptocurrency", "blockchain", "erc20", "solidity", "ethereum", "defi", "web3", "bitcoin",
    "solana", "nft", "smart contract", "plasma chain", "plasma cash", "omg network",
    "laser engraver", "laser engraving", "laser cutter", "laser cutting", "lasergrbl", "grbl",
    "lightburn", "cnc router", "3d printer", "3d-printer", "g-code", "klipper", "marlin firmware",
    "laser tag", "laser pointer game", "lidar slam", "sensor driver",
    "functional optics", "optics library for scala", "profunctor optics", "lens library",
    "monocle", "haskell lens", "optics-core", "lenses and prisms", "lens-family",
    "dynamics 365", "dynamics crm", "dynamics-365", "d365", "dynamics nav", "dynamics gp",
    "power platform", "dataverse", "business central",
    "weather app", "weather widget", "weather bot", "weather dashboard", "openweathermap",
    "weather api", "weatherapi", "forecast app", "weather forecast app", "weather station app",
    "solar inverter", "home assistant", "home-assistant", "solar panel monitoring", "growatt",
    "solaredge", "victron", "pv monitoring", "solar charge controller", "esphome",
    "astrology", "horoscope", "zodiac", "tarot", "birth chart", "natal chart", "vedic astrology",
    "game engine", "game-engine", "gamedev", "game development", "unity3d", "unity game",
    "unreal engine", "godot", "phaser", "pygame game", "platformer", "sprite", "love2d",
    "roblox", "minecraft", "fivem", "gta v", "game jam", "video game", "rpg maker", "monogame",
    "wordpress", "shopify", "woocommerce", "discord bot", "telegram bot", "chrome extension",
    "browser extension", "vscode theme", "vscode-theme", "icon pack", "wallpaper", "ui kit",
    "react components", "ui components", "css framework", "tailwind template", "landing page",
    "portfolio website", "personal website", "resume template", "spotify", "music player",
    "audio plugin", "vst plugin", "synthesizer", "speech recognition", "acoustic model",
    "text-to-speech", "voice assistant", "wake word", "speaker diarization",
    "microservices", "spring boot", "spring-boot", "kubernetes operator", "helm chart",
    "minio", "mlops", "llm agent", "agent framework", "rag pipeline", "chatbot", "prompt engineering",
    "coding agent", "coding agents", "agent orchestrator", "copilot", "stable diffusion webui",
    "comfyui", "lora training", "gaussian splatting", "gaussian splats", "radiance field",
    "radiance-field", "nerf", "photogrammetry", "path tracer for games", "minecraft shader",
    "quantum ui", "quantum theme", "quantum browser", "quantum framework for web", "quantum-ui",
    "quantum-cli", "quantum mail", "quantum dashboard", "quantum metric",
    "atom feed", "atom rss", "spin framework", "fermyon", "neutrino build", "neutrinojs",
    "graviton processor", "aws graviton", "tachyon", "momentum browser", "inertia scroll",
    "orbit-db", "orbitdb", "orbit mvi", "orbit wallet", "pulsar editor", "galaxy s", "samsung galaxy",
    "galaxy watch", "galaxy buds", "nova launcher", "nova editor", "vortex mod manager",
    "supernova design", "supernova framework", "eclipse jetty", "solar theme", "magnet link",
    "magnet links", "torrent", "bittorrent", "aria2", "tachiyomi", "manga", "anime",
    "monte carlo tree search", "mcts", "option pricing", "portfolio optimization", "value at risk",
    "hamiltonian cycle", "hamiltonian path", "hamiltonian monte carlo", "augmented lagrangian",
    "lagrangian relaxation", "feynman technique", "stellar network", "stellar lumens", "stellar sdk",
    "stellar-sdk", "soroban", "stellar blockchain", "xlm", "airflow", "astronomer.io", "haptic",
    "vibration api", "vibration motor", "chaos engineering", "chaos-engineering", "chaos monkey",
    "chaos mesh", "chaos-mesh", "fault injection", "litmuschaos", "chaostoolkit", "jira", "user stories",
    "scrum", "cern-ohl", "cern ohl", "open hardware licence", "open hardware license", "quarkus",
    "webpack", "babel preset", "positron ide", "eleutherai", "pythia-70m", "pythia-160m", "pythia-410m",
    "pythia-1b", "pythia-6.9b", "gpt-neox", "isotope.js", "metafizzy", "masonry layout", "isotope layout",
    "half-life 2", "half-life game", "source engine", "goldsrc", "black mesa", "amazon redshift",
    "aws redshift", "redshift sql", "redshift database", "redshift cluster", "redshift renderer",
    "redshift-gtk", "color temperature", "blue light filter", "physically based rendering",
    "physically-based rendering", "pbr material", "pbr materials", "pbr shader", "pbr textures",
    "box collider", "colliders for unity", "collision detection for games", "dns blackhole",
    "blackhole routing", "graphene-python", "graphql", "graphene-django", "espresso test",
    "android espresso", "mesa3d", "mesa driver", "opengl driver", "bluesky social", "at protocol",
    "atproto", "bsky", "catalyst framework", "mac catalyst", "propeller microcontroller", "parallax propeller",
    "ory kratos", "kratos identity", "perl moose", "pinocchio llm", "spectre vulnerability", "meltdown spectre",
    "lanczos resampling", "lanczos filter", "image resampling", "css opacity", "hapi.js", "hapijs",
    "ejs template", "ejs templates", "embedded javascript templates", "celestia blockchain", "celestia node",
    "roms hack", "rom hacking", "emulator roms", "retroarch", "asteroids game", "batman arkham",
]

STRONG_PHYS_TERMS_RE = re.compile(
    r"\b("
    r"physics|physicists?|astrophysic\w*|astronom(?:y|ical|er\w*)|cosmolog\w*|relativity|relativistic|"
    r"physical (?:model\w*|constant\w*|law\w*|quantit\w*|optic\w*|review|system\w* simulat\w*)|"
    r"quantum (?:mechanic\w*|field\w*|optic\w*|comput\w*|circuit\w*|information|simulat\w*|many-body|dynamic\w*|state\w*|algorithm\w*|"
    r"error\w*|gate\w*|system\w*|hardware|monte carlo|transport|hall|spin\w*|annealing|walk\w*|phase\w*|chemistry|sensing|metrolog\w*|network\w*|control|noise)|"
    r"qubits?|qudits?|qiskit|cirq|pennylane|qutip|"
    r"hamiltonians?(?! (?:cycle|path)\w*)|lagrangians?(?! (?:relaxation|dual\w*|multiplier\w*))|schr[oö]dinger|feynman (?:diagram\w*|integral\w*|rule\w*|path)|"
    r"dirac equation|klein-gordon|gauge (?:theor\w*|field\w*|invarian\w*|boson\w*)|lattice qcd|qcd|quarks?|quarkonium|quark-gluon|"
    r"hadrons?|hadronic|hadronization|leptons?|leptonic|leptoquarks?|bosons?|bosonic|fermions?|fermionic|higgs|neutrinos?|"
    r"muon (?:detector\w*|collider|g-2|tomography|spin|decay\w*)|positrons?|positronium|partons?|"
    r"(?:particle|hadron|lepton|muon|electron-positron|future circular|circular|linear) colliders?|lhc|cern|atlas experiment|cms experiment|lhcb|"
    r"geant4|pythia ?8|pythia event generator|madgraph|delphes|root-cern|cern root|pyroot|uproot|scikit-hep|hepmc\d?|fastjet|"
    r"particle physics|high[- ]energy physics|nuclear physics|nuclear (?:reactor\w*|data|structure|reaction\w*|engineering|fusion|fission|decay)|"
    r"neutrons? (?:transport|scattering|stars?|diffusion|flux|cross[- ]sections?|imaging|detector\w*)|neutronics|"
    r"radiation (?:transport|dosimetry|therapy|detector\w*|shielding|protection|physics)|dosimetr\w*|radiotherap\w*|medical physics|"
    r"radioactiv\w*|isotopes|isotopic|isotope (?:ratio\w*|separation|production|abundance\w*)|radioisotope\w*|nuclides?|decay chains?|"
    r"accelerator physics|beam dynamics|synchrotrons?|synchrotron radiation|storage rings?|free[- ]electron lasers?|undulators?|wakefields?|emittance|"
    r"gravitational[- ]waves?|black holes?|neutron stars?|pulsars|pulsar (?:timing|search\w*|astronomy|period\w*|glitch\w*|population)|"
    r"millisecond pulsars?|ligo|virgo interferometer|kagra|spacetime (?:metric|geometr\w*|curvature|diagram\w*)|curved spacetime|minkowski|"
    r"geodesics? (?:equation\w*|integrat\w*|motion)|null geodesics?|kerr metric|schwarzschild|general relativity|numerical relativity|post-newtonian|"
    r"galax(?:y|ies) (?:formation|evolution|clusters?|simulations?|surveys?|morpholog\w*|spectra|kinematics|rotation)|galactic (?:dynamics|structure|center|plane)|"
    r"stellar (?:evolution|atmospheres?|populations?|mass\w*|models?|spectr\w*|structure|winds?|astrophysics|dynamics|kinematics|interiors?|rotation|parameters|clusters?|streams?)|"
    r"exoplanet\w*|supernova(?:e|s)? (?:remnants?|simulations?|light curves?|cosmology|explosions?|classification)|"
    r"telescopes? (?:data|observations?|images?|control|simulations?|pointing)|"
    r"cmb|cosmic (?:rays?|microwave|web|shear|inflation)|dark (?:matter|energy)|photometric redshifts?|spectroscopic redshifts?|"
    r"redshift (?:surveys?|distortions?|estimat\w*|space|distributions?)|high-redshift|interstellar (?:medium|dust|gas)|"
    r"heliospher\w*|magnetospher\w*|ionospher\w*|solar (?:wind|flares?|corona\w*|physics|dynamo|activity|cycle|radio)|coronal|space weather|space physics|helioph\w*|"
    r"condensed matter|solid[- ]state physics|superconduct\w*|ferromagnet\w*|antiferromagnet\w*|magnons?|"
    r"spin (?:chains?|glass\w*|waves?|dynamics|models?|lattices?|liquids?|systems?|textures?|hamiltonians?)|"
    r"ising|hubbard model|dmrg|tensor networks?|matrix product states?|band structures?|fermi (?:surface|level|gas|liquid|energy)|"
    r"brillouin zone|phonons?|phononic|electron-phonon|berry (?:phase|curvature)|"
    r"topological (?:insulators?|phases?|invariants?|superconduct\w*|materials?|quantum\w*)|topological order(?!ing)|"
    r"wannier\w*|tight[- ]binding|first[- ]principles (?:calculations?|simulations?|methods?|study|electronic|phonons?|codes?)|"
    r"density functional|kohn-sham|micromagnet\w*|spintronic\w*|skyrmions?|"
    r"plasma (?:physics|simulations?|dynamics|waves?|turbulence|confinement|kinetic\w*|diagnostics?|parameters?|instabilit\w*|equilibri\w*|sheath)|"
    r"tokamaks?|stellarators?|fusion (?:plasmas?|reactors?|energy|devices?|research)|magnetohydrodynamic\w*|mhd|gyrokinetic\w*|"
    r"particle[- ]in[- ]cell|vlasov|fokker-planck|debye length|"
    r"optic(?:s|al) (?:simulations?|design|systems?|physics|fibers?|lattices?|tweezers?|cavit\w*|propagation|elements?|coherence|vortices)|"
    r"photonics?|photonic crystals?|nanophotonic\w*|plasmonic\w*|metasurfaces?|metamaterials?|waveguides?|fdtd|maxwell(?:'s)? equations?|"
    r"electromagnetic (?:waves?|fields?|simulations?|scattering|solvers?|theory)|electromagnetism|electrodynamics|"
    r"laser (?:physics|pulses?|beams?|cavit\w*|cooling|plasma|propagation|frequenc\w*|interferometr\w*|spectroscopy|ablation)|"
    r"nonlinear optic\w*|ultrafast (?:optic\w*|lasers?|spectroscop\w*|pulses?|dynamics|electrons?|physics|phenomena|magnetism)|"
    r"femtosecond|attosecond|supercontinuum|interferomet\w*|diffraction|refractive ind(?:ex|ices)|polarized light|"
    r"lens design|wavefronts?|zernike|"
    r"atomic (?:physics|spectr\w*|clocks?|transitions?|orbitals?|energy levels?|collisions?|structure calculations?)|"
    r"rydberg|hyperfine|zeeman|bose-einstein|cold atoms?|ultracold|optical lattices?|trapped ions?|laser cooling|cavity qed|"
    r"spectral lines?|line lists?|"
    r"fluid (?:dynamics|mechanics|flows?|simulations?)|computational fluid|cfd|navier[- ]stokes|turbulen(?:t|ce)|reynolds number|"
    r"vorticity|lattice boltzmann|smoothed particle hydrodynamics|hydrodynamic\w*|aerodynamic\w*|airfoils?|"
    r"compressible flows?|incompressible flows?|multiphase flows?|two-phase flows?|combustion|shock waves?|"
    r"finite elements? (?:method|analysis|simulations?|solvers?)|continuum mechanic\w*|solid mechanic\w*|elastodynamic\w*|"
    r"plasticity|fracture mechanic\w*|structural mechanic\w*|acoustic (?:waves?|propagation|simulations?|fields?|scattering)|acoustics|"
    r"classical mechanic\w*|rigid[- ]body dynamics|multibody|n-body|celestial mechanic\w*|orbital mechanic\w*|astrodynamics|"
    r"seismolog\w*|seismic|earthquake (?:simulations?|physics|rupture|source|catalogs?)|geodynamic\w*|geophysic\w*|"
    r"mantle convection|atmospheric (?:physics|dynamics|science|models?|chemistry)|climate models?|ocean models?|"
    r"general circulation models?|radiative transfer|meteorolog\w*|"
    r"statistical (?:mechanic\w*|physics)|thermodynamic\w*|phase transitions?|critical phenomena|renormali[sz]ation group|"
    r"percolation|brownian motion|langevin dynamics|nonlinear dynamic\w*|chaos theory|chaotic (?:systems?|dynamics|attractors?|maps?)|"
    r"lyapunov exponents?|bifurcations?|strange attractors?|lorenz (?:system|attractor)|solitons?|"
    r"soft matter|active matter|granular (?:materials?|media|flows?)|colloid\w*|biophysic\w*|"
    r"physics-informed|neural operators?|simulation-based inference|symbolic regression|"
    r"neutron scattering|x-ray (?:scattering|diffraction|imaging|optics|spectroscopy)|small-angle scattering|saxs|beamlines?|"
    r"epics ioc|channel access|tango controls|cryostats?|dilution refrigerators?|lock-in amplifiers?|photomultipliers?|scintillat\w*|"
    r"calorimet\w*|particle detectors?|detector simulation|spectrometers?|"
    r"wave equation|heat equation|poisson equation|diffusion equation|schr[oö]dinger equation|"
    r"electrons? (?:transport|density|scattering|beams?|microscop\w*|spin|correlations?|gas|dynamics)|"
    r"photons? (?:transport|statistics|counting|scattering|propagation|sources?|detection)|"
    r"semiconductor (?:physics|devices?)|magnetic (?:fields?|resonance|materials?|moments?|reconnection|confinement|nanostructures?)"
    r")\b",
    re.IGNORECASE,
)

TRAP_RE = re.compile(
    r"(?<![a-z0-9])(?:" + "|".join(re.escape(k) for k in TRAP_KEYWORDS) + r")(?![a-z0-9])",
    re.IGNORECASE,
)

GAME_CONTEXT_RE = re.compile(
    r"\b((?!gamess)game\w*|unity|unreal|godot|phaser|sprite\w*|platformer|pygame|love2d|monogame|three\.js|threejs|"
    r"babylon\.?js|webgl game|cocos|roblox|minecraft|bevy|raylib|sfml|libgdx|playground for games|"
    r"co-op|horror)\b",
    re.IGNORECASE,
)

SCIENTIFIC_CONTEXT_RE = re.compile(
    r"\b(research|scientific|experiment\w*|paper|arxiv|doi|journal|numerical|"
    r"solver|equation\w*|robotic\w*|biomechanic\w*|validation|accuracy|integrator|"
    r"quantum chemistry|ab initio|gamess|firefly|spectroscop\w*|molecular|crystal\w*)\b",
    re.IGNORECASE,
)


# Commercial-software lures: freshly created, fork-less repos with bought stars that name a paid product
# (Ansys, Altair, Autodesk, Dassault, plugin bundles) and stuff physics topics (cfd, fea) to rank in
# searches. They link to cracked installers, so they are dropped however physical the wording sounds.
LURE_PHRASE_RE = re.compile(
    r"\b(keygen|serial keys?|activation (?:keys?|codes?|guide)|license activation|pre-?activated|"
    r"unlock(?:s|ed)? all|crack(?:ed)? (?:download|version|full)|full version free|free download|"
    r"no trial limits?|repack(?:ed)? 20\d\d|plugin repack|exploit framework|script hub)\b"
)
LURE_FREE_PRODUCT_RE = re.compile(
    r"\b(?:get|download)\b.*\b20\d\d\b.*\bfor free\b|\b20\d\d\b.*\b(?:ultimate|professional|premium)\b.*\bfor free\b"
)
LURE_NAME_RE = re.compile(r"(?:^|[-_])(?:license|activation|activator|keygen|crack(?:ed)?)(?:[-_]|$)")
LURE_NAME_PRODUCT_RE = re.compile(r"20\d\d|ultimate|professional|premium|full")
LURE_TOPIC_RE = re.compile(
    r"crack-20\d\d|cracked(?:-[a-z0-9]+)*|keygen(?:-[a-z0-9]+)*|activator|serial-keys?|license-keys?|"
    r"[a-z0-9-]+-(?:keygen|activator)|[a-z0-9-]+-crack-(?:20\d\d|download|free)"
)
# Topics farmed from the repo's own name: slb-petrel-2026, slb-petrel-demo, slb-petrel-pc
LURE_FARM_SUFFIX_RE = re.compile(
    r"20\d\d|demo|desktop|pc|cad|cfd|fea|download|license|free|crack|full|portable|windows|win|mac|"
    r"aax|au|vst|vst3|mastering|plugin|setup|installer"
)
LURE_VENDOR_TOPIC_RE = re.compile(
    r"(?:ansys|autodesk|altair|dassault|simulia|solidworks|boris-fx|siemens-simcenter|mathworks|"
    r"native-instruments|nextlimit|lumerical|abaqus)(?:-[a-z0-9]+)*"
)
LURE_TOOLING_RE = re.compile(
    r"\b(api|mcp|scripts?|scripting|automat\w*|plugin for|skills?|wrapper|extract\w*|convert\w*|parser|parsing|"
    r"cleaner|export\w*|sdk|cli|bindings?|interface to|python|julia|matlab|reader|toolbox|utilities|headless|"
    r"post-?process\w*|pre-?process\w*|workflow\w*|macro\w*|batch)\b"
)
LURE_WINDOWS_PRODUCT_RE = re.compile(
    r"\b(?:for|on|in) (?:the )?windows\b|\bis the windows\b|\bwindows (?:desktop|tool|program|pc|client|suite|"
    r"post-production|app|application|build|plugin|version|edition|solver|software)\b"
)
LURE_STUFFED_PHYS_TOPICS = {
    "cfd", "computational-fluid-dynamics", "heat-transfer", "turbulence", "fea", "finite-element-analysis",
    "structural-analysis", "cae",
}
LURE_OFF_DOMAIN_TOPICS = {
    "sampler", "samples", "virtual-instrument", "vst", "vst3", "audio-plugin", "video-editing", "nle", "compressor",
    "mixing", "synthesizer", "video", "video-production", "video-tools", "productivity", "desktop-app",
    "developer-productivity", "ide", "music-production", "daw",
}
LURE_MAX_AGE_DAYS = 120
LURE_MIN_STARS = 40


def commercial_lure_reason(repo: dict[str, Any], now: datetime | None = None) -> str | None:
    """Name the fingerprint when a repo is a commercial-software lure, else None.

    Phrase, name and topic fingerprints hold at any age. The rest only fire on a fork-less repo
    under LURE_MAX_AGE_DAYS old with LURE_MIN_STARS or more stars, the shape of a bought-star launch.
    """
    full_name = str(repo.get("full_name") or "")
    repo_name = full_name.split(":", 1)[-1].split("/")[-1].lower()
    desc = str(repo.get("description") or "").lower()
    topics = [str(t).lower() for t in (repo.get("topics") or [])]
    text = f"{full_name.lower()} {desc} {' '.join(topics)}"

    if LURE_PHRASE_RE.search(text) or LURE_FREE_PRODUCT_RE.search(desc):
        return "phrase"
    if LURE_NAME_RE.search(repo_name) and LURE_NAME_PRODUCT_RE.search(repo_name):
        return "name"
    if any(LURE_TOPIC_RE.fullmatch(t) for t in topics):
        return "topic_phrase"
    slug = re.sub(r"[^a-z0-9]+", "-", repo_name).strip("-")
    if slug:
        farmed = [
            t for t in topics if t.startswith(slug + "-") and LURE_FARM_SUFFIX_RE.fullmatch(t[len(slug) + 1:])
        ]
        if len(farmed) >= 2:
            return "topic_farm"

    created = str(repo.get("created_at") or repo.get("created_date") or "")
    fresh = (
        int(repo.get("forks") or 0) == 0
        and int(repo.get("stars") or 0) >= LURE_MIN_STARS
        and days_since(created, now) <= LURE_MAX_AGE_DAYS
    )
    if not fresh:
        return None
    topic_set = set(topics)
    windows = bool(re.search(r"\bwindows\b", desc))
    if "portable" in topic_set and (windows or not LURE_TOOLING_RE.search(desc)):
        return "portable_fresh"
    if topic_set & LURE_STUFFED_PHYS_TOPICS and topic_set & LURE_OFF_DOMAIN_TOPICS:
        return "stuffing"
    if any(LURE_VENDOR_TOPIC_RE.fullmatch(t) for t in topics):
        return "vendor_topic"
    if windows and LURE_WINDOWS_PRODUCT_RE.search(desc) and not LURE_TOOLING_RE.search(desc):
        return "windows_product"
    return None


# Smart-contract languages: Tezos LIGO and Solidity code is blockchain work, not physics
BLOCKCHAIN_LANGUAGES = {"ligolang", "solidity", "vyper"}

# Editor and terminal colour themes named after physics words ("quantum", "dark matter")
EDITOR_THEME_RE = re.compile(r"\b(colou?r[- ]themes?|editor[- ]themes?|vs ?code themes?|syntax themes?)\b")


# Homonyms: a physics word used in another sense. Each rule holds
#   reason, the physics words that have the other sense, wording that proves that sense, wording that vetoes it.
# A repo is dropped only when the wording matches, the veto does not, and every physics hit it has is one of
# those words. So "pi-hole: a black hole for Internet advertisements" goes, and a black-hole ray tracer stays.
GENERIC_PHYS_HITS = {"physics", "physics-simulation", "physics-simulations", "physics-engine"}
HOMONYM_RULES: list[tuple[str, str, str, str]] = [
    (
        "ad_blocking",
        r"black[- ]holes?",
        r"\b(advertis\w*|ad[- ]?block\w*|ad[- ]?lists?|adguard|pi-?hole|dns|sinkhole|null[- ]?rout\w*|bgp|rtbh|"
        r"block-?lists?|hosts file|malware|spam|firewall)\b",
        r"\b(merger\w*|accret\w*|kerr|schwarzschild|gravitational)\b",
    ),
    (
        "desktop_eyecandy",
        r"black[- ]holes?|dark[- ]matter",
        r"\b(grub2?|wallpapers?|screensavers?|obsidian|second[- ]brain|discord|minecraft)\b",
        r"\b(ray[- ]?trac\w*|relativistic\w*|geodesics?|kerr|schwarzschild|gravitational\w*|halo\w*|detect\w*)\b",
    ),
    (
        "ui_animation",
        r"friction|particle-physics",
        r"\A(?=.*\b(react|vue(?:\.js)?|angular|flutter|swiftui|jetpack[- ]compose|ios|macos|android|user interfaces?|ui|css|"
        r"javascript|js)\b)(?=.*\b(animations?|scroll\w*|fling|(?:range )?sliders?|layout|recyclerview|swipe\w*|easing|"
        r"tween\w*)\b)",
        r"\b(courses?|seminar|research|papers?|rigid|soft[- ]body|fluids?|pendulum|n-body|graphical user interface|robot\w*|"
        r"newton\w*|solvers?|collisions?|equations?|gravity|orbit\w*|waves?|teaching|educat\w*|learn\w*|interactive simulations?|"
        r"boids?|physics simulation(?! layout)|simulation engine|motion (?:demo|simulation)|molecular[- ]dynamics|gears?|"
        r"simulates? the physics|physics/maths)\b",
    ),
    ("sip_capture", r"hep", r"\b(sip|voip|rtp|rtcp|homer|sipcapture|kamailio|opensips|captagent)\b", r"\b(lhc|cern|particle)\b"),
    (
        "agile_epics",
        r"epics",
        r"\b(jira|redux|rxjs|ngrx|agile|scrum|kanban|sprints?|user stories|backlog)\b",
        r"\b(archiver|ioc|control systems?|beamlines?|sirius|synchrotron|channel access|pvaccess|accelerator)\b",
    ),
    ("payments", r"cmb", r"(支付|招商|银行|\b(?:wechat ?pay|alipay|e-?bank\w*)\b)", r"\b(cosmic|cosmolog\w*|planck)\b"),
    (
        "cfd_trading",
        r"cfds?",
        r"\b(trad(?:er|ers|ing)|trade cfds|forex|metatrader|mt[45]|ctrader|bitcoin|crypto finance|stock market|"
        r"contracts? for difference|cloudflared?|cloudflare-detection|cumulative flow|investment)\b",
        r"\b(fluids?|turbulen\w*|navier|euler|finite|mesh\w*|aerodynam\w*|openfoam|fluent|solvers?|lattice)\b",
    ),
    (
        "js_build_tool",
        r"neutrinos?",
        r"\b(webpack\w*|eslint|babel|javascript projects?|neutrino-preset|neutrino-middleware|firefox)\b",
        r"\b(oscillation\w*|detectors?|icecube|dune|physics|flavou?r)\b",
    ),
    ("benchmark_cli", r"hyperfine", r"\b(benchmark\w*)\b", r"\b(atom\w*|spectr\w*|splitting|qubits?|epr|nmr|coupling)\b"),
    (
        "web_framework",
        r"tokamaks?|stellarators?",
        r"\b(swiftui|swiftwasm|webassembly|web framework|dependency injection|jsx|api router)\b",
        r"\b(plasma\w*|fusion|reactors?|simulat\w*|magnetic|equilibri\w*)\b",
    ),
    (
        "speech_audio",
        r"phonons?|acoustics",
        r"\b(tts|text[- ]to[- ]speech|speaking style|voice conversion)\b",
        r"\b(lattice|crystal\w*|thermal|room|wave\w*)\b",
    ),
    (
        "tracing_optics",
        r"optics",
        r"\b(apollo|graphql|algebraic data types?|union-types|functional[- ]programming|profunctors?|sfp\+?|qsfp|transceivers?)\b",
        r"\b(laser\w*|photon\w*|light|hologra\w*|diffract\w*|coherent|wavelengths?)\b",
    ),
    (
        "chaos_engineering",
        r"chaos[- ]theory|chaotic systems?",
        r"\b(chaos[- ](?:engineering|monkey|testing)|fault injection|kubernetes|microservices?)\b",
        r"\b(lorenz|attractors?|lyapunov|bifurcation\w*|fractals?|encrypt\w*|cryptograph\w*|random|graphics)\b",
    ),
    ("networking_plugin", r"turbulen(?:t|ce)", r"\b(networking plugin|naia\S*|webrtc|multiplayer)\b", r"\b(fluids?|cfd|flow)\b"),
    ("meteor_js", r"astronomy", r"\b(meteor\.?js|model layer for meteor|mantra)\b", r"\b(telescopes?|stars?|sky|planets?)\b"),
    (
        "neural_tensor_net",
        r"tensor[- ]networks?",
        r"\b(neural[- ]tensor[- ](?:networks?|layer)|logic tensor networks?|sparse tensor network engine|"
        r"graph similarity|stock (?:market )?prediction|knowledge base completion|recommender)\b",
        r"\b(quantum|dmrg|mps|peps|matrix product|many-body|contraction)\b",
    ),
    ("vision_operator", r"neural operators?", r"\b(visual recognition|inverting the inherence of convolution)\b", r"\b(pdes?|differential)\b"),
    (
        "quant_finance",
        r"symbolic[- ]regression|dynamical[- ]systems?|nonlinear[- ]dynamics",
        r"\b(alpha factors?|formulaic alpha|technical factors?|stock factors?|quantitative (?:trading|finance)|dsge|"
        r"heterogeneous agent models?)\b",
        r"\b(physic\w*|chaos|chaotic|turbulen\w*)\b",
    ),
    (
        "crypto_mining",
        r"quantum[- ](?:comput\w*|algorithms?|annealing|resistant|information|mechanics|physics|networks?)|qubo|ising|qubits?",
        r"\b(blockchain\w*|bitcoin|btc|ethereum|solana|web3|defi|nfts?|cryptocurrenc\w*|hard fork|mining stack|"
        r"token(?:omics| sale)|smart contracts?|dao)\b",
        r"\b(qiskit|cirq|pennylane|portfolio optimi\w*|quantum money|qkd|bb84|simulators?|circuits?|vqe|qaoa|grover\w*|annealers?)\b",
    ),
    (
        "encrypted_storage",
        r"quantum[- ](?:comput\w*|algorithms?|resistant|information)|qubits?",
        r"\b(encrypted? (?:storage|messag\w*|data store|chat|files?|tunnel)|post-quantum encryption|"
        r"encryption for sensitive data|strong encryption|password managers?)\b",
        r"\b(qiskit|cirq|pennylane|qkd|bb84|shor\w*|grover\w*|circuits?|simulat\w*)\b",
    ),
    ("anime_avatar", r"", r"\b(live2d|vtubers?|mikumikudance|mmd)\b", r"\b(solvers?|equations?|research)\b"),
    ("linux_desktop", r"", r"\b(wayland|hyprland|i3wm|dotfiles|linux[- ]desktop)\b", r"\b(solvers?|equations?|research|lab|teaching)\b"),
]
_HOMONYM_COMPILED = [
    (reason, re.compile(words), re.compile(context, re.DOTALL), re.compile(veto))
    for reason, words, context, veto in HOMONYM_RULES
]


def homonym_reason(repo: dict[str, Any]) -> str | None:
    """Name the other sense when a physics homonym is the only physics evidence a repo has, else None."""
    head_text = " ".join(
        [str(repo.get("full_name") or ""), str(repo.get("description") or ""), " ".join(repo.get("topics") or [])]
    ).lower()
    specific: set[str] | None = None
    for reason, words, context, veto in _HOMONYM_COMPILED:
        if not context.search(head_text) or veto.search(head_text):
            continue
        if specific is None:  # only records with an off-topic context pay for the full physics scan
            hits = {m.lower() for m in STRONG_PHYS_TERMS_RE.findall(_norm_text(repo))}
            hits |= {str(t).lower() for t in (repo.get("topics") or [])} & STRICT_PHYS_TOPICS
            if not hits:
                return None
            specific = hits - GENERIC_PHYS_HITS
        # Bare "physics" says nothing about the sense, so only the animation, avatar and desktop rules act on it
        if specific and words.pattern and all(words.fullmatch(h) for h in specific):
            return reason
        if not specific and reason in {"ui_animation", "anime_avatar", "linux_desktop"}:
            return reason
    return None


# Physics organizations are crawled whole, so their upkeep repos come along: websites, logos, CI actions,
# package recipes, container images, nightly builds. None of them is a tool. The rules need the repo name and,
# where there is one, the description to agree, because names alone mislead (idaholab/LOGOS is an optimizer).
HOUSEKEEPING_KEEP_STARS = 10  # recipes and images that people really install from stay
_HK_SITE_NAME = re.compile(r"\.github\.(?:io|com)$|(?:^|[-_.])(?:website|web-?site|homepage|webpage|www)$")
_HK_DOMAIN_NAME = re.compile(r"\.(?:org|com|net|io|dev|eu|ch|de|science)$")
_HK_SITE_TEXT = re.compile(r"\b(?:web ?site|web ?pages?|home ?page|landing page|github pages|jekyll|hugo)\b")
_HK_SITE_VETO = re.compile(  # a site that teaches, computes or serves data is a resource of its own
    r"\b(?:tutorials?|lessons?|courses?|training|workshops?|schools?|lectures?|learn|introduction|(?:text ?)?books?|"
    r"hand ?book|notes|review article|simulat\w*|interactive|calculators?|databases?|catalog(?:ue)?s?|data ?sets?|"
    r"open data|data portal|viewer|visuali[sz]\w*|web ?apps?|explorer|benchmarks?|gallery|exercises|playground|"
    r"demos?|tools?|toolkit|librar(?:y|ies)|documentation|docs|specification)\b"
)
_HK_BRAND_NAME = re.compile(r"(?:^|[-_.])(?:logos?|branding|artwork|governance|newsletters?|meetings?|minutes|blog|roadmap)$")
_HK_BRAND_TEXT = re.compile(r"\b(?:logos?|branding|artwork|governance|newsletters?|meetings?|minutes|blog\w*|roadmap)\b")
_HK_CI_NAME = re.compile(
    r"pre-?commit|(?:^|[-_])(?:gh-|github-)?actions?$|^actions?[-_]|(?:^|[-_])(?:github-)?workflows?$|"
    r"(?:^|[-_])ci(?:[-_]|$)|^setup-"
)
_HK_CI_TEXT = re.compile(
    r"\b(?:github[- ]actions?|composite actions?|reusable workflows?|github workflows?|pre-?commit|"
    r"continuous[- ]integration|ci/cd|ci (?:scripts?|config\w*|jobs?|workflows?|images?|pipelines?|tests?))\b"
)
_HK_PACK_NAME = re.compile(
    r"feedstock$|^conda-|[-_]conda$|conda-?recipes?|^homebrew-|[-_]homebrew$|^spack-|[-_]spack(?:-repo)?$|"
    r"(?:^|[-_])wheels$|[-_.]nightl(?:y|ies)|^nightly|[-_]debian$|[-_]rpms?$|\.pkg$"
)
_HK_PACK_TEXT = re.compile(
    r"\b(?:recipes?|feedstock|conda-smithy|conda|homebrew|tap|formula[es]?|spack|wheels?|nightl(?:y|ies)|"
    r"packages|packaging|debian|rpms?)\b"
)
_HK_IMAGE_NAME = re.compile(r"(?:^|[-_.])(?:docker\w*|containers?|singularity|apptainer|podman|devcontainers?)(?:[-_.]|$)")
_HK_IMAGE_TEXT = re.compile(r"\b(?:docker\w*|containers?|containeri[sz]ed|singularity|apptainer|images?)\b")
_HK_IMAGE_VETO = re.compile(r"\b(?:simulation|simulator|lessons?|tutorials?)\b")


def housekeeping_reason(repo: dict[str, Any], phys_orgs: set[str]) -> str | None:
    """Name the upkeep job of a physics organization's non-tool repo, else None.

    Only repos of the whole-crawled organizations are judged: elsewhere a personal site or a container
    had to show physics evidence of its own to get in. An organization's ``.github`` repo is never a tool.
    """
    owner, _, name = str(repo.get("full_name") or "").strip().lower().partition("/")
    if name == ".github":
        return "org_profile"
    if owner not in phys_orgs:
        return None
    desc = str(repo.get("description") or "").strip().lower()
    text = f"{desc} {' '.join(str(t) for t in repo.get('topics') or []).lower().replace('-', ' ')}"
    if _HK_BRAND_NAME.search(name) and (not desc or _HK_BRAND_TEXT.search(text)):
        return "community"
    if _HK_CI_NAME.search(name) and _HK_CI_TEXT.search(text):
        return "ci"
    if _HK_SITE_NAME.search(name) or (_HK_DOMAIN_NAME.search(name) and _HK_SITE_TEXT.search(text)):
        return None if _HK_SITE_VETO.search(f"{text} {re.sub(r'[-_.]', ' ', name)}") else "website"
    if int(repo.get("stars") or 0) >= HOUSEKEEPING_KEEP_STARS:
        return None
    if _HK_PACK_NAME.search(name) and (not desc or _HK_PACK_TEXT.search(text)):
        return "packaging"
    if _HK_IMAGE_NAME.search(name) and (not desc or _HK_IMAGE_TEXT.search(text)) and not _HK_IMAGE_VETO.search(text):
        return "container"
    return None


def off_topic_reason(repo: dict[str, Any], now: datetime | None = None) -> str | None:
    """Reject reasons that hold whatever the physics wording: lures, homonyms, smart contracts, themes.

    These need no crawl signals, so the merge also applies them to carried-over records every week.
    """
    if str(repo.get("full_name") or "").strip().lower() in HARD_BLOCKED_REPOS:
        return "hard_blocked"
    lure = commercial_lure_reason(repo, now)
    if lure:
        return f"lure:{lure}"
    if str(repo.get("language") or "").strip().lower() in BLOCKCHAIN_LANGUAGES:
        return "trap:blockchain"
    head_text = " ".join(
        [str(repo.get("full_name") or ""), str(repo.get("description") or ""), " ".join(repo.get("topics") or [])]
    ).lower()
    if EDITOR_THEME_RE.search(head_text):
        phys = {m.lower() for m in STRONG_PHYS_TERMS_RE.findall(_norm_text(repo))}
        if len(phys) < 3:
            return "trap:editor_theme"
    homonym = homonym_reason(repo)
    if homonym:
        return f"homonym:{homonym}"
    return None


# Code hosted on a physics institution's own forge is physics software by provenance
TRUSTED_PHYS_HOSTS = {
    "gitlab.cern.ch", "git.ligo.org", "gitlab.desy.de", "gitlab.in2p3.fr", "gitlab.esrf.fr",
    "gitlab.mpcdf.mpg.de", "gitlab.iap.kit.edu", "gitlab.psi.ch", "gitlab.nublado.org",
    "gitlab.dkrz.de", "forge.nemo-ocean.eu", "gitlab.dune-project.org", "gitlab.onelab.info",
    "code.ornl.gov", "gitlab.lrz.de", "gitlab.fz-juelich.de", "gitlab.hzdr.de", "gitlab.gsi.de",
    "git.km3net.de", "gitlab.icecube.wisc.edu", "bitbucket.org/tmidas",
}


def _url_host(url: str) -> str:
    m = re.match(r"https?://([^/]+)(/[^/]+)?", (url or "").strip().lower())
    if not m:
        return ""
    host = m.group(1)
    return f"{host}{m.group(2)}" if host == "bitbucket.org" and m.group(2) else host


def _norm_text(repo: dict[str, Any]) -> str:
    parts = [
        repo.get("full_name") or "",
        repo.get("description") or "",
        " ".join(repo.get("topics") or []),
        repo.get("readme_snippet") or "",
    ]
    return " ".join(parts).lower()


def score_physics_relevance(
    repo: dict[str, Any],
    signals: set[str],
    seed_entry: dict[str, Any] | None = None,
    phys_orgs: set[str] | None = None,
) -> tuple[bool, int, str]:
    """
    Decide whether a repo/tool from any platform is genuinely physics software.
    Returns (accepted, score, reason).
    """
    full_name = (repo.get("full_name") or "").strip()
    lower_name = full_name.lower()
    unprefixed_name = lower_name.split(":", 1)[1] if ":" in lower_name else lower_name
    owner = unprefixed_name.split("/")[0] if "/" in unprefixed_name else ""
    platform = normalize_platform(repo.get("platform") or "github")
    norm_signals = {ns for s in signals if (ns := normalize_source(s))}

    if lower_name in HARD_BLOCKED_REPOS or unprefixed_name in HARD_BLOCKED_REPOS:
        return False, -100, "hard_blocked"

    if seed_entry is not None:
        return True, 120, "seed"

    if repo.get("is_fork"):
        return False, -50, "fork"

    off_topic = off_topic_reason(repo)
    if off_topic:
        return False, -60 if off_topic.startswith("lure:") else -45, off_topic

    desc = (repo.get("description") or "").strip()
    topics = {t.lower() for t in (repo.get("topics") or [])}
    stars = int(repo.get("stars") or 0)
    downloads = int(repo.get("downloads") or 0)
    has_release = bool(repo.get("release_tag"))

    text = _norm_text(repo)
    head_text = f"{lower_name} {desc.lower()} {' '.join(sorted(topics))}"

    trap_hits = TRAP_RE.findall(text)
    phys_hits = STRONG_PHYS_TERMS_RE.findall(text)
    unique_phys_hits = {m.lower() for m in phys_hits}
    strict_topic_hits = topics & STRICT_PHYS_TOPICS

    # Homonym traps unless counterbalanced by strong physics evidence
    if trap_hits and len(unique_phys_hits) < 2 and not strict_topic_hits:
        return False, -40, f"trap:{trap_hits[0].lower()}"
    if trap_hits and len(unique_phys_hits) < 3 and len(strict_topic_hits) <= 1 and not (norm_signals & {"ascl", "hepforge", "hsf", "swmath", "academic"}):
        # Strongly product-like traps (Quantumult rules, post-quantum crypto, KDE Plasma) beat a lone "physics" topic
        strong_trap = {t.lower() for t in trap_hits} & {
            "quantumult", "quantumultx", "quantumult x", "post-quantum", "post quantum", "pqc", "kyber",
            "dilithium", "kde plasma", "plasmoid", "plasma desktop", "electron app", "electronjs",
            "meson build", "apache pulsar", "telescope.nvim", "fusion 360", "fusion360", "mxnet",
            "muon optimizer", "protonvpn", "proton vpn", "laser engraver", "lasergrbl", "astrology", "horoscope",
            "third-party profile of a public api", "lottery prediction", "lottery predictor", "lotto",
        }
        if strong_trap:
            return False, -45, f"trap:{sorted(strong_trap)[0]}"

    # Game-only physics engines & sandbox toys: keep robotics/scientific engines, drop game demos
    # (established engines with >= 500 stars stay: they are real rigid-body/contact dynamics solvers)
    is_major_engine = stars >= 500 and bool(re.search(r"physics[- ]engine|rigid[- ]body|collision detection|physics (?:library|sdk|simulation)", head_text))
    if GAME_CONTEXT_RE.search(head_text) and not SCIENTIFIC_CONTEXT_RE.search(head_text) and not is_major_engine:
        if len(unique_phys_hits) < 3 and not (strict_topic_hits - {"physics", "physics-simulation", "physics-simulations", "classical-mechanics", "rigid-body-dynamics"}):
            return False, -35, "trap:game_physics"

    # Post-quantum crypto and quantum-named products dressed with a quantum topic
    if ("quantum" in topics or "quantum" in lower_name) and not strict_topic_hits and len(unique_phys_hits) < 2:
        if re.search(r"\b(crypt\w*|wallet|token|coin|proxy|vpn|rules?|theme|ui|css|browser|mail|metric|cli|ad[- ]?block\w*|ad[- ]list|blocklist|dns|firewall)\b", head_text):
            return False, -40, "trap:quantum_product"

    # "plasma" without plasma physics context (KDE, Ethereum Plasma, TV)
    if ("plasma" in topics or re.search(r"(?<![a-z])plasma(?![a-z])", lower_name)) and not (
        topics & {"plasma-physics", "particle-in-cell", "tokamak", "stellarator", "fusion-energy", "nuclear-fusion", "magnetohydrodynamics", "mhd", "gyrokinetics", "plasmapy"}
    ):
        if re.search(r"\b(kde|desktop|widget|applet|plasmoid|wallpaper|qml|kwin|ethereum|chain|tv|television)\b", text) and len(unique_phys_hits) < 3:
            return False, -40, "trap:plasma_desktop"

    # Functional-programming optics (lenses/prisms) and UI "lens"/"prism"
    if ("optics" in topics or "optics" in lower_name) and re.search(
        r"\b(haskell|scala|purescript|typescript|kotlin|ocaml|profunctor|lenses|prisms|traversal\w*|immutable|functional programming)\b", text
    ) and len(unique_phys_hits) < 2:
        return False, -40, "trap:fp_optics"

    # Particle effects / IoT boards
    if ("particle" in topics or "particles" in topics) and not strict_topic_hits and len(unique_phys_hits) < 2:
        if re.search(r"\b(effect\w*|animation\w*|canvas|confetti|background|iot|photon|argon|boron|firmware|webgl)\b", text):
            return False, -35, "trap:particle_effects"

    score = 0
    pure_phys_orgs = ({o.lower() for o in phys_orgs} - MEGA_NON_PHYS_ORGS) if phys_orgs else set()
    is_trusted_phys_org = bool(owner and owner in pure_phys_orgs)
    if is_trusted_phys_org:
        score += 35
    if "org" in norm_signals and owner not in MEGA_NON_PHYS_ORGS:
        score += 15
    if "joss" in norm_signals:
        score += 15
    if "awesome" in norm_signals:
        score += 15
    if "readme" in norm_signals:
        score += 15
    if "arxiv" in norm_signals:
        score += 20

    # Multi-platform provenance weights (physics-dedicated directories vs general platforms)
    if norm_signals & {"ascl", "hepforge", "hsf", "astropy", "qiskit"}:
        score += 35
    if "academic" in norm_signals:
        score += 30
    if "swmath" in norm_signals:
        score += 20
    if "openalex" in norm_signals:
        score += 30 if (unique_phys_hits or strict_topic_hits) else 10
    if norm_signals & {"rsd", "julia", "matlab", "spack", "debian"}:
        score += 15
    if norm_signals & {"gitlab", "zenodo", "figshare", "sourceforge", "conda", "pypi", "huggingface", "crates", "npm"}:
        score += 10

    ambig_topic_hits = topics & AMBIGUOUS_TOPICS
    score += min(60, len(strict_topic_hits) * 30)
    if ambig_topic_hits and not strict_topic_hits:
        score += 10

    score += min(45, len(unique_phys_hits) * 15)

    trusted_verticals = {"ascl", "hepforge", "hsf", "astropy", "qiskit", "academic", "swmath"}
    has_trusted_vertical = bool(norm_signals & trusted_verticals)
    arxiv_topics = {t for t in topics if t in _ARXIV_TOPIC_TO_SUB}
    if arxiv_topics and owner not in MEGA_NON_PHYS_ORGS and not (stars >= 3000 and not unique_phys_hits and not strict_topic_hits):
        has_trusted_vertical = True
        score += 10
    if _url_host(str(repo.get("url") or "")) in TRUSTED_PHYS_HOSTS and not trap_hits:
        has_trusted_vertical = True
        score += 25
    has_clean_phys_org = is_trusted_phys_org and bool(desc) and not trap_hits

    # Reject generic awesome lists lacking explicit physics evidence
    if (
        ("awesome" in norm_signals or "awesome" in lower_name)
        and not unique_phys_hits
        and not strict_topic_hits
        and not has_clean_phys_org
    ):
        return False, score, "awesome_non_phys"

    # Require explicit physics evidence unless from a physics-dedicated vertical or a clean physics org
    if not unique_phys_hits and not strict_topic_hits and not has_trusted_vertical and not has_clean_phys_org:
        reason = "non_github_no_phys_evidence" if platform != "github" else "no_phys_evidence"
        return False, score, reason

    # Topic-only "physics" homework dumps with nothing else to go on
    if (
        platform == "github"
        and stars == 0
        and not desc
        and not has_release
        and not (norm_signals & {"org", "joss", "awesome", "seed", "arxiv"} | trusted_verticals)
    ):
        return False, 0, "empty_zero_star"

    if platform != "github" and stars == 0 and downloads == 0 and not desc and not has_trusted_vertical:
        return False, 0, "empty_record"

    if score >= 25:
        return True, score, "accepted"

    return False, score, "insufficient_evidence"


# Back-compat alias (merge/crawler code ported from OpenChemIndex)
score_relevance = score_physics_relevance


# ---------------------------------------------------------------------------
# Multi-Domain & Subfield Classification Rules
# ---------------------------------------------------------------------------

SUBCATEGORY_RULES: dict[str, list[str]] = {
    # 1. Particle & High-Energy Physics
    "event-generators": ["madgraph", "mg5_amc", "mg5amc", "pythia", "pythia8", "herwig", "sherpa-mc", "whizard", "powheg", "alpgen", "event generator", "event-generator", "event generators", "monte carlo event", "parton shower", "matrix element", "hadronization", "hepmc", "hepmc3", "lhe", "les houches", "rivet", "fastjet", "jet clustering", "epos", "hijing", "ampt", "evtgen", "photos", "tauola", "openloops", "recola", "mcfm", "nnlo", "nlo"],
    "detector-simulation": ["geant4", "geant", "delphes", "detector simulation", "fast simulation", "fastsim", "acts", "track reconstruction", "tracking detector", "calorimeter", "vertex reconstruction", "vertexing", "gaudi", "key4hep", "dd4hep", "edm4hep", "podio", "cmssw", "allpix", "garfield", "garfield++", "opticks", "celeritas", "particle flow", "trigger system", "detector geometry", "event reconstruction", "geant4-dna", "g4", "simulation framework for hep"],
    "hep-analysis": ["root-cern", "cern root", "cern-root", "pyroot", "rdataframe", "ttree", "tfile", "uproot", "awkward", "awkward-array", "coffea", "scikit-hep", "boost-histogram", "mplhep", "hist", "servicex", "func_adl", "nanoaod", "miniaod", "ntuple", "ntuples", "cms open data", "atlas open data", "cern open data", "opendata", "lhcb", "belle ii", "belle2", "hep analysis", "particle physics analysis", "columnar analysis", "hep data", "hepdata", "physics analysis", "lorentz vector", "invariant mass"],
    "pheno-bsm": ["phenomenology", "bsm", "beyond the standard model", "beyond-standard-model", "standard model", "susy", "supersymmetry", "feynrules", "sarah", "spheno", "softsusy", "flexiblesusy", "micromegas", "dark matter", "dark-matter", "wimp", "axion", "axions", "lhapdf", "parton distribution", "parton distribution functions", "pdfs", "nnpdf", "xfitter", "flavio", "smelli", "eft", "smeft", "wilson coefficients", "higgs", "collider phenomenology", "recast", "checkmate", "madanalysis", "smodels", "gambit", "contur", "higgsbounds", "higgstools", "flavour physics", "flavor physics", "b physics", "cp violation", "electroweak"],
    "neutrino-astroparticle": ["neutrino", "neutrinos", "neutrino oscillation", "neutrino-physics", "genie", "nusquids", "globes", "icecube", "km3net", "dune", "super-kamiokande", "hyper-kamiokande", "juno", "cosmic ray", "cosmic rays", "cosmic-rays", "corsika", "crpropa", "air shower", "extensive air shower", "cherenkov", "ctapipe", "gammapy", "gamma-ray astronomy", "astroparticle", "astroparticle-physics", "direct detection", "double beta decay", "neutrinoless", "ultra-high-energy"],
    "lattice-qcd": ["lattice qcd", "lattice-qcd", "lqcd", "lattice gauge", "lattice-gauge-theory", "lattice field theory", "lattice-field-theory", "chroma", "openqcd", "milc", "quda", "hybrid monte carlo", "wilson fermions", "staggered fermions", "domain wall fermions", "gauge field configurations", "gauge configurations", "su(3)", "su(n)", "quantum chromodynamics", "qcd", "gluon", "gluons", "hadron spectroscopy", "chiral perturbation"],
    "amplitudes-loops": ["feynman diagram", "feynman diagrams", "feynman-diagrams", "feyncalc", "feynarts", "formcalc", "looptools", "qgraf", "kira", "litered", "pysecdec", "secdec", "fiesta", "loop integrals", "loop integral", "multiloop", "multi-loop", "ibp reduction", "integration by parts", "scattering amplitudes", "scattering amplitude", "spinor-helicity", "spinor helicity", "generalized unitarity", "collier", "gosam", "feynman integrals", "feynman integral", "master integrals", "symbolic manipulation for hep", "form computer algebra", "tform", "renormalization constants"],
    # 2. Nuclear & Radiation
    "nuclear-structure": ["nuclear structure", "shell model", "nuclear shell model", "kshell", "bigstick", "nushellx", "nuclear density functional", "energy density functional", "hartree-fock-bogoliubov", "hfb", "skyrme", "gogny", "nuclear reaction", "nuclear reactions", "reaction code", "talys", "empire", "fresco", "coupled channels", "ab initio nuclear", "chiral eft", "nucleon", "nucleons", "nuclei", "nuclear many-body", "nuclear astrophysics", "nucleosynthesis", "reaction network", "reaclib", "skynet", "pynucastro", "nuclear equation of state", "nuclear-physics", "nuclear physics", "few-body", "hypernuclei"],
    "reactor-neutronics": ["openmc", "reactor physics", "reactor-physics", "neutronics", "neutron transport", "nuclear reactor", "nuclear reactors", "criticality", "openmoc", "serpent", "mcnp", "scale code", "depletion", "burnup", "fuel cycle", "cyclus", "pyne", "thermal-hydraulics", "thermal hydraulics", "nuclear engineering", "nuclear-engineering", "fission", "k-eff", "keff", "monte carlo transport", "deterministic transport", "discrete ordinates", "sn transport", "molten salt reactor", "small modular reactor", "fusion neutronics", "griffin", "bison"],
    "radiation-medical": ["radiation transport", "radiation-transport", "dosimetry", "dose calculation", "radiotherapy", "radiation therapy", "proton therapy", "particle therapy", "brachytherapy", "monte carlo dose", "topas", "opengate", "gate monte carlo", "egsnrc", "fluka", "geant4-dna", "matrad", "opentps", "medical physics", "medical-physics", "radiation protection", "radiation shielding", "shielding", "radiation detector", "radiation detection", "gamma spectroscopy", "microdosimetry", "treatment planning", "linac", "dicom-rt", "pet physics", "spect"],
    "nuclear-data": ["nuclear data", "nuclear-data", "endf", "njoy", "ace format", "cross section", "cross sections", "cross-sections", "decay data", "radioactive decay", "radioactivedecay", "decay chain", "decay chains", "half-life", "half-lives", "isotope", "isotopes", "nuclide", "nuclides", "chart of nuclides", "ensdf", "nudat", "atomic mass evaluation", "ame2020", "sandy", "frendy", "fission yield", "fission yields", "activation", "inventory calculation", "fispact"],
    # 3. Accelerator & Beam
    "beam-dynamics": ["accelerator physics", "accelerator-physics", "beam dynamics", "beam-dynamics", "particle tracking", "lattice design", "mad-x", "madx", "mad-ng", "cpymad", "xsuite", "xtrack", "xpart", "elegant", "bmad", "tao", "ocelot", "pyorbit", "orbit code", "sixtrack", "sixtracklib", "accelerator toolbox", "pyat", "twiss", "storage ring", "collider ring", "beam optics", "betatron", "synchrotron oscillation", "dynamic aperture", "particle accelerator", "particle-accelerator", "linac design", "cyclotron", "beamline design", "transfer line", "rf cavity", "beam-based"],
    "collective-effects": ["space charge", "space-charge", "collective effects", "beam instabilities", "beam instability", "pyheadtail", "impactx", "impact-t", "impact-z", "opal", "synergia", "intrabeam scattering", "electron cloud", "beam-beam", "wake function", "wake potential", "coupling impedance", "beam loading", "landau damping", "head-tail"],
    "light-sources-fel": ["free electron laser", "free-electron laser", "free-electron-laser", "fel", "genesis 1.3", "genesis1.3", "genesis-1.3", "synchrotron radiation", "synchrotron-radiation", "srw", "xrt", "x-ray optics", "beamline simulation", "shadow ray tracing", "oasys", "undulator", "undulators", "wiggler", "xfel", "light source", "light sources", "bending magnet", "spectra code", "brilliance", "coherent x-ray", "inverse compton"],
    "laser-plasma-accel": ["laser wakefield", "plasma wakefield", "plasma accelerator", "plasma acceleration", "laser-plasma", "laser plasma", "lwfa", "pwfa", "fbpic", "hipace", "hipace++", "wake-t", "lcode", "warpx", "wakefield", "wakefield-acceleration", "laser-driven", "electron acceleration", "ion acceleration", "betatron radiation"],
    # 4. Astrophysics & Cosmology
    "astro-core": ["astropy", "astroquery", "photutils", "specutils", "ccdproc", "regions", "reproject", "fits", "fitsio", "wcs", "astronomical data", "astronomy data", "astronomical images", "image reduction", "data reduction", "data reduction pipeline", "photometry", "astrometry", "virtual observatory", "ivoa", "ds9", "iraf", "pyraf", "sextractor", "source extractor", "sep", "astronomy", "astronomical", "astronomy-library", "sky survey", "catalog cross-match", "astronomical catalogs", "star catalog", "gaia", "sdss", "jwst", "hubble", "hst", "spectral reduction", "plate solving"],
    "cosmology": ["cosmology", "cosmological", "class", "class_public", "camb", "cobaya", "cosmosis", "montepython", "ccl", "colossus", "nbodykit", "halotools", "large-scale structure", "large scale structure", "cmb", "cosmic microwave background", "matter power spectrum", "dark energy", "inflation", "weak lensing", "weak-lensing", "gravitational lensing", "strong lensing", "baryon acoustic", "bao", "21cm", "21-cm", "reionization", "halo model", "galaxy clustering", "redshift survey", "desi", "euclid", "lsst", "planck", "sunyaev-zeldovich", "cosmic shear", "boltzmann code"],
    "astro-simulation": ["n-body", "nbody", "n-body simulation", "n-body-simulation", "gadget", "gadget-4", "arepo", "enzo", "athena++", "flash code", "ramses", "amuse", "rebound", "swiftsim", "changa", "gizmo", "galaxy formation", "galaxy-formation", "hydrodynamical simulation", "cosmological simulation", "cosmological simulations", "pluto code", "zeus", "astrophysical simulation", "astrophysical fluid", "radiative transfer", "radmc", "radmc-3d", "skirt", "cloudy", "mocassin", "star formation", "accretion disk", "accretion disc", "protoplanetary disk", "sph simulation", "adaptive mesh refinement", "yt", "yt-project", "tree code", "barnes-hut", "direct n-body", "collisional"],
    "stars-planets-celestial": ["exoplanet", "exoplanets", "exoplanet-detection", "transit", "transits", "light curve", "light curves", "lightkurve", "batman", "radvel", "juliet", "radial velocity", "planet formation", "stellar evolution", "stellar-evolution", "mesa", "isochrones", "stellar atmosphere", "stellar atmospheres", "asteroseismology", "binary stars", "eclipsing binaries", "white dwarf", "white dwarfs", "tess", "kepler mission", "habitability", "atmospheric retrieval", "petitradtrans", "taurex", "orbit fitting", "celestial mechanics", "celestial-mechanics", "ephemeris", "ephemerides", "solar system", "asteroid", "asteroids", "minor planet", "comets", "occultation", "planetary science", "planetary-science", "spiceypy", "spice kernels", "skyfield", "poliastro", "orbital mechanics", "orbital-mechanics", "astrodynamics", "kepler orbit", "kepler equation", "orbit propagation", "satellite orbit", "tle", "sgp4", "astronomical calculations", "planetarium", "star chart", "sky map"],
    "radio-highenergy-instr": ["radio astronomy", "radio-astronomy", "interferometry", "radio interferometry", "casa", "pyuvdata", "wsclean", "aoflagger", "lofar", "ska", "meerkat", "alma", "vlbi", "pulsar timing", "pulsar-timing", "pulsar", "pulsars", "frb", "fast radio burst", "fast radio bursts", "presto", "tempo2", "pint pulsar", "observatory", "telescope control", "telescope simulation", "instrument pipeline", "ccd", "spectrograph", "integral field", "x-ray astronomy", "heasoft", "xspec", "chandra", "xmm-newton", "high-energy astrophysics", "gamma-ray", "fermi-lat", "fermipy", "hess", "cta", "ctapipe", "gammapy", "neutron stars", "sky simulation", "beamforming", "correlator", "radio telescope"],
    # 5. Gravitation & GW
    "gw-data-analysis": ["gravitational wave", "gravitational waves", "gravitational-waves", "gravitational-wave", "ligo", "virgo", "kagra", "lisa", "pycbc", "bilby", "gwpy", "lalsuite", "lalinference", "gstlal", "gwosc", "compact binary", "compact binaries", "matched filtering", "matched filter", "gw170817", "gw150914", "pulsar timing array", "nanograv", "enterprise pta", "stochastic background", "gravitational wave background", "gravity spy", "glitch classification", "einstein telescope", "cosmic explorer", "lisa data challenge", "gw inference", "population inference"],
    "numerical-relativity": ["numerical relativity", "numerical-relativity", "einstein toolkit", "einsteintoolkit", "cactus", "spectre", "grchombo", "nrpy", "nrpy+", "bssn", "ccz4", "sxs", "moving puncture", "binary black hole simulation", "neutron star merger", "binary neutron star", "relativistic hydrodynamics", "grmhd", "harm", "iharm", "koral", "athenak", "einstein equations", "3+1", "relativistic magnetohydrodynamics", "core-collapse supernova", "supernova simulation"],
    "waveforms-pn": ["waveform model", "waveform models", "waveform", "waveforms", "post-newtonian", "post newtonian", "effective one body", "effective-one-body", "eob", "seobnr", "pyseobnr", "imrphenom", "phenomxphm", "gwsurrogate", "surrogate waveform", "teukolsky", "quasinormal mode", "quasinormal modes", "qnm", "ringdown", "self-force", "gravitational self-force", "extreme mass ratio", "emri", "black hole perturbation", "bhptoolkit", "kerr geodesics", "fast waveforms"],
    "gr-tools-blackholes": ["general relativity", "general-relativity", "einsteinpy", "geodesic", "geodesics", "kerr", "schwarzschild", "black hole", "black holes", "black-hole", "black-holes", "spacetime", "space-time", "metric tensor", "christoffel", "riemann tensor", "ricci", "black hole imaging", "black hole shadow", "event horizon telescope", "eht", "ehtim", "ipole", "gyoto", "raptor", "grtrans", "wormhole", "wormholes", "special relativity", "lorentz transformation", "relativity", "tensor calculus for gr", "light bending", "gravitational redshift", "ray tracing black hole"],
    # 6. Condensed Matter
    "tensor-networks": ["tensor network", "tensor networks", "tensor-network", "tensor-networks", "dmrg", "mps", "matrix product state", "matrix product states", "matrix-product-states", "mpo", "peps", "tebd", "tdvp", "itensor", "itensors", "tenpy", "quimb", "block2", "tensorkit", "mera", "trg", "tensor renormalization", "itebd", "idmrg", "vumps"],
    "qmc-manybody": ["quantum monte carlo", "quantum-monte-carlo", "qmc", "dqmc", "determinant quantum monte carlo", "path integral monte carlo", "diffusion monte carlo", "variational monte carlo", "alps", "alpscore", "triqs", "dmft", "dynamical mean field", "dynamical mean-field", "w2dynamics", "netket", "neural quantum states", "neural-network quantum states", "quspin", "exact diagonalization", "exact-diagonalization", "lanczos", "hubbard model", "hubbard-model", "hubbard", "heisenberg model", "spin chain", "spin chains", "spin-chains", "many-body", "many body", "quantum many-body", "quantum-many-body", "many-body-physics", "green's function", "greens function", "diagrammatic monte carlo", "ctqmc", "continuous-time quantum monte carlo", "dca++", "dynamical cluster", "functional renormalization", "frg", "slave boson", "bethe ansatz", "luttinger", "kondo", "qmcpack", "stochastic series expansion"],
    "topology-transport": ["topological insulator", "topological insulators", "topological-insulators", "topological materials", "topological-materials", "topological phase", "topology", "berry phase", "berry curvature", "chern number", "z2 invariant", "z2pack", "wanniertools", "wannier_tools", "wannierberri", "wannier-berri", "pythtb", "kwant", "quantum transport", "quantum-transport", "nanoelectronics", "mesoscopic", "landauer", "landauer-buttiker", "negf", "non-equilibrium green", "nonequilibrium green", "tbmodels", "pybinding", "graphene", "twisted bilayer", "moire", "moiré", "quantum hall", "majorana", "edge states", "weyl semimetal", "dirac semimetal", "anomalous hall", "spin hall", "conductance", "tight-binding model", "tight-binding models"],
    "band-structure-solids": ["band structure", "band-structure", "band structures", "quantum espresso", "quantum-espresso", "q-e", "wannier90", "wannier", "wannier-functions", "maximally localized", "berkeleygw", "yambo", "abinit", "vasp", "phonopy", "phono3py", "phonon", "phonons", "epw", "electron-phonon", "exciting", "siesta", "gpaw", "elk", "wien2k", "density of states", "fermi surface", "brillouin zone", "k-points", "kpoints", "first-principles", "first principles", "solid state physics", "solid-state-physics", "solid-state physics", "lattice dynamics", "thermal conductivity", "gw approximation", "bethe-salpeter", "excitons", "dielectric function", "electronic structure of solids", "pseudopotential", "pseudopotentials", "plane-wave", "dft"],
    "magnetism-superconductivity": ["magnetism", "magnetic materials", "spin waves", "spin wave", "linear spin wave", "spinw", "sunny.jl", "sunny", "spin dynamics", "atomistic spin", "vampire", "micromagnetic", "micromagnetics", "mumax", "mumax3", "oommf", "ubermag", "spirit", "fidimag", "skyrmion", "skyrmions", "spintronics", "magnetization dynamics", "landau-lifshitz-gilbert", "landau-lifshitz", "llg", "magnon", "magnons", "exchange interaction", "superconductivity", "superconductor", "superconductors", "bcs", "eliashberg", "ginzburg-landau", "vortex lattice", "josephson", "josephson junction", "unconventional superconductivity", "frustrated magnets", "spin ice", "spin liquid"],
    # 7. Quantum Information
    "qc-frameworks": ["qiskit", "cirq", "pennylane", "braket", "amazon braket", "q#", "qsharp", "projectq", "pytket", "tket", "pyquil", "quil", "openqasm", "qasm", "quantum circuit", "quantum circuits", "quantum-circuit", "quantum-circuits", "quantum programming", "quantum-programming", "quantum compiler", "quantum compilation", "quantum algorithm", "quantum algorithms", "quantum-algorithms", "variational quantum", "vqe", "qaoa", "quantum machine learning", "quantum-machine-learning", "qml", "quantum kernel", "quantum neural network", "grover", "shor", "quantum fourier transform", "cuda-q", "cudaq", "qibo", "tequila", "perceval", "strawberry fields", "strawberryfields", "bloqade", "pulser", "quantum software", "quantum sdk", "quantum computing", "quantum-computing", "quantum computation", "quantum-computation", "quantum annealing", "d-wave", "dwave", "qubo", "zx-calculus", "pyzx", "quantum game", "quantum walk", "quantum walks"],
    "quantum-simulators": ["quantum simulator", "quantum-simulator", "quantum simulators", "state vector", "statevector", "state-vector", "qsim", "qulacs", "quest", "cuquantum", "yao.jl", "qiskit aer", "qiskit-aer", "tensor network simulator", "stabilizer simulator", "clifford simulator", "density matrix simulator", "quantum emulator", "qpanda", "quantum circuit simulator", "quantum circuit simulation", "gpu quantum simulator", "intel-qs", "qrack", "quantum virtual machine"],
    "open-quantum-systems": ["qutip", "open quantum system", "open quantum systems", "open-quantum-systems", "lindblad", "master equation", "quantumoptics.jl", "dynamiqs", "heom", "hierarchical equations of motion", "quantum trajectories", "quantum trajectory", "decoherence", "quantum dynamics", "quantum-dynamics", "quantum channel", "quantum channels", "kraus", "redfield", "non-markovian", "quantum thermodynamics", "time-dependent schrodinger", "schrodinger equation", "schrödinger equation", "wave packet", "wavepacket", "split-operator", "quantum mechanics", "quantum-mechanics", "quantum physics", "quantum-physics"],
    "qec-control": ["quantum error correction", "quantum-error-correction", "qec", "surface code", "surface codes", "stabilizer code", "stabilizer codes", "color code", "ldpc codes", "stim", "pymatching", "qec decoder", "decoders", "quantum control", "quantum-control", "quantum optimal control", "quantum-optimal-control", "grape", "krotov", "pulse-level", "pulse optimization", "error mitigation", "quantum error mitigation", "mitiq", "zero-noise extrapolation", "randomized benchmarking", "quantum characterization", "quantum state tomography", "quantum process tomography", "gate set tomography", "pygsti", "qcvv", "qiskit-experiments", "fault-tolerant", "fault tolerance", "logical qubits", "magic state"],
    "hardware-networks": ["superconducting qubit", "superconducting qubits", "superconducting-qubits", "transmon", "transmons", "scqubits", "qiskit metal", "qiskit-metal", "kqcircuits", "circuit quantization", "qubit design", "trapped ion", "trapped ions", "trapped-ions", "neutral atom", "neutral atoms", "neutral-atoms", "quantum hardware", "quantum network", "quantum networks", "quantum-networks", "quantum internet", "qkd", "quantum key distribution", "quantum-key-distribution", "quantum communication", "entanglement distribution", "netsquid", "sequence", "simulaqron", "photonic quantum computing", "spin qubit", "spin qubits", "quantum dot", "quantum dots", "cryogenic control", "qubit readout", "circuit qed", "cqed", "flux qubit", "fluxonium", "rf design for qubits"],
    # 8. Optics, Photonics & AMO
    "em-solvers": ["fdtd", "finite-difference time-domain", "finite difference time domain", "meep", "mpb", "openems", "rcwa", "s4", "gprmax", "tidy3d", "electromagnetic simulation", "electromagnetic simulations", "computational electromagnetics", "computational-electromagnetics", "electromagnetics", "electromagnetism", "electrodynamics", "maxwell's equations", "maxwell equations", "maxwell-equations", "maxwell solver", "photonic crystal", "photonic crystals", "metasurface", "metasurfaces", "metamaterial", "metamaterials", "mie scattering", "mie theory", "t-matrix", "antenna simulation", "antenna design", "plasmonics", "plasmonic", "nanophotonics", "inverse design", "eigenmode solver", "mode solver", "waveguide mode", "scikit-rf", "rf engineering", "microwave", "radar cross section", "discrete dipole approximation", "dda", "boundary element"],
    "optical-design": ["optical design", "optical-design", "lens design", "ray tracing optics", "ray optics", "ray-optics", "optical system", "optical systems", "optiland", "rayoptics", "krakenos", "zemax", "opticstudio", "prysm", "poppy", "hcipy", "adaptive optics", "adaptive-optics", "wavefront", "wavefront sensing", "zernike", "diffraction", "fourier optics", "physical optics", "lightpipes", "diffractsim", "holography", "computer generated hologram", "point spread function", "psf", "interferometer", "polarization", "jones calculus", "mueller matrix", "thin film", "thin films", "thin-film", "tmm", "transfer matrix method", "optical coatings", "refractive index", "sellmeier", "coronagraph", "coronagraphy", "beam propagation method", "gaussian beam", "optics", "optical simulation", "geometric optics", "lens", "lenses"],
    "lasers-nonlinear-ultrafast": ["laser physics", "laser-physics", "nonlinear optics", "nonlinear-optics", "ultrafast", "ultrafast-optics", "femtosecond", "pulse propagation", "nonlinear schrodinger", "nonlinear schrödinger", "nlse", "gnlse", "supercontinuum", "frequency comb", "frequency combs", "pynlo", "luna.jl", "fiber laser", "fiber lasers", "optical fiber", "optical fibers", "fiber optics", "fiber-optics", "mode-locking", "mode locking", "pulse compression", "high harmonic generation", "hhg", "attosecond", "optical parametric", "opa", "chirped pulse", "frog", "laser cavity", "laser rate equations", "second harmonic generation", "kerr effect", "raman scattering", "soliton fiber", "dispersion"],
    "integrated-photonics": ["integrated photonics", "integrated-photonics", "silicon photonics", "silicon-photonics", "photonic integrated circuit", "photonic integrated circuits", "gdsfactory", "siepic", "nazca", "photontorch", "simphony", "meow", "sax photonics", "klayout", "gdsii", "gds layout", "photonic chip", "photonic chips", "optical neural network", "waveguide design", "ring resonator", "ring resonators", "microring", "mach-zehnder", "mzi", "photonic circuit", "photonic circuits", "pdk", "photonic design automation"],
    "atomic-spectra": ["atomic physics", "atomic-physics", "atomic structure", "atomic spectra", "atomic data", "rydberg", "rydberg atoms", "rydberg-atoms", "alkali rydberg", "arc rydberg", "pairinteraction", "hyperfine", "hyperfine structure", "zeeman", "stark effect", "dipole matrix element", "dipole matrix elements", "grasp", "ambit", "jac.jl", "cowan code", "line list", "line lists", "hitran", "hapi", "exomol", "radis", "spectral lines", "spectral-lines", "spectroscopic database", "nist asd", "atomic database", "molecular spectroscopy", "line-by-line", "absorption spectra", "opacity", "opacities", "collisional radiative", "atomic collisions", "electron scattering", "r-matrix", "amo-physics", "amo physics"],
    "cold-atoms-quantum-optics": ["cold atom", "cold atoms", "cold-atoms", "ultracold", "ultra-cold", "ultracold atoms", "ultracold-atoms", "bose-einstein condensate", "bose-einstein-condensate", "bose einstein condensate", "bec", "gross-pitaevskii", "gross pitaevskii", "gpe", "gpelab", "gpue", "xmds", "xmds2", "optical lattice", "optical lattices", "optical tweezers", "atom trap", "magneto-optical trap", "mot", "laser cooling", "ion trap", "ion traps", "cavity qed", "cavity-qed", "quantum optics", "quantum-optics", "jaynes-cummings", "squeezed light", "squeezing", "photon statistics", "atom interferometry", "atom interferometer", "atomic clock", "atomic clocks", "optical clock", "labscript", "artiq", "dipole trap", "spin squeezing", "superradiance"],
    # 9. Plasma & Fusion
    "pic-kinetic": ["particle-in-cell", "particle in cell", "pic code", "pic simulation", "pic simulations", "warpx", "epoch", "smilei", "piccante", "picongpu", "osiris", "vpic", "vlasov", "vlasov-poisson", "vlasov-maxwell", "kinetic plasma", "plasma kinetics", "collisionless plasma", "fokker-planck", "landau damping", "two-stream instability", "weibel", "laser-plasma interaction", "electrostatic pic", "electromagnetic pic", "boris pusher", "monte carlo collisions", "pic-mcc", "plasma sheath"],
    "gyrokinetic-transport": ["gyrokinetic", "gyrokinetics", "gyrokinetic simulation", "gene code", "gx", "gs2", "stella", "gkw", "xgc", "gkeyll", "gkyl", "tglf", "transport modeling", "turbulent transport", "tokamak transport", "bout++", "bout-dev", "edge plasma", "scrape-off layer", "solps", "hermes-3", "drift-wave", "drift waves", "neoclassical", "neoclassical transport", "fluid plasma model", "plasma turbulence", "zonal flows", "astra transport"],
    "mhd-equilibrium": ["magnetohydrodynamics", "magnetohydrodynamic", "mhd", "mhd equilibrium", "grad-shafranov", "equilibrium reconstruction", "efit", "freegs", "vmec", "desc", "simsopt", "stellarator", "stellarators", "stellarator optimization", "nimrod", "jorek", "m3d-c1", "pyqsc", "quasi-symmetry", "quasisymmetry", "tokamak", "tokamaks", "fusion reactor", "magnetic confinement", "coil design", "plasma equilibrium", "resistive mhd", "magnetic reconnection", "tearing mode", "ballooning", "mhd stability", "stellopt", "bootstrap current"],
    "plasma-diagnostics": ["plasmapy", "plasma physics", "plasma-physics", "plasma diagnostics", "plasma diagnostic", "plasma parameters", "thomson scattering", "langmuir probe", "omfit", "imas", "omas", "cherab", "fusion data", "iter", "jet tokamak", "diii-d", "east tokamak", "inertial confinement", "inertial confinement fusion", "icf", "laser fusion", "high energy density", "high-energy-density", "warm dense matter", "plasma formulary", "dusty plasma", "low temperature plasma", "gas discharge", "lxcat", "bolsig", "plasma chemistry", "fusion-energy", "nuclear-fusion", "fusion energy", "plasma", "synthetic diagnostics", "bolometry", "spectroscopy plasma", "integrated modeling"],
    # 10. Fluids & CFD
    "cfd-solvers": ["cfd", "computational fluid dynamics", "computational-fluid-dynamics", "openfoam", "su2", "nek5000", "nekrs", "code_saturne", "code-saturne", "basilisk", "gerris", "pyfr", "xcompact3d", "incompact3d", "navier-stokes", "navier stokes", "finite volume", "finite-volume", "incompressible flow", "compressible flow", "rans", "les", "large eddy simulation", "large-eddy simulation", "dns", "direct numerical simulation", "cfd solver", "flow solver", "riemann solver", "godunov", "weno", "clawpack", "amrex", "fluid simulation", "fluid-simulation", "fluid dynamics", "fluid-dynamics", "fluid mechanics", "fluid-mechanics", "fluidity", "immersed boundary", "projection method", "pressure poisson"],
    "spectral-turbulence": ["turbulence", "turbulent", "dedalus", "shenfun", "fluidsim", "spectral method", "spectral methods", "pseudo-spectral", "pseudospectral", "kolmogorov", "energy cascade", "isotropic turbulence", "homogeneous turbulence", "jhtdb", "turbulence database", "vorticity", "vortex dynamics", "rotating flows", "rayleigh-benard", "rayleigh-bénard", "convection", "boundary layer", "boundary layers", "hydrodynamic stability", "linear stability", "orr-sommerfeld", "channel flow", "pipe flow", "taylor-couette", "spectralDNS", "chebyshev", "turbulence modeling", "turbulence model", "closure model"],
    "lbm-particle-methods": ["lattice boltzmann", "lattice-boltzmann", "lattice-boltzmann-method", "lbm", "palabos", "walberla", "openlb", "sailfish", "smoothed particle hydrodynamics", "smoothed-particle-hydrodynamics", "sph", "pysph", "dualsphysics", "sphinxsys", "material point method", "mpm", "vortex method", "vortex particle method", "particle method", "particle methods", "mesh-free", "meshless", "dissipative particle dynamics", "dpd", "multi-particle collision", "lattice gas automata"],
    "multiphase-combustion": ["multiphase", "multi-phase", "multiphase flow", "multiphase-flow", "two-phase", "two-phase flow", "volume of fluid", "vof", "level set", "level-set", "free surface", "free-surface", "bubble", "bubbles", "droplet", "droplets", "interface tracking", "combustion", "reacting flow", "reacting flows", "flame", "flames", "detonation", "pelec", "pelelm", "pelelmex", "spray", "sprays", "cavitation", "porous media", "porous media flow", "darcy", "sediment transport", "non-newtonian", "rheology", "microfluidics", "viscoelastic flow", "surface tension", "contact line", "wetting"],
    "aero-gas-dynamics": ["aerodynamics", "aerodynamic", "airfoil", "airfoils", "aerofoil", "xfoil", "aerosandbox", "vortex lattice", "vortex lattice method", "panel method", "wind tunnel", "wind turbine aerodynamics", "propeller", "rotorcraft", "hypersonic", "hypersonics", "shock wave", "shock waves", "shock tube", "supersonic", "gas dynamics", "rarefied gas", "dsmc", "direct simulation monte carlo", "nozzle flow", "compressible", "blade element", "aeroelasticity", "flight dynamics", "wake modeling"],
    # 11. Continuum, FEM & Multiphysics
    "fem-pde-frameworks": ["finite element", "finite elements", "finite-element", "finite-element-method", "finite element method", "finite-element-analysis", "fea", "fenics", "fenicsx", "dolfinx", "dolfin", "firedrake", "deal.ii", "dealii", "mfem", "moose", "moose framework", "dune", "dune-fem", "ngsolve", "netgen", "gridap", "scikit-fem", "sfepy", "getfem", "freefem", "freefem++", "elmer", "elmerfem", "multiphysics", "multi-physics", "pde solver", "pde solvers", "partial differential equation", "partial differential equations", "spectral element", "spectral element method", "isogeometric", "isogeometric analysis", "boundary element method", "bem", "bempp", "discontinuous galerkin", "weak form", "variational formulation", "galerkin"],
    "solid-structural": ["solid mechanics", "solid-mechanics", "structural mechanics", "structural analysis", "elasticity", "linear elasticity", "hyperelastic", "hyperelasticity", "plasticity", "fracture mechanics", "fracture", "crack propagation", "phase field fracture", "phase-field fracture", "peridynamics", "continuum mechanics", "continuum-mechanics", "code_aster", "code-aster", "calculix", "opensees", "febio", "kratos", "kratos multiphysics", "stress analysis", "finite strain", "contact mechanics", "beam theory", "plate theory", "shell elements", "topology optimization", "composite materials", "viscoelastic", "viscoelasticity", "damage mechanics", "crystal plasticity", "homogenization", "earthquake engineering"],
    "acoustics-vibration": ["acoustics", "acoustic", "computational acoustics", "computational-acoustics", "acoustic wave", "acoustic waves", "sound propagation", "room acoustics", "pyroomacoustics", "wave equation", "k-wave", "kwave", "jwave", "ultrasound", "ultrasonics", "vibration", "vibrations", "modal analysis", "structural dynamics", "vibroacoustics", "aeroacoustics", "helmholtz equation", "underwater acoustics", "ocean acoustics", "phononic crystal", "elastic waves", "elastic wave", "wave propagation", "acoustic holography", "sound field", "acoustic metamaterial"],
    "meshing-numerics": ["mesh generation", "meshing", "gmsh", "tetgen", "meshio", "petsc", "petsc4py", "slepc", "trilinos", "hypre", "sundials", "cvode", "amrex", "p4est", "eigenvalue solver", "eigensolver", "sparse linear solver", "linear solvers", "krylov", "multigrid", "algebraic multigrid", "preconditioner", "preconditioners", "ode solver", "ode solvers", "time integration", "time integrators", "differentialequations.jl", "numerical methods", "numerical-methods", "finite difference", "finite differences", "finite-difference", "adaptive mesh", "unstructured mesh", "domain decomposition", "fast multipole", "fmm", "fft library"],
    "multibody-classical": ["classical mechanics", "classical-mechanics", "lagrangian mechanics", "hamiltonian mechanics", "rigid body", "rigid-body", "rigid-body-dynamics", "rigid body dynamics", "multibody", "multi-body", "multibody dynamics", "multibody-dynamics", "mujoco", "project chrono", "projectchrono", "drake", "brax", "pybullet", "bullet physics", "bullet3", "simbody", "rbdl", "pinocchio", "pydy", "sympy.physics.mechanics", "pendulum", "double pendulum", "projectile motion", "spring-mass", "harmonic oscillator", "newtonian mechanics", "kinematics", "physics engine", "physics-engine", "position based dynamics", "cloth simulation", "soft body", "contact dynamics", "symplectic integrator", "variational integrator", "genesis physics", "isaac gym", "newton physics"],
    # 12. Geophysics, Space & Atmosphere
    "seismology-geodynamics": ["seismology", "seismic", "seismic waves", "earthquake", "earthquakes", "obspy", "specfem", "specfem2d", "specfem3d", "salvus", "seisflows", "geodynamics", "mantle convection", "aspect", "citcom", "underworld", "pylith", "plate tectonics", "tectonics", "crustal deformation", "geodesy", "insar", "gravity field", "waveform inversion", "full waveform inversion", "full-waveform inversion", "fwi", "receiver function", "receiver functions", "travel time", "seismic tomography", "ambient noise", "moment tensor", "earthquake location", "phase picking", "seismic-imaging", "seismic imaging", "devito", "rupture dynamics"],
    "solar-heliophysics": ["solar physics", "solar-physics", "sunpy", "heliophysics", "solar wind", "coronal", "corona", "solar flare", "solar flares", "cme", "coronal mass ejection", "coronal mass ejections", "sunspot", "sunspots", "magnetogram", "magnetograms", "pfss", "pfsspy", "solar dynamics observatory", "sdo", "aia", "hmi", "helioviewer", "parker solar probe", "solar orbiter", "helioseismology", "solar dynamo", "solar atmosphere", "chromosphere", "photosphere", "solar radio"],
    "space-magnetosphere": ["space physics", "space-physics", "magnetosphere", "magnetospheric", "ionosphere", "ionospheric", "space weather", "space-weather", "spacepy", "pysat", "pyspedas", "spedas", "themis", "mms", "van allen", "radiation belt", "radiation belts", "geomagnetic", "geomagnetic storm", "geomagnetic storms", "auroral", "vlasiator", "openggcm", "bats-r-us", "swmf", "iri", "igrf", "kp index", "dst index", "cdaweb", "cdflib", "heliopy", "space plasma", "thermosphere", "upper atmosphere", "magnetometer data", "particle precipitation"],
    "atmos-ocean-climate": ["atmospheric physics", "atmospheric-physics", "atmospheric science", "atmospheric-science", "meteorology", "metpy", "climate model", "climate models", "climate modeling", "climate-modeling", "climlab", "general circulation model", "gcm", "oceananigans", "mitgcm", "roms", "mom6", "wrf", "cesm", "e3sm", "radiative transfer", "cloud physics", "cloud microphysics", "atmospheric boundary layer", "geophysical fluid dynamics", "geophysical-fluid-dynamics", "gfd", "shallow water", "shallow-water", "ocean modeling", "ocean model", "oceanography", "physical oceanography", "physical-oceanography", "sea ice", "glaciology", "ice sheet", "ice sheets", "cryosphere", "atmospheric dynamics", "numerical weather prediction", "nwp", "data assimilation", "energy balance model", "convection parameterization", "xgcm", "graphcast", "weather prediction"],
    "geophysical-inversion": ["geophysical inversion", "geophysics", "geophysical", "simpeg", "pygimli", "fatiando", "harmonica", "verde", "gempy", "gravity inversion", "magnetic inversion", "electromagnetic geophysics", "magnetotelluric", "magnetotellurics", "electrical resistivity", "electrical resistivity tomography", "ert", "ground penetrating radar", "gprmax", "induced polarization", "well logging", "petrophysics", "potential fields", "potential field", "subsurface imaging", "geostatistics", "structural geology modeling", "airborne geophysics", "magnetic anomaly", "gravity anomaly"],
    # 13. Statistical, Nonlinear & Mathematical Physics
    "symbolic-math-physics": ["computer algebra", "symbolic computation", "cadabra", "cadabra2", "xact", "redberry", "sympy physics", "sympy.physics", "tensor algebra", "tensor calculus", "differential geometry", "sagemanifolds", "mathematica package", "clebsch-gordan", "wigner 3j", "wigner 6j", "wigner symbols", "wigner-d", "spherical harmonics", "special functions", "hypergeometric", "mathematical physics", "mathematical-physics", "group theory", "lie algebra", "lie algebras", "representation theory", "quantum field theory", "quantum-field-theory", "qft", "conformal field theory", "conformal bootstrap", "string theory", "string-theory", "supergravity", "ads/cft", "integrable systems", "integrability", "path integral", "path integrals", "renormalization group", "functional methods", "theoretical physics", "theoretical-physics"],
    "stat-mech-mc": ["statistical mechanics", "statistical-mechanics", "statistical physics", "statistical-physics", "ising model", "ising-model", "ising", "potts model", "xy model", "percolation", "spin glass", "spin glasses", "critical phenomena", "phase transition", "phase transitions", "critical exponent", "critical exponents", "wang-landau", "metropolis algorithm", "metropolis-hastings", "monte carlo simulation", "monte-carlo-simulation", "kinetic monte carlo", "partition function", "nonequilibrium", "non-equilibrium", "stochastic thermodynamics", "fluctuation theorem", "random walk", "random walks", "brownian motion", "langevin", "langevin dynamics", "master equation", "lattice gas", "exclusion process", "tasep", "sandpile", "self-organized criticality", "thermodynamics", "statistical-thermodynamics", "entropy production", "cluster algorithm", "wolff algorithm", "swendsen-wang", "replica exchange", "parallel tempering", "jarzynski"],
    "nonlinear-chaos": ["nonlinear dynamics", "nonlinear-dynamics", "chaos", "chaos theory", "chaos-theory", "chaotic", "lorenz attractor", "lorenz system", "strange attractor", "bifurcation", "bifurcations", "bifurcation analysis", "lyapunov exponent", "lyapunov exponents", "dynamical system", "dynamical systems", "dynamical-systems", "dynamicalsystems.jl", "pydstool", "auto-07p", "numerical continuation", "solitons", "soliton", "synchronization", "kuramoto", "coupled oscillators", "logistic map", "fractal", "fractals", "complex system", "complex systems", "complex-systems", "pattern formation", "reaction-diffusion", "turing patterns", "nonlinear waves", "korteweg-de vries", "kdv", "recurrence analysis", "recurrence plots", "time-delay embedding", "agent-based model", "agent-based modeling", "cellular automata", "network dynamics", "nonlinear oscillators", "duffing"],
    "soft-active-bio": ["soft matter", "soft-matter", "active matter", "active-matter", "colloid", "colloids", "colloidal", "polymer physics", "polymer-physics", "liquid crystal", "liquid crystals", "granular", "granular-materials", "granular materials", "granular media", "discrete element method", "dem", "liggghts", "yade", "mercurydpm", "hoomd", "hoomd-blue", "espresso", "espressomd", "membrane", "membranes", "self-propelled", "vicsek", "flocking", "collective motion", "biophysics", "biophysical", "biological physics", "biological-physics", "cell mechanics", "molecular motors", "physicell", "morphogenesis", "hodgkin-huxley", "biomechanics", "hemodynamics", "mri physics", "mri simulation", "bloch equations", "ultrasound imaging", "single molecule", "single-molecule", "tissue mechanics", "cytoskeleton", "jamming", "glass transition", "glassy dynamics"],
    # 14. AI4Physics
    "pinn-neural-operators": ["physics-informed", "physics informed", "physics-informed neural network", "physics-informed neural networks", "physics-informed-neural-networks", "pinn", "pinns", "deepxde", "physicsnemo", "modulus", "neuraloperator", "neural operator", "neural operators", "neural-operators", "fourier neural operator", "fno", "deeponet", "neurodiffeq", "sciann", "pina", "idrlnet", "scientific machine learning", "scientific-machine-learning", "sciml", "neural pde", "neural pdes", "pde surrogate", "surrogate model", "surrogate models", "physics-guided", "physics-constrained", "hamiltonian neural network", "hamiltonian neural networks", "lagrangian neural network", "lagrangian neural networks", "graph network simulator", "meshgraphnets", "mesh graph net", "learned simulator", "neuralpde", "neural ode", "neural odes", "universal differential equations"],
    "sbi-bayesian": ["simulation-based inference", "simulation based inference", "likelihood-free inference", "likelihood-free", "sbi", "swyft", "bayesflow", "neural posterior estimation", "neural likelihood estimation", "normalizing flows for physics", "emcee", "dynesty", "ultranest", "nautilus", "nested sampling", "pocomc", "zeus-mcmc", "approximate bayesian computation", "emulator", "emulators", "gaussian process emulator", "amortized inference", "posterior estimation", "mcmc sampler", "affine invariant", "hamiltonian monte carlo for physics", "bayesian parameter estimation", "uncertainty quantification", "bayesian inference"],
    "ml-hep-astro": ["jet tagging", "jet-tagging", "particle transformer", "particlenet", "particle net", "graph neural network tracking", "gnn tracking", "exa.trkx", "hls4ml", "fast inference", "fpga inference", "anomaly detection collider", "lhc olympics", "weaver", "calorimeter simulation", "calogan", "caloflow", "fast calorimeter", "machine learning hep", "hepml", "hep-ml", "iml", "deep learning for physics", "ml for physics", "machine learning physics", "deep learning astronomy", "astroml", "galaxy morphology", "galaxy zoo", "photometric redshift", "photometric redshifts", "photo-z", "transient classification", "supernova classification", "gravitational wave detection deep learning", "strong lens finding", "cosmological parameter inference", "deep learning astrophysics", "event classification", "particle identification"],
    "differentiable-simulation": ["differentiable simulation", "differentiable physics", "differentiable-physics", "differentiable simulator", "differentiable simulators", "jax-cfd", "phiflow", "diffrax", "taichi", "warp", "nvidia warp", "difftaichi", "jax-fluids", "jax-md", "torchphysics", "autodiff physics", "differentiable programming", "gpu simulation", "gpu-accelerated simulation", "cuda simulation", "jax physics", "differentiable solver", "adjoint method", "adjoint sensitivity"],
    "physics-datasets-fm": ["physics dataset", "physics datasets", "the well", "pdebench", "pdearena", "polymathic", "multiple physics pretraining", "astroclip", "foundation model", "foundation models", "physics foundation model", "llm physics", "physics benchmark", "physics benchmarks", "physics reasoning", "physics olympiad", "physics questions", "physics llm", "physicsqa", "benchmark", "benchmarks", "simulation dataset", "simulation datasets", "turbulence dataset", "multimodal astronomy", "scientific foundation model", "large language model for physics"],
    "symbolic-regression": ["symbolic regression", "symbolic-regression", "pysr", "symbolicregression.jl", "ai feynman", "aifeynman", "ai-feynman", "sindy", "pysindy", "equation discovery", "governing equations", "data-driven discovery", "sparse regression", "sparse identification", "koopman", "koopman operator", "dynamic mode decomposition", "dmd", "pydmd", "physics discovery", "conservation law discovery", "operator inference", "genetic programming", "law discovery"],
    # 15. Instrumentation, DAQ & Data Analysis
    "lab-control": ["qcodes", "pymeasure", "labber", "pyvisa", "visa", "instrumentkit", "instrument control", "instrument-control", "instrument drivers", "lab automation", "laboratory automation", "measurement framework", "measurement software", "nspyre", "qudi", "labscript", "pylabnet", "exopy", "scpi", "gpib", "oscilloscope", "lock-in amplifier", "lock-in", "source meter", "keithley", "keysight", "cryostat", "dilution refrigerator", "bluefors", "experiment control", "experiment-control", "measurement automation", "spectrum analyzer control", "data logging", "labview alternative", "pid temperature control"],
    "realtime-fpga": ["artiq", "sinara", "red pitaya", "redpitaya", "pyrpl", "qick", "quantum instrumentation control kit", "presto", "fpga", "real-time control", "real time control", "pid controller", "laser locking", "laser lock", "pound-drever-hall", "pdh", "timing system", "white rabbit", "zynq", "migen", "amaranth hdl", "rfsoc", "awg", "arbitrary waveform generator", "pulse sequencer", "pulse sequence", "feedback control", "digital servo", "phase-locked loop"],
    "facility-control": ["epics", "epics ioc", "channel access", "pvaccess", "caproto", "pyepics", "tango controls", "tango-controls", "pytango", "karabo", "sardana", "bluesky", "ophyd", "nsls-ii", "beamline control", "pydm", "phoebus", "control system studio", "synchrotron beamline", "slow control", "slow-control", "archiver appliance", "accelerator control", "control system", "control systems", "doocs", "tine", "hardware abstraction"],
    "detector-daq": ["daq", "data acquisition", "data-acquisition", "data acquisition system", "detector readout", "readout electronics", "digitizer", "digitizers", "caen", "midas", "artdaq", "coda", "front-end electronics", "frontend electronics", "timepix", "medipix", "silicon detector", "silicon detectors", "gaseous detector", "photomultiplier", "pmt", "sipm", "silicon photomultiplier", "scintillator", "scintillators", "trigger", "event building", "tdc", "time-to-digital", "waveform digitizer", "pulse shape analysis", "pulse shape discrimination", "radiation detection", "particle detector", "particle detectors", "detector calibration", "test beam", "hit finding"],
    "scattering-imaging": ["neutron scattering", "neutron-scattering", "x-ray scattering", "x-ray-scattering", "x-ray diffraction", "small-angle scattering", "small-angle-scattering", "small angle scattering", "saxs", "waxs", "sans", "sasview", "sasmodels", "mantid", "scipp", "mcstas", "mcxtrace", "mcvine", "pyfai", "silx", "dawn", "tomopy", "tomography", "computed tomography", "ct reconstruction", "astra toolbox", "synchrotron", "neutron imaging", "reflectometry", "refnx", "musr", "muon spin", "inelastic neutron", "triple-axis", "ptychography", "coherent diffraction imaging", "x-ray imaging", "diffraction data", "detector images", "azimuthal integration", "pair distribution function", "neutron", "neutrons", "x-ray", "xrd"],
    "fitting-uncertainty": ["curve fitting", "curve-fitting", "lmfit", "iminuit", "minuit", "fitting", "least squares", "least-squares", "uncertainties", "error propagation", "uncertainty propagation", "measurement uncertainty", "likelihood fit", "profile likelihood", "pyhf", "zfit", "roofit", "histfactory", "cabinetry", "confidence intervals", "feldman-cousins", "peak fitting", "spectral fitting", "kafe2", "statistical analysis", "unfolding", "pyunfold", "hypothesis testing", "limit setting", "cls method", "goodness of fit", "parameter estimation", "data analysis for physics", "experimental data analysis", "error analysis", "lab data analysis"],
    # 16. General, Education & Curated
    "edu-simulations": ["physics education", "physics-education", "interactive simulation", "interactive simulations", "phet", "vpython", "glowscript", "falstad", "myphysicslab", "physics lab", "physics labs", "physics course", "physics courses", "physics lecture", "physics lectures", "lecture notes", "textbook", "homework", "exercises", "teaching physics", "educational simulation", "educational", "physics notebooks", "jupyter physics", "computational physics course", "physics for beginners", "virtual lab", "virtual laboratory", "simulations for students", "undergraduate physics", "graduate physics", "physics olympiad training", "physics tutorial", "physics tutorials", "learn physics", "open source physics", "ejs", "easy java simulations", "planetarium", "stellarium", "celestia"],
    "physics-viz": ["visualization", "scientific visualization", "scientific-visualization", "paraview", "visit", "vtk", "pyvista", "mayavi", "vispy", "field lines", "vector field", "vector fields", "3d visualization", "manim", "physics animation", "physics animations", "wave visualization", "interactive plots", "plotting", "data visualization", "volume rendering", "in situ visualization", "catalyst", "ascent"],
    "units-constants": ["physical constants", "physical-constants", "codata", "units", "physical units", "physical-units", "units-of-measurement", "pint", "unyt", "astropy units", "scipy constants", "physical quantities", "physical quantity", "dimensional analysis", "unit conversion", "si units", "forallpeople", "quantities", "physics calculator", "physics formulas", "formula sheet", "unitful", "unitful.jl", "dimensionful"],
    "awesome-directories": ["awesome-physics", "awesome physics", "awesome-astronomy", "awesome-quantum-software", "awesome-quantum-computing", "awesome-quantum", "awesome-cfd", "awesome-pinn", "awesome-pinns", "awesome-hep", "hepml-livingreview", "living review", "curated list", "awesome list", "resource list", "reading list", "awesome-space", "awesome-sciml", "awesome-scientific-computing", "awesome-plasma", "awesome-photonics", "awesome-gravitational-waves"],
    "general-computational": ["computational physics", "computational-physics", "physics simulation", "physics-simulation", "physics-simulations", "physics simulations", "numerical simulation", "numerical simulations", "physics library", "physics toolkit", "physics toolbox", "physics code", "physics codes", "experimental physics", "experimental-physics", "physics research", "physics package", "applied physics", "applied-physics", "simulation framework", "scientific computing", "scientific-computing", "hpc", "monte carlo", "monte-carlo"],
}

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_ASCII_ALNUM = frozenset("abcdefghijklmnopqrstuvwxyz0123456789")


def _build_subcategory_patterns() -> dict[str, list[tuple[str, re.Pattern[str]]]]:
    return {
        sub_id: [
            (kw, re.compile(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])"))
            for kw in keywords
        ]
        for sub_id, keywords in SUBCATEGORY_RULES.items()
    }


def __getattr__(name: str) -> Any:
    if name == "SUBCATEGORY_PATTERNS":
        patterns = _build_subcategory_patterns()
        globals()["SUBCATEGORY_PATTERNS"] = patterns
        return patterns
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

# Keywords that are only trusted as exact topics (too generic for free-text matching)
TOPIC_ONLY_KEYWORDS = {
    "class", "regions", "fits", "sep", "tao", "opal", "presto", "dune", "visit", "warp", "dem", "sans",
    "spirit", "iter", "desc", "mesa", "quest", "sequence", "grape", "stim", "drake", "brax", "kira",
    "hist", "acts", "epoch", "stella", "aspect", "chroma", "dawn", "coda", "midas", "trigger", "units",
    "lens", "lenses", "bec", "mot", "gpe", "eft", "lhe", "dmd", "fno", "pinn", "sph", "les", "dns", "fel",
    "ccd", "psf", "pdh", "awg", "tdc", "pmt", "fea", "bem", "ert", "gcm", "nwp", "gfd", "iri", "mms",
    "aia", "hmi", "sdo", "cme", "eob", "qnm", "eht", "mps", "mpo", "trg", "qmc", "frg", "qec", "qkd",
    "mpb", "s4", "dda", "tmm", "opa", "hhg", "mzi", "pdk", "gx", "xgc", "gkw", "efit", "lbm", "dpd",
    "vof", "dsmc", "lcode", "srw", "xrt", "lwfa", "pwfa", "endf", "isotope", "isotopes", "transit",
    "transits", "tess", "tle", "ska", "alma", "frb", "cta", "hess", "lisa", "virgo", "sxs", "harm",
    "kerr", "elk", "epw", "bcs", "llg", "qml", "shor", "grover", "cudaq", "rbdl", "gmsh", "visa",
    "lock-in", "fpga", "zynq", "caen", "sipm", "scipp", "mantid", "pint", "codata", "manim", "vtk",
    "plotting", "visualization", "benchmark", "benchmarks", "emulator", "emulators", "fitting",
    "fracture", "tectonics", "earthquake", "earthquakes", "ultrasound", "acoustic", "convection",
    "corona", "trigger", "daq", "neutron", "neutrons", "x-ray", "xrd", "tomography", "synchrotron",
    "ising", "chaos", "fractal", "fractals", "turbulent", "plasma", "monte carlo", "monte-carlo", "hpc",
    "educational", "textbook", "homework", "exercises", "lecture notes", "simulation framework",
    "scientific computing", "scientific-computing", "data visualization", "foundation model",
    "foundation models", "surrogate model", "surrogate models", "waveform", "waveforms", "topology",
    "membrane", "membranes", "granular", "trigger system", "sunny", "abinit", "vasp", "siesta", "gpaw",
    "lens design", "least squares", "least-squares", "dispersion", "spray", "sprays", "flame", "flames",
    "bubble", "bubbles", "droplet", "droplets", "vibration", "vibrations", "kinematics", "pendulum",
    "insar", "geodesy", "ccl", "camb", "bao", "lsst", "euclid", "planck", "desi", "gaia", "sdss",
    "hubble", "hst", "jwst", "ds9", "iraf", "casa", "lofar", "meerkat", "vlbi", "observatory",
    "control system", "control systems", "rheology", "darcy", "porous media", "awkward", "coffea",
    "spectre", "harm", "cactus", "moose", "elmer", "kratos", "modulus", "genie", "juno", "globes",
    "batman", "juliet", "amuse", "rebound", "gizmo", "enzo", "ramses", "skirt", "cloudy", "zeus", "gadget",
    "yt", "elegant", "ocelot", "vampire", "alps", "osiris", "basilisk", "gaudi", "rivet", "photos", "epos",
    "fresco", "empire", "hapi", "grasp", "ambit", "frog", "meow", "nazca", "poppy", "lanczos", "graphene",
    "moire", "exciting", "the well", "bluesky", "phoebus", "tine", "uncertainties", "unfolding", "underworld",
    "verde", "harmonica", "themis", "roms", "espresso", "pinocchio", "mpm", "sailfish", "propeller", "ejs",
    "celestia", "quantities", "asteroid", "asteroids", "wcs", "reproject", "inflation", "gluon", "gluons",
    "fiesta", "collier", "brilliance", "nimrod", "icf", "tequila", "perceval", "opacity", "opacities",
    "catalyst", "ascent", "lhapdf", "rans", "transit", "regions", "class", "fits",
}


def _build_subcategory_index(
    rules: dict[str, list[str]],
    topic_only: set[str] | frozenset[str],
    *,
    lowercase_patterns: bool,
) -> tuple[
    dict[str, list[tuple[int, str, str, int, int, bool, bool]]],
    list[tuple[int, str, re.Pattern[str], bool]],
    dict[str, list[tuple[int, str]]],
]:
    """Build first-token inverted index, non-ASCII-alnum fallback list, and O(1) topic map."""
    token_index: dict[str, list[tuple[int, str, str, int, int, bool, bool]]] = {}
    fallback_entries: list[tuple[int, str, re.Pattern[str], bool]] = []
    topic_to_entries: dict[str, list[tuple[int, str]]] = {}

    entry_id = 0
    for sub_id, keywords in rules.items():
        for kw in keywords:
            pat_kw = kw.lower() if lowercase_patterns else kw
            is_topic_only = kw in topic_only
            if kw == kw.lower():
                topic_to_entries.setdefault(kw, []).append((entry_id, sub_id))

            m = _TOKEN_RE.search(pat_kw)
            if m is None:
                pat = re.compile(rf"(?<![a-z0-9]){re.escape(pat_kw)}(?![a-z0-9])")
                fallback_entries.append((entry_id, sub_id, pat, is_topic_only))
            else:
                first_token = m.group(0)
                token_offset = m.start()
                kw_len = len(pat_kw)
                is_single_token = token_offset == 0 and len(first_token) == kw_len
                token_index.setdefault(first_token, []).append(
                    (entry_id, sub_id, pat_kw, token_offset, kw_len, is_topic_only, is_single_token)
                )
            entry_id += 1

    return token_index, fallback_entries, topic_to_entries


_SUBCATEGORY_TOKEN_INDEX, _SUBCATEGORY_FALLBACK_ENTRIES, _TOPIC_TO_ENTRIES = _build_subcategory_index(
    SUBCATEGORY_RULES, TOPIC_ONLY_KEYWORDS, lowercase_patterns=False
)


def _scan_field(
    text: str,
    matched: set[int],
    sub_scores: dict[str, float],
    weight: float,
    *,
    allow_topic_only: bool = False,
    topic_only_weight: float = 0.0,
) -> None:
    if not text:
        return
    token_index = _SUBCATEGORY_TOKEN_INDEX
    ascii_alnum = _ASCII_ALNUM
    text_len = len(text)
    for m in _TOKEN_RE.finditer(text):
        candidates = token_index.get(m.group(0))
        if not candidates:
            continue
        tok_start = m.start()
        for entry_id, sub_id, kw_pat, token_offset, kw_len, is_topic_only, is_single_token in candidates:
            if entry_id in matched:
                continue
            if is_topic_only and not allow_topic_only:
                continue
            if not is_single_token:
                start = tok_start - token_offset
                end = start + kw_len
                if start < 0 or end > text_len:
                    continue
                if text[start:end] != kw_pat:
                    continue
                if start > 0 and text[start - 1] in ascii_alnum:
                    continue
                if end < text_len and text[end] in ascii_alnum:
                    continue
            matched.add(entry_id)
            pts = topic_only_weight if is_topic_only else weight
            sub_scores[sub_id] = sub_scores.get(sub_id, 0.0) + pts

    if _SUBCATEGORY_FALLBACK_ENTRIES:
        for entry_id, sub_id, pat, is_topic_only in _SUBCATEGORY_FALLBACK_ENTRIES:
            if entry_id in matched:
                continue
            if is_topic_only and not allow_topic_only:
                continue
            if pat.search(text):
                matched.add(entry_id)
                pts = topic_only_weight if is_topic_only else weight
                sub_scores[sub_id] = sub_scores.get(sub_id, 0.0) + pts


def _score_subcategories(
    topic_set: set[str],
    name_text: str,
    desc: str,
    query_hints: str,
    readme: str,
) -> dict[str, float]:
    matched: set[int] = set()
    sub_scores: dict[str, float] = {}
    topic_to_entries = _TOPIC_TO_ENTRIES

    for t in topic_set:
        entries = topic_to_entries.get(t)
        if entries:
            for entry_id, sub_id in entries:
                if entry_id not in matched:
                    matched.add(entry_id)
                    sub_scores[sub_id] = sub_scores.get(sub_id, 0.0) + 5.0

    _scan_field(name_text, matched, sub_scores, 4.0, allow_topic_only=True, topic_only_weight=2.0)
    _scan_field(desc, matched, sub_scores, 3.0)
    _scan_field(query_hints, matched, sub_scores, 3.0)
    _scan_field(readme, matched, sub_scores, 1.5)

    for sub_id in list(sub_scores):
        if sub_id in GENERIC_SUBCATEGORIES:
            sub_scores[sub_id] *= 0.4

    return sub_scores

_FALLBACK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("hep-particle", re.compile(r"(?<![a-z0-9])(particle physics|high energy physics|collider\w*|hadron\w*|quark\w*|lepton\w*|boson\w*|higgs)(?![a-z0-9])")),
    ("astro-cosmo", re.compile(r"(?<![a-z0-9])(astronom\w*|astrophys\w*|cosmolog\w*|galax(?:y|ies)|stellar|telescope\w*|planet\w*)(?![a-z0-9])")),
    ("gravitation-gw", re.compile(r"(?<![a-z0-9])(gravitational wave\w*|black hole\w*|relativit\w*|spacetime)(?![a-z0-9])")),
    ("quantum-information", re.compile(r"(?<![a-z0-9])(qubit\w*|quantum comput\w*|quantum circuit\w*|quantum algorithm\w*)(?![a-z0-9])")),
    ("condensed-matter", re.compile(r"(?<![a-z0-9])(condensed matter|solid state|superconduct\w*|magnet\w*|crystal lattice|phonon\w*)(?![a-z0-9])")),
    ("optics-amo", re.compile(r"(?<![a-z0-9])(optic\w*|photon\w*|laser\w*|atomic physics|interferomet\w*)(?![a-z0-9])")),
    ("plasma-fusion", re.compile(r"(?<![a-z0-9])(plasma physics|fusion energy|tokamak\w*|stellarator\w*)(?![a-z0-9])")),
    ("fluids-cfd", re.compile(r"(?<![a-z0-9])(fluid\w*|flow solver|navier|turbulen\w*|aerodynam\w*)(?![a-z0-9])")),
    ("continuum-multiphysics", re.compile(r"(?<![a-z0-9])(finite element\w*|mechanic\w*|elastic\w*|rigid bod\w*|pendulum\w*)(?![a-z0-9])")),
    ("geo-space", re.compile(r"(?<![a-z0-9])(seism\w*|earthquake\w*|geophys\w*|atmospher\w*|climate|ocean\w*|ionospher\w*)(?![a-z0-9])")),
    ("nuclear-radiation", re.compile(r"(?<![a-z0-9])(nuclear|radiation|radioactiv\w*|reactor\w*|dosimetr\w*)(?![a-z0-9])")),
    ("stat-nonlinear", re.compile(r"(?<![a-z0-9])(statistical mechanic\w*|thermodynamic\w*|chaos|nonlinear|entropy)(?![a-z0-9])")),
    ("ai4physics", re.compile(r"(?<![a-z0-9])(neural network\w*|deep learning|machine learning)(?![a-z0-9])")),
    ("instrumentation-data", re.compile(r"(?<![a-z0-9])(instrument\w*|measurement\w*|detector\w*|data acquisition)(?![a-z0-9])")),
]


# arXiv primary categories (kept as "arxiv-<cat>" pseudo-topics on records found via paper abstracts)
ARXIV_SUBCATEGORY: dict[str, str] = {
    "hep-ph": "pheno-bsm", "hep-ex": "hep-analysis", "hep-th": "symbolic-math-physics", "hep-lat": "lattice-qcd",
    "nucl-th": "nuclear-structure", "nucl-ex": "nuclear-structure", "gr-qc": "gr-tools-blackholes", "quant-ph": "qc-frameworks",
    "astro-ph.co": "cosmology", "astro-ph.ga": "astro-simulation", "astro-ph.he": "radio-highenergy-instr",
    "astro-ph.im": "astro-core", "astro-ph.ep": "stars-planets-celestial", "astro-ph.sr": "stars-planets-celestial",
    "cond-mat.str-el": "qmc-manybody", "cond-mat.mes-hall": "topology-transport", "cond-mat.stat-mech": "stat-mech-mc",
    "cond-mat.soft": "soft-active-bio", "cond-mat.supr-con": "magnetism-superconductivity", "cond-mat.quant-gas": "cold-atoms-quantum-optics",
    "cond-mat.mtrl-sci": "band-structure-solids", "cond-mat.dis-nn": "stat-mech-mc", "physics.comp-ph": "general-computational",
    "physics.flu-dyn": "cfd-solvers", "physics.optics": "optical-design", "physics.plasm-ph": "plasma-diagnostics",
    "physics.atom-ph": "atomic-spectra", "physics.acc-ph": "beam-dynamics", "physics.ins-det": "detector-daq",
    "physics.geo-ph": "seismology-geodynamics", "physics.space-ph": "space-magnetosphere", "physics.ao-ph": "atmos-ocean-climate",
    "physics.bio-ph": "soft-active-bio", "physics.data-an": "fitting-uncertainty", "physics.ed-ph": "edu-simulations",
    "physics.med-ph": "radiation-medical", "physics.class-ph": "multibody-classical", "physics.app-ph": "general-computational",
    "nlin.cd": "nonlinear-chaos", "nlin.ps": "nonlinear-chaos", "nlin.ao": "nonlinear-chaos", "nlin.si": "nonlinear-chaos",
    "math-ph": "symbolic-math-physics",
}


def arxiv_topic(category: str) -> str:
    return "arxiv-" + category.strip().lower().replace(".", "-")


_ARXIV_TOPIC_TO_SUB = {arxiv_topic(k): v for k, v in ARXIV_SUBCATEGORY.items()}


# When no keyword fires, a physics-specific host says more than the generic fallback does
_PLATFORM_PRIORS: list[tuple[str, tuple[str, str]]] = [
    ("hepforge:", ("hep-particle", "pheno-bsm")),
    ("hsf:", ("hep-particle", "hep-analysis")),
    ("gitlab.cern.ch:", ("hep-particle", "hep-analysis")),
    ("git.ligo.org:", ("gravitation-gw", "gw-data-analysis")),
    ("ascl:", ("astro-cosmo", "astro-core")),
    ("astropy:", ("astro-cosmo", "astro-core")),
    ("qiskit:", ("quantum-information", "qc-frameworks")),
]


def _platform_prior(full_name: str, url: str) -> tuple[str, str] | None:
    for prefix, prior in _PLATFORM_PRIORS:
        if full_name.startswith(prefix):
            return prior
    host = _url_host(url)
    if host == "gitlab.cern.ch":
        return ("hep-particle", "hep-analysis")
    if host == "git.ligo.org":
        return ("gravitation-gw", "gw-data-analysis")
    return None


def classify_repo(
    repo: dict[str, Any],
    signals: set[str],
    seed_entry: dict[str, Any] | None = None,
) -> tuple[str, list[str], list[str], bool]:
    """
    Assign (primary_domain, domains_list, subcategories_list, is_awesome_list).
    """
    full_name = (repo.get("full_name") or "").lower()
    desc = (repo.get("description") or "").lower()
    topics = [t.lower() for t in (repo.get("topics") or [])]
    topic_set = set(topics)
    readme = (repo.get("readme_snippet") or "").lower()
    query_hints = " ".join(s for s in signals if ":" in s).lower()

    text = f"{full_name} {desc} {' '.join(topics)} {readme} {query_hints}"

    if seed_entry:
        doms = [d for d in (seed_entry.get("domains") or []) if d in DOMAIN_INDEX]
        subs = [s for s in (seed_entry.get("subcategories") or []) if s in SUBCATEGORY_INDEX]
        if doms:
            is_awesome = "awesome" in full_name or "awesome-directories" in subs
            return doms[0], doms[:3], subs[:4], is_awesome

    # Names split on separators so "awesome-cfd" and "qiskit_metal" match word-wise
    name_text = re.sub(r"[/_.:]", " ", full_name)

    sub_scores = _score_subcategories(topic_set, name_text, desc, query_hints, readme)

    for t in topic_set:
        hint_sub = _ARXIV_TOPIC_TO_SUB.get(t)
        if hint_sub:
            sub_scores[hint_sub] = sub_scores.get(hint_sub, 0) + (1.2 if hint_sub in GENERIC_SUBCATEGORIES else 3.0)

    dom_scores: dict[str, float] = {}
    for sub_id, pts in sub_scores.items():
        dom_id = SUBCATEGORY_LIST[SUBCATEGORY_INDEX[sub_id]]["domain_id"]
        dom_scores[dom_id] = dom_scores.get(dom_id, 0) + pts

    # Generic-only matches defer to a domain-specific fallback pattern when one fires
    only_generic = bool(sub_scores) and set(sub_scores) <= GENERIC_SUBCATEGORIES
    if not dom_scores or only_generic:
        for dom_id, pat in _FALLBACK_PATTERNS:
            if pat.search(text):
                dom_scores[dom_id] = dom_scores.get(dom_id, 0) + 2.5
                break
        if not dom_scores:
            prior = _platform_prior(full_name, str(repo.get("url") or ""))
            dom_id, sub_id = prior or (FALLBACK_DOMAIN, FALLBACK_SUBCATEGORY)
            dom_scores[dom_id] = 1
            sub_scores[sub_id] = 1

    sorted_doms = sorted(dom_scores.items(), key=lambda kv: (-kv[1], kv[0]))
    sorted_subs = sorted(sub_scores.items(), key=lambda kv: (-kv[1], kv[0]))

    # Keep secondary domains only when they carry real weight relative to the primary
    top_score = sorted_doms[0][1]
    domains_out = [d for d, s in sorted_doms[:3] if s >= max(2.0, top_score * 0.34)] or [sorted_doms[0][0]]
    primary_dom = domains_out[0]
    subs_out = [s for s, _ in sorted_subs if SUBCATEGORY_LIST[SUBCATEGORY_INDEX[s]]["domain_id"] in domains_out][:4]

    is_awesome = "awesome" in full_name or "awesome-directories" in subs_out or (
        "awesome" in desc and ("curated" in desc or "list" in desc or "resources" in desc)
    )
    if is_awesome and "general-education" not in domains_out:
        domains_out = (domains_out + ["general-education"])[:3]
        if "awesome-directories" not in subs_out:
            subs_out = (subs_out + ["awesome-directories"])[:4]

    return primary_dom, domains_out, subs_out, is_awesome


def compute_quality_and_flags(
    repo: dict[str, Any],
    relevance_score: int,
    pushed_days_ago: int,
    created_days_ago: int,
    signals: set[str],
    is_awesome: bool,
) -> tuple[float, int]:
    """
    Return (quality_score, flags_bitmask).
    flags_bitmask:
      bit 0 (1): archived
      bit 1 (2): is_new (created <= 14d OR newly discovered in weekly sync)
      bit 2 (4): is_niche_gem (stars < 60, active <= 365d or released, relevance >= 35)
      bit 3 (8): peer-reviewed (JOSS, OpenAlex journal paper, ASCL entry, swMATH-cited, or curated flag)
      bit 4 (16): is_awesome_list
      bit 5 (32): is_non_github (platform != "github")
    """
    platform = normalize_platform(repo.get("platform") or "github")
    norm_signals = {ns for s in signals if (ns := normalize_source(s))}
    stars = int(repo.get("stars") or 0)
    downloads = int(repo.get("downloads") or 0)
    archived = bool(repo.get("is_archived"))
    has_release = bool(repo.get("release_tag"))
    has_license = bool(repo.get("license"))
    has_desc = len((repo.get("description") or "").strip()) >= 15
    is_seed = "seed" in norm_signals

    # Normalized multi-platform impact score (0..45)
    if platform == "github":
        impact_pts = min(45.0, math.log10(stars + 1) * 13.5)
    elif platform in ("gitlab", "sourceforge", "hepforge"):
        star_sig = math.log10(stars + 1) * 15.0
        dl_sig = math.log10(downloads + 1) * 7.5 if downloads > 0 else 0.0
        seed_floor = 26.0 if is_seed else (18.0 if platform == "hepforge" else 0.0)
        impact_pts = min(45.0, max(star_sig, dl_sig, seed_floor))
    elif platform == "huggingface":
        like_sig = math.log10(stars + 1) * 16.0
        dl_sig = math.log10(downloads + 1) * 8.0 if downloads > 0 else 0.0
        bonus = 4.0 if (stars > 0 and downloads > 0) else 0.0
        impact_pts = min(45.0, max(like_sig, dl_sig) + bonus)
    elif platform in ("conda-pypi", "julia-matlab"):
        star_sig = math.log10(stars + 1) * 13.5
        dl_sig = math.log10(downloads + 1) * 7.2 if downloads > 0 else 0.0
        curated_floor = 28.0 if is_seed else (18.0 if (stars == 0 and downloads == 0) else 14.0)
        impact_pts = min(45.0, max(star_sig, dl_sig, curated_floor))
    elif platform == "journals":
        # stars holds OpenAlex cited_by_count
        impact_pts = min(45.0, math.log10(stars + 1) * 16.0 + 10.0)
    elif platform in ("ascl", "swmath"):
        # stars holds citation/article counts (ADS citations for ASCL, zbMATH articles for swMATH)
        curated_floor = 28.0 if is_seed else 20.0
        impact_pts = min(45.0, max(curated_floor, math.log10(stars + 1) * 15.0 + 12.0))
    else:
        # zenodo, physics-dir, academic-web
        curated_floor = 28.0 if is_seed else (20.0 if platform in ("physics-dir", "academic-web") else 16.0)
        star_dl = max(
            math.log10(stars + 1) * 14.0,
            math.log10(downloads + 1) * 7.5 if downloads > 0 else 0.0,
        )
        impact_pts = min(45.0, max(curated_floor, star_dl))

    if pushed_days_ago >= 9999 and platform != "github":
        recency_pts = 10.0 if (is_seed or platform in ("ascl", "swmath", "physics-dir", "academic-web", "journals", "hepforge")) else 6.0
    else:
        recency_pts = max(0.0, 22.0 * math.exp(-pushed_days_ago / 365.0))

    hygiene_pts = (8.0 if has_release else 0.0) + (6.0 if has_license else 0.0) + (6.0 if has_desc else 0.0)
    provenance_pts = min(13.0, relevance_score / 10.0)
    archive_penalty = 18.0 if archived else 0.0

    quality = round(min(100.0, max(1.0, impact_pts + recency_pts + hygiene_pts + provenance_pts - archive_penalty)), 1)

    is_new = created_days_ago <= 14 or bool(repo.get("newly_discovered"))
    is_non_github = platform != "github"
    if not is_non_github:
        is_niche_gem = (
            not archived
            and stars < 60
            and (pushed_days_ago <= 365 or has_release)
            and (relevance_score >= 35 or is_seed or "joss" in norm_signals or "org" in norm_signals or "arxiv" in norm_signals)
        )
    else:
        is_niche_gem = (
            not archived
            and stars < 60
            and downloads < 50_000
            and (
                pushed_days_ago <= 540
                or has_release
                or is_seed
                or platform in ("ascl", "physics-dir", "zenodo", "hepforge", "swmath")
            )
            and (relevance_score >= 35 or is_seed)
        )

    is_peer = bool(norm_signals & {"joss", "openalex", "ascl"}) or bool(repo.get("is_peer_reviewed"))

    flags = 0
    if archived:
        flags |= 1
    if is_new:
        flags |= 2
    if is_niche_gem:
        flags |= 4
    if is_peer:
        flags |= 8
    if is_awesome:
        flags |= 16
    if is_non_github:
        flags |= 32

    return quality, flags


def days_since(iso_ts: str | None, now: datetime | None = None) -> int:
    if not iso_ts:
        return 9999
    now = now or datetime.now(timezone.utc)
    try:
        raw = iso_ts.strip()
        if len(raw) == 10 and raw[4] == "-" and raw[7] == "-":
            dt = datetime.fromisoformat(raw).replace(tzinfo=timezone.utc)
        else:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        return max(0, (now - dt).days)
    except Exception:
        return 9999
