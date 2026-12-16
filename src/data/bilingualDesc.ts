import type { LoadedCatalog } from './loadCatalog';
import type { RepoRecord } from '../types/catalog';

export interface BilingualDesc {
  zh: string;
  en: string;
  hasCuratedZh: boolean;
  originalIsZh: boolean;
}

const CJK_RE = /[\u4e00-\u9fff]/;

// Physics technical glossary ordered roughly by specificity for clean Chinese phrase enrichment
const PHYS_GLOSSARY: [RegExp, string][] = [
  [/\bevent generator|\bparton shower|\bmatrix element|\bpythia|\bherwig|\bsherpa|\bmadgraph|\bpowheg/i, '蒙特卡洛事例产生器'],
  [/\bjet\b|\bjets\b|\bfastjet|\banti-kt/i, '喷注重建与喷注物理'],
  [/\bgeant4?\b|\bdetector simulation|\bfull simulation|\bfast simulation|\bdelphes/i, '探测器模拟'],
  [/\btracking\b|\btrack reconstruction|\bvertex|\bkalman/i, '径迹与顶点重建'],
  [/\btrigger\b|\bdaq\b|\bdata acquisition|\breadout|\bfpga/i, '触发与数据采集'],
  [/\blattice qcd|\blattice gauge|\bhmc\b|\bgauge field/i, '格点规范场论'],
  [/\bfeynman|\bloop integral|\bamplitude|\bscattering amplitude|\brenormaliz/i, '费曼图与散射振幅计算'],
  [/\bparton distribution|\bpdf fit|\blhapdf|\bqcd\b/i, '量子色动力学与部分子分布'],
  [/\bneutrino/i, '中微子物理'],
  [/\bdark matter|\bwimp|\baxion/i, '暗物质与新物理'],
  [/\buproot|\bawkward|\broot file|\bcern root|\bhistogram|\bboost-histogram|\bpyhf|\bstatistical fit|\blikelihood/i, '高能物理数据分析与统计推断'],
  [/\bnuclear structure|\bshell model|\bnuclear reaction|\bnuclear data|\bendf\b|\bfission|\bdecay/i, '核结构与核反应'],
  [/\bmonte carlo transport|\bradiation transport|\bdosimetry|\bshielding|\bopenmc|\bmcnp|\bfluka|\bphits/i, '辐射输运与剂量学'],
  [/\breactor|\bneutronics|\bburnup/i, '反应堆物理与中子学'],
  [/\baccelerator|\bbeam dynamics|\blattice design|\bsynchrotron|\bbeamline|\bfree electron laser|\bwakefield/i, '加速器与束流动力学'],
  [/\bcosmolog|\bcmb\b|\bcosmic microwave|\blarge-scale structure|\bpower spectrum|\bboltzmann code/i, '宇宙学与大尺度结构'],
  [/\bgalax|\bstellar|\bstar formation|\bsupernova|\bexoplanet|\btransit|\blight curve|\bphotometry/i, '天体物理观测与建模'],
  [/\bn-body|\bhydrodynamic simulation|\bsph\b|\badaptive mesh|\bamr\b|\bcosmological simulation/i, 'N 体与流体天体模拟'],
  [/\bradio astronomy|\binterferometr|\bradio telescope|\bpulsar|\bfrb\b/i, '射电天文与干涉测量'],
  [/\btelescope|\bfits\b|\bwcs\b|\bastrometry|\bspectrograph|\bdata reduction|\bpipeline reduction/i, '天文数据处理'],
  [/\bgravitational.wave|\bligo|\bvirgo\b|\blisa\b|\bwaveform|\bcompact binar|\bmatched filter/i, '引力波探测与波形'],
  [/\bgeneral relativity|\bnumerical relativity|\bblack hole|\bspacetime|\bgeodesic|\beinstein/i, '广义相对论与黑洞物理'],
  [/\bdensity functional|\bdft\b|\bab initio|\bfirst.principles|\bpseudopotential|\bplane.wave/i, '第一性原理电子结构'],
  [/\bband structure|\bwannier|\btight.binding|\bberry|\btopological/i, '能带与拓扑物态'],
  [/\bdmrg\b|\btensor network|\bmps\b|\bpeps\b|\bitensor/i, '张量网络与 DMRG'],
  [/\bmany.body|\bhubbard|\bdmft\b|\bquantum monte carlo|\bqmc\b|\bexact diagonali/i, '强关联多体计算'],
  [/\bsuperconduct|\bjosephson|\bbcs\b/i, '超导物理'],
  [/\bspin\b|\bmagnet|\bmicromagnet|\bspin wave|\bspintronic/i, '磁性与自旋动力学'],
  [/\bphonon|\blattice dynamics|\bthermal conductivity/i, '声子与晶格动力学'],
  [/\bquantum circuit|\bqubit|\bquantum comput|\bquantum algorithm|\bqiskit|\bcirq|\bpennylane/i, '量子计算与量子线路'],
  [/\bquantum error|\berror correction|\bsurface code|\bstabilizer/i, '量子纠错'],
  [/\bquantum control|\bpulse|\boptimal control|\bopen quantum|\blindblad|\bmaster equation|\bqutip/i, '量子控制与开放量子系统'],
  [/\bquantum key|\bqkd\b|\bentanglement|\bquantum network/i, '量子通信与纠缠'],
  [/\bfdtd|\bmaxwell|\belectromagnetic|\bwaveguide|\bphotonic|\bmetamaterial|\bmeep\b/i, '电磁与光子学仿真'],
  [/\blaser|\bnonlinear optics|\bultrafast|\bpulse propagation|\bfiber/i, '激光与非线性光学'],
  [/\bray tracing|\blens|\boptical design|\bdiffraction|\bfourier optics|\bholograph/i, '光学设计与衍射'],
  [/\bcold atom|\bultracold|\bbose.einstein|\batomic physics|\bion trap|\brydberg/i, '原子分子与冷原子物理'],
  [/\bplasma|\bparticle.in.cell|\bpic\b|\bgyrokinetic|\bvlasov/i, '等离子体模拟'],
  [/\btokamak|\bstellarator|\bfusion|\bequilibrium reconstruction|\bmagnetic confinement/i, '磁约束聚变'],
  [/\bmhd\b|\bmagnetohydrodynamic/i, '磁流体力学'],
  [/\bcfd\b|\bnavier.stokes|\bcomputational fluid|\bopenfoam|\bfinite volume/i, '计算流体力学'],
  [/\bturbulen|\bles\b|\bdns\b|\brans\b/i, '湍流模拟'],
  [/\blattice boltzmann|\blbm\b/i, '格子玻尔兹曼方法'],
  [/\bfinite element|\bfem\b|\bmesh|\bfenics|\bdeal\.ii|\bmfem|\bmultiphysics/i, '有限元与多物理场'],
  [/\bsolid mechanics|\belasticity|\bfracture|\bstructural|\bcontinuum mechanics/i, '连续介质与固体力学'],
  [/\bacoustic|\bvibration|\bwave propagation/i, '声学与波动'],
  [/\bseism|\bearthquake|\bgeophysic|\binversion|\btomograph|\bgravity field|\bmagnetotelluric/i, '地球物理反演与地震学'],
  [/\bclimate|\batmospher|\bweather|\bocean model|\bgeneral circulation/i, '大气海洋与气候模拟'],
  [/\bspace physics|\bheliophysic|\bsolar\b|\bmagnetosphere|\bionosphere|\bspace weather/i, '空间物理与日地物理'],
  [/\bstatistical mechanic|\bising|\bmonte carlo|\bmetropolis|\bphase transition|\bcritical/i, '统计物理与蒙特卡洛'],
  [/\bchaos|\bnonlinear dynamic|\bbifurcation|\bdynamical system|\blyapunov|\bkuramoto/i, '非线性动力学与混沌'],
  [/\bcomplex system|\bnetwork science|\bactive matter|\bagent.based/i, '复杂系统与活性物质'],
  [/\bsymbolic|\bcomputer algebra|\btensor algebra|\bgroup theory|\blie algebra/i, '符号计算与数学物理'],
  [/\bphysics.informed|\bpinn|\bneural operator|\bfno\b|\bdeeponet|\bsurrogate|\bemulator/i, '物理信息神经网络与神经算子'],
  [/\bdifferentiable|\bjax\b|\bautodiff|\bautomatic differentiation/i, '可微物理仿真'],
  [/\bsimulation.based inference|\bnormalizing flow|\bbayesian|\bmcmc|\bnested sampling|\binference/i, '贝叶斯推断与参数估计'],
  [/\bneutron scattering|\bx.ray|\bdiffraction|\bspectroscop|\bbeamtime|\bsmall.angle/i, '散射与谱学实验数据处理'],
  [/\bexperiment control|\binstrument control|\blab automation|\bepics|\btango\b|\bbluesky|\bqcodes|\boscilloscope/i, '实验控制与仪器自动化'],
  [/\bunits?\b|\buncertaint|\berror propagation|\bconstants/i, '物理量单位与不确定度'],
  [/\beducation|\bcourse|\blecture|\bteaching|\btextbook|\bsimulation for students|\binteractive/i, '物理教学与交互演示'],
  [/\bdataset|\bbenchmark|\bcorpus\b/i, '物理数据集与评测基准'],
];

