# 任务路线

[English](GUIDES.md)

35 条路线，按学科分组。每条按使用顺序列出几个工具。[网页版](https://felixjiashengfu.github.io/open-phys-index/?tab=guides)中的同一批路线还附有星标、许可证与安装命令。

本页由 `scripts/render_guides.py` 根据 [`data/guides.json`](../data/guides.json) 生成，请修改 JSON 而不是本文件。

## 粒子物理与高能物理

### [从 ROOT 文件到统计结论](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=lhc-open-data)

用 Python 读取对撞机数据、筛选事例、画直方图并给出上限。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 不装 ROOT 也能读取 ROOT 文件 | [scikit-hep/uproot](https://github.com/scikit-hep/uproot) |
| 2 | 处理每个事例粒子数不同的嵌套数据 | [scikit-hep/awkward](https://github.com/scikit-hep/awkward) |
| 3 | 计算四动量的不变质量、角度与洛伦兹变换 | [scikit-hep/vector](https://github.com/scikit-hep/vector) |
| 4 | 填充与切片直方图 | [scikit-hep/hist](https://github.com/scikit-hep/hist) |
| 5 | 按 LHC 各实验的风格出图 | [scikit-hep/mplhep](https://github.com/scikit-hep/mplhep) |
| 6 | 把同一套筛选扩展到大量文件 | [scikit-hep/coffea](https://github.com/scikit-hep/coffea) |
| 7 | 构建似然并给出信号强度或排除上限 | [scikit-hep/pyhf](https://github.com/scikit-hep/pyhf) |

### [模拟一次对撞直到探测器响应](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=collision-to-detector)

为某个过程产生事例，经簇射与强子化后，看看探测器会记录到什么。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 计算矩阵元并产生部分子级事例 | [mg5amcnlo/mg5amcnlo](https://github.com/mg5amcnlo/mg5amcnlo) |
| 2 | 读取并可视化 HepMC3 事例 | [scikit-hep/pyhepmc](https://github.com/scikit-hep/pyhepmc) |
| 3 | 将粒子聚类成喷注 | [scikit-hep/fastjet](https://github.com/scikit-hep/fastjet) |
| 4 | 施加快速参数化探测器响应 | [delphes/delphes](https://github.com/delphes/delphes) |
| 5 | Delphes 太粗略时，逐粒子模拟与物质的相互作用 | [Geant4/geant4](https://github.com/Geant4/geant4) |
| 6 | 从探测器击中点重建带电粒子径迹 | [acts-project/acts](https://github.com/acts-project/acts) |

## 核物理与辐射输运

### [反应堆堆芯与辐射屏蔽](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=reactor-and-shielding)

从核数据出发，在真实几何上完成输运计算。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 把评价核数据加工成输运截面库 | [njoy/NJOY2016](https://github.com/njoy/NJOY2016) |
| 2 | 运行中子与光子的蒙特卡洛输运 | [openmc-dev/openmc](https://github.com/openmc-dev/openmc) |
| 3 | 直接在 CAD 模型上输运粒子 | [svalinn/DAGMC](https://github.com/svalinn/DAGMC) |
| 4 | 计算衰变链与活度随时间的变化 | [radioactivedecay/radioactivedecay](https://github.com/radioactivedecay/radioactivedecay) |
| 5 | 加入晶体中的热中子散射 | [mctools/ncrystal](https://github.com/mctools/ncrystal) |
| 6 | 用脚本衔接各核工程程序 | [pyne/pyne](https://github.com/pyne/pyne) |

### [放射治疗剂量计算](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=radiotherapy-dose)

在患者几何上计算剂量并对照测量标准。仅供研究与教学，不用于临床。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 在 MATLAB 中制定光子、质子与碳离子计划 | [e0404/matRad](https://github.com/e0404/matRad) |
| 2 | 用 Python 调用 Geant4 模拟射束与患者 | [OpenGATE/opengate](https://github.com/OpenGATE/opengate) |
| 3 | 精细模拟电子与光子输运 | [nrc-cnrc/EGSnrc](https://github.com/nrc-cnrc/EGSnrc) |
| 4 | 用 gamma 分析比较剂量分布 | [pymedphys/pymedphys](https://github.com/pymedphys/pymedphys) |
| 5 | 分析直线加速器质控图像 | [jrkerns/pylinac](https://github.com/jrkerns/pylinac) |

## 加速器与束流物理

### [设计储存环并跟踪束流](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=storage-ring-design)

匹配光学、多圈跟踪粒子，再加入集体效应。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 用 Python 驱动 MAD-X 匹配磁聚焦结构 | [hibtc/cpymad](https://github.com/hibtc/cpymad) |
| 2 | 研究线性光学与动力学孔径 | [atcollab/at](https://github.com/atcollab/at) |
| 3 | 在 CPU / GPU 上跟踪百万粒子 | [xsuite/xsuite](https://github.com/xsuite/xsuite) |
| 4 | 加入尾场与束流不稳定性 | [PyCOMPLETE/PyHEADTAIL](https://github.com/PyCOMPLETE/PyHEADTAIL) |
| 5 | 优化机器参数 | [xopt-org/Xopt](https://github.com/xopt-org/Xopt) |

### [激光在等离子体中加速电子](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=laser-wakefield)

先用教学程序建立直觉，再上生产级粒子网格模拟。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 在 Notebook 里理解 PIC 方法 | [zpic-plasma/zpic](https://github.com/zpic-plasma/zpic) |
| 2 | 构造贴近实验的激光脉冲 | [LASY-org/lasy](https://github.com/LASY-org/lasy) |
| 3 | 用单块 GPU 做准三维模拟 | [fbpic/fbpic](https://github.com/fbpic/fbpic) |
| 4 | 扩展到带网格细化的全三维模拟 | [BLAST-WarpX/warpx](https://github.com/BLAST-WarpX/warpx) |
| 5 | 用准静态模型模拟长距离加速段 | [Hi-PACE/hipace](https://github.com/Hi-PACE/hipace) |
| 6 | 查看以上程序的输出 | [openPMD/openPMD-viewer](https://github.com/openPMD/openPMD-viewer) |

## 天体物理与宇宙学

### [发现并刻画一颗凌星系外行星](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=exoplanet-transit)

从公开光变曲线得到行星半径、质量与大气。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 下载并清理 Kepler 与 TESS 光变曲线 | [lightkurve/lightkurve](https://github.com/lightkurve/lightkurve) |
| 2 | 在公开数据库中查询宿主恒星 | [astropy/astroquery](https://github.com/astropy/astroquery) |
| 3 | 计算凌星光变曲线 | [lkreidberg/batman](https://github.com/lkreidberg/batman) |
| 4 | 在计入恒星噪声的同时拟合凌星 | [exoplanet-dev/exoplanet](https://github.com/exoplanet-dev/exoplanet) |
| 5 | 拟合视向速度得到质量 | [California-Planet-Search/radvel](https://github.com/California-Planet-Search/radvel) |
| 6 | 模拟大气光谱 | [HajimeKawahara/exojax](https://github.com/HajimeKawahara/exojax) |

### [限制宇宙学参数](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=cosmological-parameters)

计算模型的功率谱，并与 CMB 和星系数据比较。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 求解玻尔兹曼方程得到 CMB 与物质功率谱 | [cmbant/CAMB](https://github.com/cmbant/CAMB) |
| 2 | 用独立的玻尔兹曼程序交叉检验 | [lesgourg/class_public](https://github.com/lesgourg/class_public) |
| 3 | 预言弱透镜与星系成团观测量 | [LSSTDESC/CCL](https://github.com/LSSTDESC/CCL) |
| 4 | 用真实似然对后验采样 | [CobayaSampler/cobaya](https://github.com/CobayaSampler/cobaya) |
| 5 | 绘制参数等高线图 | [cmbant/getdist](https://github.com/cmbant/getdist) |
| 6 | 处理全天图 | [healpy/healpy](https://github.com/healpy/healpy) |

### [从行星轨道到星系动力学](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=galaxy-dynamics)

积分轨道、构建引力势并分析大型模拟。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 积分少体与行星系统 | [hannorein/rebound](https://github.com/hannorein/rebound) |
| 2 | 计算银河系引力势中的轨道 | [jobovy/galpy](https://github.com/jobovy/galpy) |
| 3 | 用带单位的接口模拟星流与引力势 | [adrn/gala](https://github.com/adrn/gala) |
| 4 | 运行宇宙学或星系模拟 | [SWIFTSIM/SWIFT](https://github.com/SWIFTSIM/SWIFT) |
| 5 | 分析几十种模拟程序的输出 | [yt-project/yt](https://github.com/yt-project/yt) |
| 6 | 分析粒子快照 | [pynbody/pynbody](https://github.com/pynbody/pynbody) |

### [搜寻脉冲星并做计时](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=pulsar-timing)

在射电数据中寻找周期信号，再把脉冲星当时钟用。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 在射电数据中搜寻脉冲星 | [scottransom/presto](https://github.com/scottransom/presto) |
| 2 | 用快速折叠搜索长周期信号 | [v-morello/riptide](https://github.com/v-morello/riptide) |
| 3 | 用计时模型拟合脉冲到达时间 | [nanograv/PINT](https://github.com/nanograv/PINT) |
| 4 | 在脉冲星计时阵中寻找引力波 | [nanograv/enterprise](https://github.com/nanograv/enterprise) |
| 5 | 研究 X 射线源的时变 | [StingraySoftware/stingray](https://github.com/StingraySoftware/stingray) |

## 引力、相对论与引力波

### [分析一次引力波事件](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=gravitational-wave-event)

获取公开应变数据，找到信号并推断黑洞质量。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 下载应变数据并绘制时频图 | [gwpy/gwpy](https://github.com/gwpy/gwpy) |
| 2 | 用匹配滤波找出信号 | [gwastro/pycbc](https://github.com/gwastro/pycbc) |
| 3 | 推断质量、自旋与距离 | [bilby-dev/bilby](https://github.com/bilby-dev/bilby) |
| 4 | 用 JAX 在 GPU 上加速推断 | [GW-JAX-Team/Jim](https://github.com/GW-JAX-Team/Jim) |
| 5 | 综合多个事件研究黑洞族群 | [ColmTalbot/gwpopulation](https://github.com/ColmTalbot/gwpopulation) |

### [在弯曲时空中做计算](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=curved-spacetime)

符号推导张量、追踪光线，再演化黑洞。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 符号计算联络与曲率 | [sagemath/sage](https://github.com/sagemath/sage) |
| 2 | 绘制黑洞周围的测地线 | [einsteinpy/einsteinpy](https://github.com/einsteinpy/einsteinpy) |
| 3 | 得到克尔时空的解析轨道 | [BlackHolePerturbationToolkit/KerrGeodesics](https://github.com/BlackHolePerturbationToolkit/KerrGeodesics) |
| 4 | 对吸积盘与谱线做光线追踪 | [astro-group-bristol/Gradus.jl](https://github.com/astro-group-bristol/Gradus.jl) |
| 5 | 演化完整的爱因斯坦方程 | [GRTLCollaboration/GRChombo](https://github.com/GRTLCollaboration/GRChombo) |
| 6 | 了解新一代数值相对论程序 | [sxs-collaboration/spectre](https://github.com/sxs-collaboration/spectre) |

## 凝聚态与量子多体

### [晶体的能带与声子](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=dft-bands-phonons)

运行密度泛函计算，再处理能带、对称性与晶格振动。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 准备结构并解析结果 | [materialsproject/pymatgen](https://github.com/materialsproject/pymatgen) |
| 2 | 确定空间群与 k 点 | [spglib/spglib](https://github.com/spglib/spglib) |
| 3 | 运行平面波密度泛函计算 | [QEF/q-e](https://github.com/QEF/q-e) |
| 4 | 用原子轨道基组处理更大的体系 | [deepmodeling/abacus-develop](https://github.com/deepmodeling/abacus-develop) |
| 5 | 计算声子与热力学性质 | [phonopy/phonopy](https://github.com/phonopy/phonopy) |
| 6 | 绘制投影能带与费米面 | [romerogroup/pyprocar](https://github.com/romerogroup/pyprocar) |

### [拓扑能带与输运](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=topological-bands)

搭建紧束缚模型，求拓扑不变量并计算电导。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 计算纳米结构的量子输运 | [kwant-project/kwant](https://github.com/kwant-project/kwant) |
| 2 | 搭建大规模紧束缚体系 | [dean0x7d/pybinding](https://github.com/dean0x7d/pybinding) |
| 3 | 从 DFT 得到紧束缚模型 | [wannier-developers/wannier90](https://github.com/wannier-developers/wannier90) |
| 4 | 计算拓扑不变量 | [Z2PackDev/Z2Pack](https://github.com/Z2PackDev/Z2Pack) |
| 5 | 绘制表面态并寻找能带交叉点 | [quanshengwu/wannier_tools](https://github.com/quanshengwu/wannier_tools) |
| 6 | 积分贝里曲率得到霍尔响应 | [wannier-berri/wannier-berri](https://github.com/wannier-berri/wannier-berri) |

### [求自旋链的基态](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=spin-chains-dmrg)

小体系先精确对角化，再用张量网络与神经网络量子态。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 对小体系做精确对角化 | [weinbe58/QuSpin](https://github.com/weinbe58/QuSpin) |
| 2 | 用 Julia 运行 DMRG | [ITensor/ITensorMPS.jl](https://github.com/ITensor/ITensorMPS.jl) |
| 3 | 用 Python 运行 DMRG 与时间演化 | [tenpy/tenpy](https://github.com/tenpy/tenpy) |
| 4 | 收缩任意张量网络 | [jcmgray/quimb](https://github.com/jcmgray/quimb) |
| 5 | 用神经网络表示波函数 | [netket/netket](https://github.com/netket/netket) |
| 6 | 用量子蒙特卡洛处理连续空间电子 | [QMCPACK/qmcpack](https://github.com/QMCPACK/qmcpack) |

### [磁体、自旋波与斯格明子](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=magnets-and-skyrmions)

从原子尺度到微米尺度模拟磁化。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 在 Jupyter 中定义微磁学问题 | [ubermag/ubermag](https://github.com/ubermag/ubermag) |
| 2 | 用 GPU 运行微磁学模拟 | [mumax/3](https://github.com/mumax/3) |
| 3 | 交互式探索原子自旋 | [spirit-code/spirit](https://github.com/spirit-code/spirit) |
| 4 | 计算自旋波并与中子散射数据比较 | [SunnySuite/Sunny.jl](https://github.com/SunnySuite/Sunny.jl) |
| 5 | 用原子自旋动力学引入温度效应 | [richard-evans/vampire](https://github.com/richard-evans/vampire) |

## 量子信息与量子计算

### [从含噪线路到量子纠错](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=quantum-error-correction)

写一个线路，加上噪声并设法抑制，再模拟真正的纠错码。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 编写并编译线路 | [Qiskit/qiskit](https://github.com/Qiskit/qiskit) |
| 2 | 在噪声下模拟线路 | [Qiskit/qiskit-aer](https://github.com/Qiskit/qiskit-aer) |
| 3 | 不增加比特的误差缓解 | [unitaryfoundation/mitiq](https://github.com/unitaryfoundation/mitiq) |
| 4 | 高速采样稳定子码 | [quantumlib/Stim](https://github.com/quantumlib/Stim) |
| 5 | 对表面码译码 | [oscarhiggott/PyMatching](https://github.com/oscarhiggott/PyMatching) |
| 6 | 对量子 LDPC 码译码 | [quantumgizmos/ldpc](https://github.com/quantumgizmos/ldpc) |

### [设计并测量超导量子比特](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=qubit-hardware)

求能谱、模拟动力学，再到实验室里测量。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 计算能谱与矩阵元 | [scqubits/scqubits](https://github.com/scqubits/scqubits) |
| 2 | 绘制芯片版图 | [qiskit-community/qiskit-metal](https://github.com/qiskit-community/qiskit-metal) |
| 3 | 模拟退相干 | [qutip/qutip](https://github.com/qutip/qutip) |
| 4 | 在 GPU 上用梯度优化脉冲 | [dynamiqs/dynamiqs](https://github.com/dynamiqs/dynamiqs) |
| 5 | 控制实验仪器 | [microsoft/Qcodes](https://github.com/microsoft/Qcodes) |
| 6 | 用 RFSoC 板卡驱动量子比特 | [openquantumhardware/qick](https://github.com/openquantumhardware/qick) |

## 光学、光子学与原子分子物理

### [设计一个光子芯片器件](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=photonic-chip)

求解麦克斯韦方程、绘制版图并仿真光路。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 求解模式与光子能带 | [NanoComp/mpb](https://github.com/NanoComp/mpb) |
| 2 | 运行时域有限差分模拟 | [NanoComp/meep](https://github.com/NanoComp/meep) |
| 3 | 用可微 FDTD 优化形状 | [ymahlau/fdtdx](https://github.com/ymahlau/fdtdx) |
| 4 | 绘制并检查版图 | [gdsfactory/gdsfactory](https://github.com/gdsfactory/gdsfactory) |
| 5 | 仿真整个光路 | [gdsfactory/sax](https://github.com/gdsfactory/sax) |

### [透镜、望远镜与波前](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=lens-and-telescope)

先做透镜光线追迹，再做望远镜波前传播。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 在浏览器里建立直觉 | [ricktu288/ray-optics](https://github.com/ricktu288/ray-optics) |
| 2 | 分析真实镜头参数 | [mjhoptics/ray-optics](https://github.com/mjhoptics/ray-optics) |
| 3 | 用 Python 设计并优化镜头 | [optiland/optiland](https://github.com/optiland/optiland) |
| 4 | 模拟衍射与干涉测量 | [brandondube/prysm](https://github.com/brandondube/prysm) |
| 5 | 模拟自适应光学与日冕仪 | [ehpor/hcipy](https://github.com/ehpor/hcipy) |

### [里德堡原子与囚禁离子](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=cold-atoms)

查原子性质、模拟激光冷却，并控制实验。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 计算碱金属里德堡态性质 | [nikolasibalic/ARC-Alkali-Rydberg-Calculator](https://github.com/nikolasibalic/ARC-Alkali-Rydberg-Calculator) |
| 2 | 计算里德堡原子间相互作用 | [pairinteraction/pairinteraction](https://github.com/pairinteraction/pairinteraction) |
| 3 | 模拟激光冷却与囚禁 | [JQIamo/pylcp](https://github.com/JQIamo/pylcp) |
| 4 | 编程中性原子阵列 | [pasqal-io/Pulser](https://github.com/pasqal-io/Pulser) |
| 5 | 以纳秒级时序控制实验 | [m-labs/artiq](https://github.com/m-labs/artiq) |

## 等离子体物理与聚变

### [约束聚变等离子体](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=fusion-equilibrium)

计算平衡位形、优化线圈并预测温度分布。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 计算基本等离子体参数 | [PlasmaPy/PlasmaPy](https://github.com/PlasmaPy/PlasmaPy) |
| 2 | 求解托卡马克平衡 | [freegs-plasma/freegs](https://github.com/freegs-plasma/freegs) |
| 3 | 优化仿星器平衡 | [PlasmaControl/DESC](https://github.com/PlasmaControl/DESC) |
| 4 | 设计线圈 | [hiddenSymmetries/simsopt](https://github.com/hiddenSymmetries/simsopt) |
| 5 | 演化芯部温度与密度 | [google-deepmind/torax](https://github.com/google-deepmind/torax) |
| 6 | 模拟边界湍流 | [boutproject/BOUT-dev](https://github.com/boutproject/BOUT-dev) |

## 流体力学、湍流与 CFD

### [第一个 CFD 模拟](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=first-cfd)

先学数值方法，再跑求解器、画流场，最后做耦合。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 十二步学会纳维-斯托克斯方程 | [barbagroup/CFDPython](https://github.com/barbagroup/CFDPython) |
| 2 | 运行工业级有限体积算例 | [OpenFOAM/OpenFOAM-dev](https://github.com/OpenFOAM/OpenFOAM-dev) |
| 3 | 模拟并优化气动外形 | [su2code/SU2](https://github.com/su2code/SU2) |
| 4 | 绘制物理场与流线 | [pyvista/pyvista](https://github.com/pyvista/pyvista) |
| 5 | 将流体与固体耦合 | [precice/precice](https://github.com/precice/precice) |

### [在 GPU 上解析湍流](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=turbulence-dns)

比较谱方法、有限差分与格子玻尔兹曼方法。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 直接写方程并用谱方法求解 | [DedalusProject/dedalus](https://github.com/DedalusProject/dedalus) |
| 2 | 用 Julia 模拟绕动体流动 | [WaterLily-jl/WaterLily.jl](https://github.com/WaterLily-jl/WaterLily.jl) |
| 3 | 运行槽道流直接数值模拟 | [CaNS-World/CaNS](https://github.com/CaNS-World/CaNS) |
| 4 | 在超算上使用谱元法 | [ExtremeFLOW/neko](https://github.com/ExtremeFLOW/neko) |
| 5 | 用格子玻尔兹曼填满一块显卡 | [ProjectPhysX/FluidX3D](https://github.com/ProjectPhysX/FluidX3D) |

## 连续介质、有限元与多物理场

### [用有限元求解偏微分方程](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=finite-elements)

生成网格、写出弱形式、求解并查看结果。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 生成网格 | [meshpro/pygmsh](https://github.com/meshpro/pygmsh) |
| 2 | 用纯 Python 理解矩阵组装 | [kinnala/scikit-fem](https://github.com/kinnala/scikit-fem) |
| 3 | 几乎像在纸上那样写弱形式 | [FEniCS/dolfinx](https://github.com/FEniCS/dolfinx) |
| 4 | 求解大型线性方程组 | [petsc/petsc](https://github.com/petsc/petsc) |
| 5 | 走向高阶单元与 GPU | [mfem/mfem](https://github.com/mfem/mfem) |
| 6 | 在同一模型中耦合多种物理 | [idaholab/moose](https://github.com/idaholab/moose) |

## 地球、空间与大气物理

### [检测并定位地震](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=earthquakes)

获取波形、拾取震相并模拟波传播。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 下载并处理地震图 | [obspy/obspy](https://github.com/obspy/obspy) |
| 2 | 用机器学习拾取震相 | [seisbench/seisbench](https://github.com/seisbench/seisbench) |
| 3 | 用模板匹配寻找重复地震 | [eqcorrscan/EQcorrscan](https://github.com/eqcorrscan/EQcorrscan) |
| 4 | 查看波形并做震源建模 | [pyrocko/pyrocko](https://github.com/pyrocko/pyrocko) |
| 5 | 在三维地球模型中模拟波场 | [SPECFEM/specfem3d](https://github.com/SPECFEM/specfem3d) |

### [处理天气与气候数据](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=weather-and-climate)

打开格点数据、计算诊断量，再运行物理模式与 AI 模型。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 以带标签数组打开 NetCDF 与 GRIB | [pydata/xarray](https://github.com/pydata/xarray) |
| 2 | 绘制地图 | [SciTools/cartopy](https://github.com/SciTools/cartopy) |
| 3 | 计算气象诊断量 | [Unidata/MetPy](https://github.com/Unidata/MetPy) |
| 4 | 用简单气候模型入门 | [climlab/climlab](https://github.com/climlab/climlab) |
| 5 | 在 GPU 上模拟海洋与大气流动 | [CliMA/Oceananigans.jl](https://github.com/CliMA/Oceananigans.jl) |
| 6 | 运行 AI 预报模型 | [NVIDIA/earth2studio](https://github.com/NVIDIA/earth2studio) |

### [从太阳到近地空间](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=space-weather)

获取太阳图像、外推磁场并追踪太阳风。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 检索并绘制太阳数据 | [sunpy/sunpy](https://github.com/sunpy/sunpy) |
| 2 | 外推日冕磁场 | [predsci/POT3D](https://github.com/predsci/POT3D) |
| 3 | 载入日球层探测任务数据 | [spedas/pyspedas](https://github.com/spedas/pyspedas) |
| 4 | 分析辐射带数据 | [spacepy/spacepy](https://github.com/spacepy/spacepy) |
| 5 | 用动理学方法模拟磁层 | [fmihpc/vlasiator](https://github.com/fmihpc/vlasiator) |

## 统计、非线性与数学物理

### [物质的分子动力学](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=molecular-dynamics)

运行粒子模拟、采样稀有事件并测量结构。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 模拟固体、液体与软物质 | [lammps/lammps](https://github.com/lammps/lammps) |
| 2 | 用 Python 在 GPU 上运行粒子模拟 | [glotzerlab/hoomd-blue](https://github.com/glotzerlab/hoomd-blue) |
| 3 | 加入静电与流体力学相互作用 | [espressomd/espresso](https://github.com/espressomd/espresso) |
| 4 | 计算自由能 | [plumed/plumed2](https://github.com/plumed/plumed2) |
| 5 | 测量序参量 | [glotzerlab/freud](https://github.com/glotzerlab/freud) |
| 6 | 分析轨迹 | [MDAnalysis/mdanalysis](https://github.com/MDAnalysis/mdanalysis) |

### [探索混沌与分岔](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=chaos)

积分一个系统、度量它有多混沌，并反推它的方程。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 计算李雅普诺夫指数与吸引子 | [JuliaDynamics/DynamicalSystems.jl](https://github.com/JuliaDynamics/DynamicalSystems.jl) |
| 2 | 从数百个混沌系统中挑选 | [GilpinLab/dysts](https://github.com/GilpinLab/dysts) |
| 3 | 跟踪解的分岔 | [bifurcationkit/BifurcationKit.jl](https://github.com/bifurcationkit/BifurcationKit.jl) |
| 4 | 快速积分大型网络 | [neurophysik/jitcode](https://github.com/neurophysik/jitcode) |
| 5 | 从数据中发现方程 | [dynamicslab/pysindy](https://github.com/dynamicslab/pysindy) |

## 物理 AI 与科学机器学习

### [用神经网络求解偏微分方程](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=physics-informed-ml)

先解一个问题，再学一类问题，最后用公开数据训练。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 从物理信息神经网络入门 | [lululxvi/deepxde](https://github.com/lululxvi/deepxde) |
| 2 | 用成熟的训练策略让它们收敛 | [PredictiveIntelligenceLab/jaxpi](https://github.com/PredictiveIntelligenceLab/jaxpi) |
| 3 | 学习解算子 | [neuraloperator/neuraloperator](https://github.com/neuraloperator/neuraloperator) |
| 4 | 在标准问题上评测 | [pdebench/PDEBench](https://github.com/pdebench/PDEBench) |
| 5 | 用 15 TB 模拟数据训练 | [PolymathicAI/the_well](https://github.com/PolymathicAI/the_well) |
| 6 | 扩展到工业几何 | [NVIDIA/physicsnemo](https://github.com/NVIDIA/physicsnemo) |

### [推断参数与发现公式](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=infer-and-discover)

当似然写不出来，或规律本身未知时。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 从模拟器推断参数 | [sbi-dev/sbi](https://github.com/sbi-dev/sbi) |
| 2 | 用嵌套采样计算证据 | [joshspeagle/dynesty](https://github.com/joshspeagle/dynesty) |
| 3 | 对复杂后验做交叉检验 | [JohannesBuchner/UltraNest](https://github.com/JohannesBuchner/UltraNest) |
| 4 | 搜索简洁公式 | [astroautomata/PySR](https://github.com/astroautomata/PySR) |
| 5 | 搜索公式时保持量纲一致 | [WassimTenachi/PhySO](https://github.com/WassimTenachi/PhySO) |
| 6 | 对常微分方程求解器求导 | [patrick-kidger/diffrax](https://github.com/patrick-kidger/diffrax) |

## 实验仪器、数据采集与分析

### [让实验自动跑起来](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=lab-automation)

连接仪器、运行扫描，再带不确定度拟合数据。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 向仪器发送指令 | [pyvisa/pyvisa](https://github.com/pyvisa/pyvisa) |
| 2 | 使用现成驱动与实时曲线 | [pymeasure/pymeasure](https://github.com/pymeasure/pymeasure) |
| 3 | 获得完整的扫描图形界面 | [PyMoDAQ/PyMoDAQ](https://github.com/PyMoDAQ/PyMoDAQ) |
| 4 | 在线站运行扫描 | [bluesky/bluesky](https://github.com/bluesky/bluesky) |
| 5 | 用模型拟合数据 | [lmfit/lmfit-py](https://github.com/lmfit/lmfit-py) |
| 6 | 传递误差 | [lmfit/uncertainties](https://github.com/lmfit/uncertainties) |

### [处理 X 射线与中子数据](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=xray-and-neutron)

从探测器图像到结构模型。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 将探测器图像积分成曲线 | [silx-kit/pyFAI](https://github.com/silx-kit/pyFAI) |
| 2 | 处理中子散射数据 | [mantidproject/mantid](https://github.com/mantidproject/mantid) |
| 3 | 拟合小角散射 | [SasView/sasview](https://github.com/SasView/sasview) |
| 4 | 拟合反射率 | [refnx/refnx](https://github.com/refnx/refnx) |
| 5 | 模拟谱仪本身 | [mccode-dev/McCode](https://github.com/mccode-dev/McCode) |
| 6 | 重建断层图像 | [tomopy/tomopy](https://github.com/tomopy/tomopy) |

## 通用物理、教学与资源导航

### [用模拟教物理](https://felixjiashengfu.github.io/open-phys-index/?tab=guides&guide=teach-physics)

用三维展示、用视频测量，再把推导做成动画。

| 步骤 | 做什么 | 工具 |
|---:|---|---|
| 1 | 几行代码写出三维场景 | [vpython/vpython-jupyter](https://github.com/vpython/vpython-jupyter) |
| 2 | 在浏览器中打开现成模拟 | [myphysicslab/myphysicslab](https://github.com/myphysicslab/myphysicslab) |
| 3 | 从视频中测量运动 | [OpenSourcePhysics/tracker](https://github.com/OpenSourcePhysics/tracker) |
| 4 | 搭建会动的电路 | [pfalstad/circuitjs1](https://github.com/pfalstad/circuitjs1) |
| 5 | 制作公式动画 | [ManimCommunity/manim](https://github.com/ManimCommunity/manim) |
| 6 | 让计算机检查单位 | [hgrecco/pint](https://github.com/hgrecco/pint) |