function detectToolKindZh(text: string, isAwesome: boolean): string {
  if (isAwesome) return '精选物理开源资源导航清单';
  if (/\b(dataset|benchmark|corpus)\b/i.test(text)) return '开源数据集与评测基准';
  if (/\b(model|weights|checkpoint|pretrained|llm|transformer)\b/i.test(text)) return '预训练模型与 AI 推理工具';
  if (/\b(desktop|gui|app|workbench|interface|studio|editor|viewer)\b/i.test(text)) return '交互式桌面/网页应用工具';
  if (/\b(web|browser|react|vue|canvas|webgl|space)\b/i.test(text)) return '网页交互工具与在线应用';
  if (/\b(parser|converter|reader|writer|format|extractor|import|export)\b/i.test(text)) return '数据格式解析与转换工具';
  if (/\b(workflow|pipeline|automation|aiida|snakemake|nextflow)\b/i.test(text)) return '自动化计算与分析工作流';
  if (/\b(plugin|extension|add-on|addon|node)\b/i.test(text)) return '扩展插件与生态组件';
  if (/\b(simulator|simulation|solver|engine)\b/i.test(text)) return '数值计算与仿真引擎';
  return '开源物理软件与工具库';
}

function getPlatformContextZh(repo: RepoRecord): string {
  switch (repo.platformId) {
    case 'gitlab':
      return '托管于 GitLab 的';
    case 'huggingface':
      return '发布在 Hugging Face 的';
    case 'zenodo':
      return '归档于 Zenodo/Figshare (带 DOI) 的';
    case 'hepforge':
      return 'HepForge 高能物理社区托管的';
    case 'ascl':
      return 'ASCL 天体物理代码库收录的';
    case 'physics-dir':
      return '物理社区目录 (Scikit-HEP/Astropy/Qiskit/RSD) 收录的';
    case 'swmath':
      return 'swMATH/zbMATH 数理软件索引收录的';
    case 'conda-pypi':
      return 'Conda/PyPI 科学包生态的';
    case 'journals':
      return '学术软件期刊 (CPC/SciPost/A&C 等) 发表的';
    case 'sourceforge':
      return 'SourceForge 经典开源';
    case 'julia-matlab':
      return `${repo.language || 'Julia/MATLAB'} 生态的`;
    case 'academic-web':
      return '课题组/官方主页发布的';
    default:
      return repo.language && repo.language !== 'Other' ? `基于 ${repo.language} 的` : '';
  }
}

const cacheByCatalog = new WeakMap<LoadedCatalog, Map<number, BilingualDesc>>();

export function getBilingualDescription(
  repo: RepoRecord,
  catalog: LoadedCatalog,
  curatedZh?: Record<string, string>
): BilingualDesc {
  let map = cacheByCatalog.get(catalog);
  if (!map) {
    map = new Map<number, BilingualDesc>();
    cacheByCatalog.set(catalog, map);
  }
  const hit = map.get(repo.id);
  if (hit) return hit;

  const curated = curatedZh?.[repo.fullNameLower];
  const rawDesc = repo.desc.trim();

  if (curated) {
    const res: BilingualDesc = {
      zh: curated,
      en: rawDesc,
      hasCuratedZh: true,
      originalIsZh: false,
    };
    map.set(repo.id, res);
    return res;
  }

  if (rawDesc && CJK_RE.test(rawDesc)) {
    const res: BilingualDesc = {
      zh: rawDesc,
      en: '',
      hasCuratedZh: false,
      originalIsZh: true,
    };
    map.set(repo.id, res);
    return res;
  }

  // Synthesize crisp scholarly Chinese summary from domain, subcategory, platform & glossary hits
  const combined = `${repo.fullName} ${rawDesc} ${repo.topicsLower}`;
  const dom = catalog.meta.domains[repo.primaryDomIdx];
  const domZh = dom ? dom.name_zh : '计算物理';
  const sub = repo.subIdxs.length > 0 ? catalog.subcategories[repo.subIdxs[0]] : undefined;
  const subZh = sub ? sub.name_zh : '';

  const matchedTerms: string[] = [];
  for (let i = 0; i < PHYS_GLOSSARY.length; i++) {
    const [re, label] = PHYS_GLOSSARY[i];
    if (re.test(combined) && !matchedTerms.includes(label)) {
      matchedTerms.push(label);
      if (matchedTerms.length >= 3) break;
    }
  }

  const ctxZh = getPlatformContextZh(repo);
  const kindZh = detectToolKindZh(combined, repo.isAwesome);
  const scopeZh = subZh ? `${domZh}（${subZh}）` : domZh;
  const focusZh =
    matchedTerms.length > 0
      ? `，涵盖${matchedTerms.join('、')}`
      : rawDesc
      ? ''
      : '，用于物理研究与数据处理';

  const zh = `${ctxZh}${scopeZh}领域${kindZh}${focusZh}。`;
  const en = rawDesc || `${dom?.name_en || 'Physics'}${sub ? ` · ${sub.name_en}` : ''} open-source tool.`;

  const res: BilingualDesc = {
    zh,
    en,
    hasCuratedZh: false,
    originalIsZh: false,
  };
  map.set(repo.id, res);
  return res;
}
