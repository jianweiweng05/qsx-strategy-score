const DEFAULT_API_BASE = 'https://www.quantscopex.com';
const UI_COPY = {
  zh: {
    apiLabel: 'API 地址',
    assetLabel: '对比资产',
    autoDetect: '自动检测',
    langLabel: '语言',
    strategyFileTitle: '选择策略文件',
    strategyFileHint: 'CSV / TSV / Excel，最大 8 MB',
    benchmarkTitle: '可选：上传基准资产 K 线',
    benchmarkHint: '包含日期和收盘价，用于持有与随机择时对比',
    scoreButton: '开始评分',
    uploadHelp: '支持收益序列、净值曲线、已平仓交易记录和常见回测导出文件。',
    freeRadarLink: '免费虚拟币顶底风险雷达',
    loading: '正在分析策略…',
    anotherButton: '分析另一个策略',
    errorTitle: '分析失败',
    retryButton: '返回重试',
    errorHint: '确认 API 可访问，并上传收益曲线、净值曲线或交易记录 CSV / Excel。',
    fallbackCtaTitle: '继续做完整策略尽调',
    fallbackCtaBody: '免费评分已完成。下一步检查成本、滑点、极端行情窗口和真实逐日盯市回撤。',
    fallbackCtaButton: '查看完整报告',
    noAsset: '未评估',
    customBenchmark: '自定义基准',
    bundledBenchmark: '内置基准',
    bars: '个数据点',
    years: '年',
    unknownError: '发生未知错误，请稍后重试。',
  },
  en: {
    apiLabel: 'API URL',
    assetLabel: 'Benchmark asset',
    autoDetect: 'Auto-detect',
    langLabel: 'Language',
    strategyFileTitle: 'Choose strategy file',
    strategyFileHint: 'CSV / TSV / Excel, max 8 MB',
    benchmarkTitle: 'Optional: upload benchmark price/K-line',
    benchmarkHint: 'date + close/price for hold and random-timing tests',
    scoreButton: 'Score strategy',
    uploadHelp: 'Supports return series, equity curves, closed-trade logs, and common backtest exports.',
    freeRadarLink: 'Free Crypto Top/Bottom Risk Radar',
    loading: 'Analyzing strategy...',
    anotherButton: 'Analyze another strategy',
    errorTitle: 'Analysis failed',
    retryButton: 'Try again',
    errorHint: 'Check that the API is reachable and the file is a return curve, equity curve, or trade log CSV / Excel.',
    fallbackCtaTitle: 'Continue with a full strategy audit',
    fallbackCtaBody: 'The free score is complete. Next check costs, slippage, crisis windows, and true MTM drawdown.',
    fallbackCtaButton: 'View full report',
    noAsset: 'not evaluated',
    customBenchmark: 'custom K-line',
    bundledBenchmark: 'bundled benchmark',
    bars: 'bars',
    years: 'years',
  },
  ja: {
    apiLabel: 'API URL',
    assetLabel: '比較資産',
    autoDetect: '自動検出',
    langLabel: '言語',
    strategyFileTitle: '戦略ファイルを選択',
    strategyFileHint: 'CSV / TSV / Excel、最大8 MB',
    benchmarkTitle: '任意：基準価格/Kラインをアップロード',
    benchmarkHint: 'date + close/priceで保有・ランダム検査',
    scoreButton: 'スコア計算',
    uploadHelp: 'リターン系列、エクイティ曲線、クローズ済み取引ログ、一般的なバックテスト出力に対応します。',
    freeRadarLink: '無料Cryptoトップ/ボトム・リスクレーダー',
    loading: '戦略を分析中...',
    anotherButton: '別の戦略を分析',
    errorTitle: '分析に失敗しました',
    retryButton: '再試行',
    errorHint: 'API接続と、リターン曲線・エクイティ曲線・取引ログのCSV / Excelか確認してください。',
    fallbackCtaTitle: '完全な戦略監査へ進む',
    fallbackCtaBody: '無料スコアは完了しました。次にコスト、スリッページ、危機局面、真のMTMドローダウンを確認します。',
    fallbackCtaButton: '完全レポートを見る',
    noAsset: '未評価',
    customBenchmark: 'カスタムKライン',
    bundledBenchmark: '内蔵ベンチマーク',
    bars: 'データ点',
    years: '年',
  },
  ko: {
    apiLabel: 'API 주소',
    assetLabel: '비교 자산',
    autoDetect: '자동 감지',
    langLabel: '언어',
    strategyFileTitle: '전략 파일 선택',
    strategyFileHint: 'CSV / TSV / Excel, 최대 8 MB',
    benchmarkTitle: '선택: 기준 가격/K-line 업로드',
    benchmarkHint: 'date + close/price로 보유/랜덤 타이밍 검사',
    scoreButton: '전략 점수 계산',
    uploadHelp: '수익률 시계열, 에쿼티 커브, 종료된 거래 로그, 일반 백테스트 내보내기를 지원합니다.',
    freeRadarLink: '무료 Crypto 고점/저점 리스크 레이더',
    loading: '전략 분석 중...',
    anotherButton: '다른 전략 분석',
    errorTitle: '분석 실패',
    retryButton: '다시 시도',
    errorHint: 'API 연결과 수익률/에쿼티/거래 로그 CSV 또는 Excel 파일인지 확인하세요.',
    fallbackCtaTitle: '전체 전략 실사로 계속',
    fallbackCtaBody: '무료 점수는 완료되었습니다. 다음으로 비용, 슬리피지, 위기 구간, 실제 MTM 드로다운을 확인하세요.',
    fallbackCtaButton: '전체 보고서 보기',
    noAsset: '미평가',
    customBenchmark: '사용자 K-line',
    bundledBenchmark: '내장 기준',
    bars: '개 데이터 포인트',
    years: '년',
  },
  es: {
    apiLabel: 'URL de API',
    assetLabel: 'Activo de referencia',
    autoDetect: 'Auto-detectar',
    langLabel: 'Idioma',
    strategyFileTitle: 'Elegir archivo de estrategia',
    strategyFileHint: 'CSV / TSV / Excel, máx. 8 MB',
    benchmarkTitle: 'Opcional: subir precio/K-line de referencia',
    benchmarkHint: 'date + close/price para hold y timing aleatorio',
    scoreButton: 'Puntuar estrategia',
    uploadHelp: 'Soporta series de retornos, curvas de equity, logs de trades cerrados y exports comunes de backtest.',
    freeRadarLink: 'Radar crypto gratis de techos/suelos',
    loading: 'Analizando estrategia...',
    anotherButton: 'Analizar otra estrategia',
    errorTitle: 'Análisis fallido',
    retryButton: 'Reintentar',
    errorHint: 'Verifica que la API responda y que el archivo sea una curva de retornos/equity o un trade log CSV / Excel.',
    fallbackCtaTitle: 'Continuar con auditoría completa',
    fallbackCtaBody: 'El score gratuito está listo. Luego revisa costos, slippage, crisis y drawdown MTM real.',
    fallbackCtaButton: 'Ver informe completo',
    noAsset: 'no evaluado',
    customBenchmark: 'K-line personalizada',
    bundledBenchmark: 'benchmark incluido',
    bars: 'datos',
    years: 'años',
  },
  'pt-BR': {
    apiLabel: 'URL da API',
    assetLabel: 'Ativo de referência',
    autoDetect: 'Auto-detectar',
    langLabel: 'Idioma',
    strategyFileTitle: 'Escolher arquivo da estratégia',
    strategyFileHint: 'CSV / TSV / Excel, máx. 8 MB',
    benchmarkTitle: 'Opcional: enviar preço/K-line de referência',
    benchmarkHint: 'date + close/price para hold e timing aleatório',
    scoreButton: 'Pontuar estratégia',
    uploadHelp: 'Suporta séries de retorno, curvas de equity, logs de trades fechados e exports comuns de backtest.',
    freeRadarLink: 'Radar crypto grátis de topos/fundos',
    loading: 'Analisando estratégia...',
    anotherButton: 'Analisar outra estratégia',
    errorTitle: 'Análise falhou',
    retryButton: 'Tentar novamente',
    errorHint: 'Verifique se a API responde e se o arquivo é uma curva de retorno/equity ou trade log CSV / Excel.',
    fallbackCtaTitle: 'Continuar com auditoria completa',
    fallbackCtaBody: 'O score gratuito está pronto. Depois revise custos, slippage, crises e drawdown MTM real.',
    fallbackCtaButton: 'Ver relatório completo',
    noAsset: 'não avaliado',
    customBenchmark: 'K-line personalizada',
    bundledBenchmark: 'benchmark incluído',
    bars: 'pontos de dados',
    years: 'anos',
  },
};
const DIAGNOSTIC_COPY = {
  zh: {
    open: '查看完整诊断详情',
    close: '收起诊断详情',
    metrics: '核心指标',
    scorecard: '分享评分卡',
    equity: '净值 / 持有对比',
    drawdown: '回撤曲线',
    monteCarlo: '蒙特卡洛压力测试',
    benchmark: '买入持有对比',
    riskEvidence: '风险与证据',
    issues: '主要问题 / 下一步',
    noDetails: '本次返回的是简版评分，没有可展开的诊断数据。',
    noData: '暂无可显示数据',
    noIssues: '未发现明确硬伤。仍建议检查成本、滑点、极端行情窗口和真实逐日盯市回撤。',
    sims: '次模拟',
    profit: '历史重采样盈利占比',
    cagrBand: '年化收益率 5%–95%',
    worst5: '最差 5% 最大回撤',
    strategy: '策略',
    buyHold: '买入持有',
    calmarAlpha: '策略减买入持有',
    ddReduction: '回撤改善',
    retCapture: '收益捕获',
    overlap: '重叠区间',
    edgePersistence: '优势持续性',
    evidence: '证据质量',
    dependency: '资产依赖',
    low: '低',
    medium: '中',
    high: '高',
  },
  en: {
    open: 'View full diagnostic details',
    close: 'Collapse diagnostic details',
    metrics: 'Core metrics',
    scorecard: 'Shareable scorecard',
    equity: 'Equity / Hold comparison',
    drawdown: 'Drawdown curve',
    monteCarlo: 'Monte Carlo stress test',
    benchmark: 'Buy & Hold comparison',
    riskEvidence: 'Risk and evidence',
    issues: 'Main issues / next step',
    noDetails: 'This run returned the compact score only.',
    noData: 'No data available',
    noIssues: 'No clear hard failure in the free scorecard. Next check costs, slippage, crisis windows, and true MTM drawdown.',
    sims: 'simulations',
    profit: 'historical bootstrap profit share',
    cagrBand: 'CAGR 5-95%',
    worst5: 'worst 5% MaxDD',
    strategy: 'Strategy',
    buyHold: 'Buy & Hold',
    calmarAlpha: 'strategy - hold',
    ddReduction: 'drawdown improvement',
    retCapture: 'return capture',
    overlap: 'overlap',
    edgePersistence: 'Edge persistence',
    evidence: 'Evidence quality',
    dependency: 'Asset dependency',
    low: 'Low',
    medium: 'Medium',
    high: 'High',
  },
  ja: {
    open: '診断詳細を表示',
    close: '診断詳細を閉じる',
    metrics: '主要指標',
    scorecard: '共有スコアカード',
    equity: 'エクイティ / 保有比較',
    drawdown: 'ドローダウン',
    monteCarlo: 'モンテカルロ・ストレス',
    benchmark: 'Buy & Hold 比較',
    riskEvidence: 'リスクと証拠',
    issues: '主な問題 / 次の確認',
    noDetails: 'この結果には簡易スコアのみ含まれます。',
    noData: '表示データなし',
    noIssues: '明確な重大問題はありません。次にコスト、スリッページ、危機局面、真のMTMドローダウンを確認してください。',
    sims: '回シミュレーション',
    profit: '過去再標本化の利益比率',
    cagrBand: 'CAGR 5-95%',
    worst5: 'worst 5% MaxDD',
    strategy: '戦略',
    buyHold: 'Buy & Hold',
    calmarAlpha: '戦略 - 保有',
    ddReduction: 'DD改善',
    retCapture: 'リターン捕捉',
    overlap: '重複区間',
    edgePersistence: 'Edge持続性',
    evidence: '証拠品質',
    dependency: '資産依存',
    low: '低',
    medium: '中',
    high: '高',
  },
  ko: {
    open: '전체 진단 상세 보기',
    close: '진단 상세 접기',
    metrics: '핵심 지표',
    scorecard: '공유 스코어카드',
    equity: '에쿼티 / 보유 비교',
    drawdown: '드로다운',
    monteCarlo: '몬테카를로 스트레스',
    benchmark: 'Buy & Hold 비교',
    riskEvidence: '리스크와 증거',
    issues: '주요 문제 / 다음 단계',
    noDetails: '이번 결과에는 간단 점수만 포함됩니다.',
    noData: '표시할 데이터 없음',
    noIssues: '명확한 치명적 문제는 없습니다. 다음으로 비용, 슬리피지, 위기 구간, 실제 MTM 드로다운을 확인하세요.',
    sims: '회 시뮬레이션',
    profit: '과거 재표본 수익 비율',
    cagrBand: 'CAGR 5-95%',
    worst5: 'worst 5% MaxDD',
    strategy: '전략',
    buyHold: 'Buy & Hold',
    calmarAlpha: '전략 - 보유',
    ddReduction: '드로다운 개선',
    retCapture: '수익 포착',
    overlap: '겹친 구간',
    edgePersistence: 'Edge 지속성',
    evidence: '증거 품질',
    dependency: '자산 의존',
    low: '낮음',
    medium: '중간',
    high: '높음',
  },
  es: {
    open: 'Ver diagnóstico completo',
    close: 'Cerrar diagnóstico',
    metrics: 'Métricas clave',
    scorecard: 'Scorecard compartible',
    equity: 'Capital / comparación hold',
    drawdown: 'Drawdown',
    monteCarlo: 'Estrés Monte Carlo',
    benchmark: 'Comparación Buy & Hold',
    riskEvidence: 'Riesgo y evidencia',
    issues: 'Problemas / siguiente paso',
    noDetails: 'Este análisis devolvió solo el score compacto.',
    noData: 'Sin datos disponibles',
    noIssues: 'No hay fallo claro en el scorecard gratuito. Luego revisa costos, slippage, crisis y drawdown MTM real.',
    sims: 'simulaciones',
    profit: 'proporción rentable histórica',
    cagrBand: 'CAGR 5-95%',
    worst5: 'worst 5% MaxDD',
    strategy: 'Estrategia',
    buyHold: 'Buy & Hold',
    calmarAlpha: 'estrategia - hold',
    ddReduction: 'mejora drawdown',
    retCapture: 'captura retorno',
    overlap: 'solape',
    edgePersistence: 'Persistencia edge',
    evidence: 'Calidad evidencia',
    dependency: 'Dependencia activo',
    low: 'Bajo',
    medium: 'Medio',
    high: 'Alto',
  },
  'pt-BR': {
    open: 'Ver diagnóstico completo',
    close: 'Fechar diagnóstico',
    metrics: 'Métricas principais',
    scorecard: 'Scorecard compartilhável',
    equity: 'Capital / comparação hold',
    drawdown: 'Drawdown',
    monteCarlo: 'Estresse Monte Carlo',
    benchmark: 'Comparação Buy & Hold',
    riskEvidence: 'Risco e evidência',
    issues: 'Problemas / próximo passo',
    noDetails: 'Esta análise retornou apenas o score compacto.',
    noData: 'Sem dados disponíveis',
    noIssues: 'Não há falha clara no scorecard gratuito. Depois revise custos, slippage, crises e drawdown MTM real.',
    sims: 'simulações',
    profit: 'proporção lucrativa histórica',
    cagrBand: 'CAGR 5-95%',
    worst5: 'worst 5% MaxDD',
    strategy: 'Estratégia',
    buyHold: 'Buy & Hold',
    calmarAlpha: 'estratégia - hold',
    ddReduction: 'melhora drawdown',
    retCapture: 'captura retorno',
    overlap: 'sobreposição',
    edgePersistence: 'Persistência edge',
    evidence: 'Qualidade evidência',
    dependency: 'Dependência ativo',
    low: 'Baixo',
    medium: 'Médio',
    high: 'Alto',
  },
};

const ARTIFACT_COPY = {
  zh: {
    title: '保存并分享这次结果',
    subtitle: '分享评分卡，或保存免费诊断报告。',
    share: '分享评分卡',
    preparing: '正在生成…',
    png: '下载 PNG',
    pdf: 'PDF',
    email: '发送 PNG + PDF',
    consent: '同时接收少量 QuantScopeX 产品更新。可选，可随时退订。',
    sent: '已发送，请查收邮箱。',
    failed: '操作失败，请稍后重试。',
  },
  en: {
    title: 'Keep and share this result',
    subtitle: 'Share the scorecard, or keep the free diagnostic.',
    share: 'Share scorecard',
    preparing: 'Preparing...',
    png: 'PNG',
    pdf: 'PDF',
    email: 'Email PNG + PDF',
    consent: 'Also send occasional QuantScopeX product updates. Optional; unsubscribe anytime.',
    sent: 'Sent. Check your inbox.',
    failed: 'That did not work. Please try again.',
  },
  ja: {
    title: 'この結果を保存・共有', subtitle: 'スコアカードを共有するか、無料診断を保存します。',
    share: 'スコアカードを共有', preparing: '生成中...', png: 'PNG', pdf: 'PDF', email: 'PNG + PDFをメール送信',
    consent: 'QuantScopeXの製品更新も受け取る（任意、いつでも配信停止可）。', sent: '送信しました。受信トレイを確認してください。', failed: '処理に失敗しました。もう一度お試しください。',
  },
  ko: {
    title: '결과 저장 및 공유', subtitle: '스코어카드를 공유하거나 무료 진단을 보관하세요.',
    share: '스코어카드 공유', preparing: '준비 중...', png: 'PNG', pdf: 'PDF', email: 'PNG + PDF 이메일 보내기',
    consent: 'QuantScopeX 제품 업데이트도 받기 (선택 사항, 언제든 구독 취소 가능).', sent: '보냈습니다. 받은 편지함을 확인하세요.', failed: '처리하지 못했습니다. 다시 시도하세요.',
  },
  es: {
    title: 'Guardar y compartir este resultado', subtitle: 'Comparte la tarjeta o guarda el diagnóstico gratuito de tres páginas.',
    share: 'Compartir tarjeta', preparing: 'Preparando...', png: 'PNG', pdf: 'PDF', email: 'Enviar PNG + PDF',
    consent: 'Recibir también actualizaciones de QuantScopeX (opcional; puedes cancelar cuando quieras).', sent: 'Enviado. Revisa tu bandeja de entrada.', failed: 'No se pudo completar. Inténtalo de nuevo.',
  },
  'pt-BR': {
    title: 'Salvar e compartilhar este resultado', subtitle: 'Compartilhe o scorecard ou guarde o diagnóstico gratuito de três páginas.',
    share: 'Compartilhar scorecard', preparing: 'Preparando...', png: 'PNG', pdf: 'PDF', email: 'Enviar PNG + PDF',
    consent: 'Receber também atualizações da QuantScopeX (opcional; cancele quando quiser).', sent: 'Enviado. Confira sua caixa de entrada.', failed: 'Não foi possível concluir. Tente novamente.',
  },
};

const SHARE_COPY = {
  en: (score) => `My QuantScopeX strategy score is ${score}/100`,
  zh: (score) => `我的 QuantScopeX 策略评分是 ${score}/100`,
  ja: (score) => `私の QuantScopeX 戦略スコアは ${score}/100 です`,
  ko: (score) => `내 QuantScopeX 전략 점수는 ${score}/100입니다`,
  es: (score) => `Mi puntuación de estrategia QuantScopeX es ${score}/100`,
  'pt-BR': (score) => `Minha pontuação de estratégia QuantScopeX é ${score}/100`,
};

const GRADE_COPY = {
  zh: {
    GOLD: '金牌',
    SILVER: '银牌',
    BRONZE: '铜牌',
    PROVISIONAL: '暂定',
    'NEEDS WORK': '需改进',
    FLAGGED: '存疑',
  },
  en: { GOLD: 'Gold', SILVER: 'Silver', BRONZE: 'Bronze', PROVISIONAL: 'Provisional', 'NEEDS WORK': 'Needs work', FLAGGED: 'Flagged' },
  ja: { GOLD: 'ゴールド', SILVER: 'シルバー', BRONZE: 'ブロンズ', PROVISIONAL: '暫定', 'NEEDS WORK': '要改善', FLAGGED: '要検証' },
  ko: { GOLD: '골드', SILVER: '실버', BRONZE: '브론즈', PROVISIONAL: '잠정', 'NEEDS WORK': '개선 필요', FLAGGED: '검증 필요' },
  es: { GOLD: 'Oro', SILVER: 'Plata', BRONZE: 'Bronce', PROVISIONAL: 'Provisional', 'NEEDS WORK': 'Necesita trabajo', FLAGGED: 'Sospechoso' },
  'pt-BR': { GOLD: 'Ouro', SILVER: 'Prata', BRONZE: 'Bronze', PROVISIONAL: 'Provisória', 'NEEDS WORK': 'Precisa melhorar', FLAGGED: 'Sinalizado' },
};

const EDGE_COPY = {
  zh: {
    beat: '跑赢买入持有和随机择时',
    hold_only: '跑赢买入持有，随机对照不可用',
    lost: '未跑赢买入持有',
    random_fail: '相比随机择时没有优势',
    marginal: '优势很薄',
    luck_unclear: '难以和运气区分',
    not_evaluated: '未评估优势',
  },
  en: { beat: 'beats hold + random timing', hold_only: 'beats buy & hold; random control unavailable', lost: 'did NOT beat buy & hold', random_fail: 'no edge over random timing', marginal: 'only a marginal edge', luck_unclear: 'hard to tell from luck', not_evaluated: 'not evaluated — add asset K-line' },
  ja: { beat: '保有とランダムを上回る', hold_only: '買い持ちを上回るがランダム対照不可', lost: '買い持ちに劣後', random_fail: 'ランダムタイミングに優位性なし', marginal: '優位性はわずか', luck_unclear: '運との区別が難しい', not_evaluated: '未評価 - 資産価格を追加' },
  ko: { beat: '보유와 랜덤 타이밍을 상회', hold_only: '매수 보유 상회, 랜덤 대조 불가', lost: '매수 보유보다 낮음', random_fail: '랜덤 타이밍 대비 우위 없음', marginal: '우위가 약함', luck_unclear: '운과 구분이 어려움', not_evaluated: '미평가 - 자산 가격 추가' },
  es: { beat: 'supera hold y timing aleatorio', hold_only: 'supera buy & hold; control aleatorio no disponible', lost: 'no supera buy & hold', random_fail: 'sin ventaja vs timing aleatorio', marginal: 'ventaja marginal', luck_unclear: 'difícil separarlo de suerte', not_evaluated: 'no evaluado - agrega precios del activo' },
  'pt-BR': { beat: 'supera hold e timing aleatório', hold_only: 'supera buy & hold; controle aleatório indisponível', lost: 'não supera buy & hold', random_fail: 'sem vantagem vs timing aleatório', marginal: 'vantagem marginal', luck_unclear: 'difícil separar de sorte', not_evaluated: 'não avaliado - adicione preços do ativo' },
};

const state = {
  file: null,
  benchmarkFile: null,
  result: null,
  artifactBusy: false,
};

const views = {
  upload: document.getElementById('upload-view'),
  loading: document.getElementById('loading-view'),
  result: document.getElementById('result-view'),
  error: document.getElementById('error-view'),
};

const apiBaseInput = document.getElementById('api-base');
const assetInput = document.getElementById('asset');
const langInput = document.getElementById('lang');
const fileInput = document.getElementById('file-input');
const benchmarkInput = document.getElementById('benchmark-input');
const fileName = document.getElementById('file-name');
const benchmarkName = document.getElementById('benchmark-name');
const dropZone = document.getElementById('drop-zone');
const benchmarkZone = document.getElementById('benchmark-zone');
const scoreBtn = document.getElementById('score-btn');
const artifactTitle = document.getElementById('artifact-title');
const artifactSubtitle = document.getElementById('artifact-subtitle');
const shareCardBtn = document.getElementById('share-card-btn');
const downloadCardBtn = document.getElementById('download-card-btn');
const downloadPdfBtn = document.getElementById('download-pdf-btn');
const artifactEmail = document.getElementById('artifact-email');
const artifactMarketing = document.getElementById('artifact-marketing');
const emailArtifactsBtn = document.getElementById('email-artifacts-btn');
const artifactConsentCopy = document.getElementById('artifact-consent-copy');
const artifactStatus = document.getElementById('artifact-status');

function applyManifestVersion() {
  const versionEl = document.getElementById('app-version');
  if (!versionEl) return;
  const version = globalThis.chrome?.runtime?.getManifest?.().version;
  if (version) versionEl.textContent = `v${version}`;
}

function showView(name) {
  Object.entries(views).forEach(([key, el]) => {
    el.classList.toggle('active', key === name);
  });
}

function cleanApiBase(value) {
  return String(value || DEFAULT_API_BASE).trim().replace(/\/+$/, '');
}

function uiCopy(lang = langInput?.value) {
  return UI_COPY[lang] || UI_COPY.en;
}

function artifactCopy(lang = langInput?.value) {
  return ARTIFACT_COPY[lang] || ARTIFACT_COPY.en;
}

function shareCopy(score, lang = langInput?.value) {
  if (score == null || score === '-') return state.result?.headline_local || 'QSX Strategy Score';
  return (SHARE_COPY[lang] || SHARE_COPY.en)(score);
}

function localizedGrade(grade, lang = langInput.value) {
  return GRADE_COPY[lang]?.[grade] || grade;
}

function localizedEdge(edge, lang = langInput.value) {
  return EDGE_COPY[lang]?.[edge] || edge;
}

function localizedPillarName(name, data, lang = langInput.value) {
  const labels = data?.pillar_labels?.[name];
  if (labels?.[lang]) return labels[lang];
  const fallback = {
    'Return quality': {
      zh: '收益质量',
      en: 'Return quality',
      ja: '収益品質',
      ko: '수익 품질',
      es: 'Calidad del retorno',
      'pt-BR': 'Qualidade do retorno',
    },
    Credibility: {
      zh: '过拟合识别',
      en: 'Overfit-risk detection',
      ja: '過剰最適化リスク検出',
      ko: '과최적화 위험 감지',
      es: 'Detección de sobreajuste',
      'pt-BR': 'Detecção de overfit',
    },
    'Path risk': {
        'zh': '路径风险（不含搜索）',
        'en': 'Path risk (excludes search)',
        'ja': '経路リスク（探索を除く）',
        'ko': '경로 위험 (탐색 제외)',
        'es': 'Riesgo de trayectoria (sin búsqueda)',
        'pt-BR': 'Risco da trajetória (sem busca)',
      },
    'Drawdown risk': {
      zh: '回撤控制',
      en: 'Drawdown control',
      ja: 'ドローダウン管理',
      ko: '드로다운 제어',
      es: 'Control de drawdown',
      'pt-BR': 'Controle de drawdown',
    },
    'Edge vs hold/random': {
      zh: '相对持有/随机择时',
      en: 'Edge vs hold/random',
      ja: '保有/ランダム比の優位性',
      ko: '보유/랜덤 대비 우위',
      es: 'Edge vs hold/random',
      'pt-BR': 'Edge vs hold/random',
    },
  };
  return fallback[name]?.[lang] || name;
}

function applyLanguage() {
  const copy = uiCopy();
  document.documentElement.lang = langInput.value === 'zh' ? 'zh-CN' : langInput.value;
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.dataset.i18n;
    if (copy[key]) el.textContent = copy[key];
  });
  const autoOption = assetInput.querySelector('option[value=""]');
  if (autoOption) autoOption.textContent = copy.autoDetect;
  if (!state.file) fileName.textContent = copy.strategyFileHint;
  if (!state.benchmarkFile) benchmarkName.textContent = copy.benchmarkHint;
  const artifact = artifactCopy();
  artifactTitle.textContent = artifact.title;
  artifactSubtitle.textContent = artifact.subtitle;
  shareCardBtn.textContent = artifact.share;
  downloadCardBtn.textContent = artifact.png;
  downloadPdfBtn.textContent = artifact.pdf;
  emailArtifactsBtn.textContent = artifact.email;
  artifactConsentCopy.textContent = artifact.consent;
}

async function loadSettings() {
  if (!globalThis.chrome?.storage) return;
  const saved = await chrome.storage.local.get(['apiBase', 'lang']);
  const apiBase = DEFAULT_API_BASE;
  apiBaseInput.value = apiBase;
  if (saved.apiBase && apiBase !== cleanApiBase(saved.apiBase)) {
    await chrome.storage.local.set({ apiBase });
  }
  if (saved.lang) langInput.value = saved.lang;
}

async function loadAssets() {
  const fallback = ['BTC', 'ETH', 'SOL', 'BNB', 'XRP', 'DOGE', 'SPY', 'QQQ', 'AAPL', 'TSLA'];
  try {
    const payload = await QSXApi.assets(langInput.value);
    const keys = Array.isArray(payload.assets)
      ? payload.assets.map((item) => item.key).filter(Boolean)
      : [];
    populateAssets(keys.length ? keys : fallback);
  } catch (error) {
    populateAssets(fallback);
  }
}

function populateAssets(keys) {
  const current = assetInput.value;
  assetInput.innerHTML = `<option value="">${escapeHtml(uiCopy().autoDetect)}</option>`;
  keys.forEach((key) => {
    const option = document.createElement('option');
    option.value = key;
    option.textContent = key;
    assetInput.appendChild(option);
  });
  if ([...assetInput.options].some((option) => option.value === current)) {
    assetInput.value = current;
  }
}

function saveSettings() {
  if (!globalThis.chrome?.storage) return;
  chrome.storage.local.set({
    apiBase: cleanApiBase(apiBaseInput.value),
    lang: langInput.value,
  });
}

function selectFile(file) {
  state.file = file || null;
  fileName.textContent = file ? file.name : uiCopy().strategyFileHint;
  scoreBtn.disabled = !file;
}

function selectBenchmarkFile(file) {
  state.benchmarkFile = file || null;
  benchmarkName.textContent = file ? file.name : uiCopy().benchmarkHint;
}

async function scoreFile() {
  if (!state.file) return;
  saveSettings();
  showView('loading');

  try {
    const payload = await QSXApi.scoreFile(state.file, state.benchmarkFile, assetInput.value, langInput.value);
    state.result = normalizeScorePayload(payload, langInput.value);
    renderResult(state.result);
    showView('result');
  } catch (error) {
    document.getElementById('error-message').textContent = error.message || uiCopy().unknownError || 'Unknown error';
    document.getElementById('error-hint').textContent = uiCopy().errorHint;
    showView('error');
  }
}

function artifactFormData() {
  if (!state.file) throw new Error('No strategy file selected.');
  const formData = new FormData();
  formData.append('file', state.file);
  formData.append('lang', langInput.value);
  formData.append('input_type', 'auto');
  if (assetInput.value) formData.append('asset_key', assetInput.value);
  if (state.benchmarkFile) formData.append('benchmark_file', state.benchmarkFile);
  return formData;
}

function setArtifactBusy(busy, label = '') {
  state.artifactBusy = busy;
  [shareCardBtn, downloadCardBtn, downloadPdfBtn, emailArtifactsBtn].forEach((button) => {
    button.disabled = busy;
  });
  if (busy && label) artifactStatus.textContent = label;
}

function setArtifactStatus(message, error = false) {
  artifactStatus.textContent = message;
  artifactStatus.classList.toggle('error', error);
}

async function fetchArtifact(kind) {
  const response = await fetch(`${cleanApiBase(apiBaseInput.value)}/api/score/${kind}`, {
    method: 'POST',
    body: artifactFormData(),
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail || `HTTP ${response.status}`);
  }
  return response.blob();
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function downloadArtifact(kind) {
  if (state.artifactBusy) return;
  const copy = artifactCopy();
  setArtifactBusy(true, copy.preparing);
  setArtifactStatus(copy.preparing);
  try {
    const blob = await fetchArtifact(kind);
    downloadBlob(blob, kind === 'pdf' ? 'qsx-free-strategy-diagnostic.pdf' : 'qsx-strategy-scorecard.png');
    setArtifactStatus('');
  } catch (error) {
    setArtifactStatus(error.message || copy.failed, true);
  } finally {
    setArtifactBusy(false);
  }
}

async function shareScorecard() {
  if (state.artifactBusy) return;
  const copy = artifactCopy();
  setArtifactBusy(true, copy.preparing);
  setArtifactStatus(copy.preparing);
  try {
    const blob = await fetchArtifact('card');
    const card = new File([blob], 'qsx-strategy-scorecard.png', { type: 'image/png' });
    const score = state.result?.display ?? state.result?.overall ?? '-';
    const shareData = {
      title: 'QuantScopeX Strategy Score',
      text: shareCopy(score),
      files: [card],
    };
    if (navigator.share && (!navigator.canShare || navigator.canShare(shareData))) {
      await navigator.share(shareData);
    } else {
      downloadBlob(blob, card.name);
    }
    setArtifactStatus('');
  } catch (error) {
    if (!(error instanceof DOMException && error.name === 'AbortError')) {
      setArtifactStatus(error.message || copy.failed, true);
    }
  } finally {
    setArtifactBusy(false);
  }
}

function sharePlatform(platform) {
  const score = state.result?.display ?? state.result?.overall ?? '-';
  const localePath = langInput.value === 'zh' ? 'zh/' : '';
  const scoreUrl = `https://www.quantscopex.com/${localePath}score`;
  const title = shareCopy(score);
  const urls = {
    x: `https://twitter.com/intent/tweet?text=${encodeURIComponent(title)}&url=${encodeURIComponent(scoreUrl)}`,
    linkedin: `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(scoreUrl)}`,
    reddit: `https://www.reddit.com/submit?url=${encodeURIComponent(scoreUrl)}&title=${encodeURIComponent(title)}`,
  };
  window.open(urls[platform], '_blank', 'noopener,noreferrer');
}

async function emailArtifacts() {
  if (state.artifactBusy || !artifactEmail.validity.valid || !artifactEmail.value.trim()) {
    artifactEmail.reportValidity();
    return;
  }
  const copy = artifactCopy();
  setArtifactBusy(true, copy.preparing);
  setArtifactStatus(copy.preparing);
  try {
    const formData = artifactFormData();
    formData.append('email', artifactEmail.value.trim().toLowerCase());
    formData.append('marketing_opt_in', artifactMarketing.checked ? 'true' : 'false');
    const response = await fetch(`${cleanApiBase(apiBaseInput.value)}/api/score/email`, {
      method: 'POST',
      body: formData,
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok || !payload.ok) throw new Error(payload.detail || copy.failed);
    setArtifactStatus(copy.sent);
  } catch (error) {
    setArtifactStatus(error.message || copy.failed, true);
  } finally {
    setArtifactBusy(false);
  }
}

function searchNote(meta, lang) {
  const copy = {
    en: ['Search trials', 'unknown', 'approximate DSR'],
    zh: ['搜索次数', '未知', '近似 DSR'],
    ja: ['探索回数', '不明', '近似 DSR'],
    ko: ['탐색 횟수', '알 수 없음', '근사 DSR'],
    es: ['Pruebas de búsqueda', 'desconocidas', 'DSR aproximado'],
    'pt-BR': ['Tentativas de busca', 'desconhecidas', 'DSR aproximado'],
  }[lang] || ['Search trials', 'unknown', 'approximate DSR'];
  return `${copy[0]}: ${meta.n_trials ?? copy[1]} · ${copy[2]}: ${meta.dsr == null ? 'N/A' : Number(meta.dsr).toFixed(3)}`;
}

function normalizeScorePayload(payload, lang) {
  // Consume the same public score contract as the website; never rescore in JS.
  if (!payload?.report) return payload;
  const report = payload.report;
  const pillars = report.meta?.descriptive_only ? {} : { ...(report.pillars || {}) };
  delete pillars.Credibility;
  if (!report.meta?.descriptive_only) {
    pillars['Path risk'] = { value: report.path_risk ?? report.overfit_risk ?? null, raw: {} };
  }
  return {
    ...report,
    pillars,
    triage: payload.triage,
    headline_local: (report.meta?.descriptive_only && payload.triage?.dependency_lite?.reason) || report.headline_local || report.meta?.headline_local || (lang === 'zh' ? (report.meta?.headline_zh || report.headline) : report.headline),
    meta: { ...(report.meta || {}), resolved_asset: payload.resolved_asset || null,
      benchmark_source: report.meta?.benchmark_source || (payload.benchmark ? (payload.resolved_asset ? 'bundled_asset' : 'custom_file') : null) },
  };
}

function renderResult(data) {
  const display = data.display ?? data.overall;
  const tradeOnly = data.meta?.descriptive_only;
  document.getElementById('score-number').textContent = tradeOnly
    ? String(data.meta.trade_summary?.n_trades ?? '—')
    : Number.isFinite(display) ? Number(display).toFixed(1) : 'N/A';
  const grade = data.grade || data.tier || data.judgement || '--';
  document.getElementById('score-grade').textContent = tradeOnly ? QSXApi.copy(langInput.value).trades : localizedGrade(grade);
  document.getElementById('score-headline').textContent = data.headline_local || data.headline || '';

  const pillars = Object.entries(data.pillars || {});
  document.getElementById('pillar-list').innerHTML = pillars.map(([name, pillar]) => {
    const value = pillar.value == null ? null : Math.max(0, Math.min(100, Number(pillar.value)));
    const label = localizedPillarName(name, data);
    return `
      <div class="pillar">
        <div class="pillar-name" title="${escapeHtml(label)}">${escapeHtml(label)}</div>
        <div class="pillar-track"><div class="pillar-fill" style="width:${value ?? 0}%"></div></div>
        <div class="pillar-value">${value == null ? 'N/A' : Math.round(value)}</div>
      </div>
    `;
  }).join('');

  const meta = data.meta || {};
  const copy = uiCopy();
  const source = meta.benchmark_source === 'custom_file' ? copy.customBenchmark : meta.benchmark_source === 'bundled_asset' ? copy.bundledBenchmark : '';
  const asset = meta.resolved_asset || (source ? '' : copy.noAsset);
  const bars = meta.n ? `${meta.n} ${copy.bars}` : '';
  const years = meta.span_years ? `${Number(meta.span_years).toFixed(2)} ${copy.years}` : '';
  const edge = data.meta?.comparison_labels?.[langInput.value] || (data.lights?.edge ? localizedEdge(data.lights.edge) : '');
  document.getElementById('meta-line').textContent = meta.descriptive_only
    ? `core ${meta.core_version || 'unknown'}`
    : [asset, source, bars, years, edge, `core ${meta.core_version || 'unknown'}`, searchNote(meta, langInput.value), QSXApi.copy(langInput.value).proxyNote].filter(Boolean).join(' · ');

  const flags = Array.isArray(data.flags) ? data.flags : [];
  document.getElementById('flag-list').innerHTML = flags.map((flag) => {
    const severity = flag.severity || 'warn';
    const msg = flag.msg_local || flag.msg || flag.code || JSON.stringify(flag);
    return `<div class="flag ${escapeHtml(severity)}">${escapeHtml(msg)}</div>`;
  }).join('');

  const detailRoot = document.getElementById('detail-root');
  if (detailRoot) {
    detailRoot.innerHTML = renderDiagnosticDetails(data, langInput.value);
  }

  const smartRoot = document.getElementById('smart-cta-root');
  if (smartRoot) {
    smartRoot.innerHTML = renderSmartCTA(data, langInput.value);
  }
}

function renderSmartCTA(data, lang) {
  if (!window.QSXSmartCTA) {
    const copy = uiCopy(lang);
    return `
      <section class="smart-cta compact pro">
        <div class="smart-cta-main">
          <div class="smart-cta-kicker">${escapeHtml(copy.fallbackCtaButton)}</div>
          <h3>${escapeHtml(copy.fallbackCtaTitle)}</h3>
          <p>${escapeHtml(copy.fallbackCtaBody)}</p>
          <div class="smart-cta-actions">
            <a class="smart-cta-primary" href="https://www.quantscopex.com/report?utm_source=chrome_ext&utm_medium=fallback_cta&utm_campaign=tv_extension" target="_blank" rel="noopener noreferrer">
              ${escapeHtml(copy.fallbackCtaButton)}
            </a>
          </div>
        </div>
      </section>
    `;
  }
  const cta = window.QSXSmartCTA.getSmartCTA(data, lang);
  return `
    <section class="smart-cta compact ${escapeHtml(cta.kind)}">
      <div class="smart-cta-main">
        <div class="smart-cta-kicker">${escapeHtml(cta.kicker)}</div>
        <h3>${escapeHtml(cta.title)}</h3>
        <p>${escapeHtml(cta.body)}</p>
        <div class="smart-cta-actions">
          ${cta.primaryUrl ? `<a class="smart-cta-primary" href="${escapeHtml(cta.primaryUrl)}" target="_blank" rel="noopener noreferrer">
            ${escapeHtml(cta.button)}
          </a>` : `<p>${escapeHtml(cta.button)}</p>`}
        </div>
      </div>
      <div class="smart-cta-proof">
        <span>${escapeHtml(cta.evidenceLabel)}</span>
        ${cta.evidence.slice(0, 3).map(item => `<strong>${escapeHtml(item)}</strong>`).join('')}
      </div>
    </section>
  `;
}

function renderDiagnosticDetails(data, lang) {
  const copy = detailCopy(lang);
  const diagnostics = data.diagnostics || {};
  const hasDiagnosticData = Boolean(
    diagnostics.core_metrics ||
    diagnostics.benchmark ||
    diagnostics.monte_carlo ||
    diagnostics.charts ||
    data.scorecard_png_base64 ||
    data.triage
  );
  const content = hasDiagnosticData ? renderDiagnosticBody(data, copy) : `<p class="detail-muted">${escapeHtml(copy.noDetails)}</p>`;
  if (data.meta?.descriptive_only) return `<div class="diagnostic-details"><div class="diagnostic-body">${content}</div></div>`;
  return `
    <details class="diagnostic-details">
      <summary>
        <span>${escapeHtml(copy.open)}</span>
        <strong>${escapeHtml(copy.close)}</strong>
      </summary>
      <div class="diagnostic-body">${content}</div>
    </details>
  `;
}

function renderDiagnosticBody(data, copy) {
  const diagnostics = data.diagnostics || {};
  const core = diagnostics.core_metrics || {};
  const benchmark = diagnostics.benchmark;
  const mc = diagnostics.monte_carlo;
  const triage = data.triage || {};
  const charts = diagnostics.charts || {};

  if (data.meta?.descriptive_only) {
    const trade = data.meta.trade_summary || {};
    const labels = QSXApi.copy(langInput.value);
    return `<section class="detail-panel"><div class="detail-metric-grid two">
      ${detailMetric(labels.trades, fmtNum(trade.n_trades, 0))}
      ${detailMetric(labels.winRate, fmtPct(trade.win_rate == null ? null : trade.win_rate * 100))}
      ${detailMetric(labels.meanTrade, fmtPct(trade.mean_return == null ? null : trade.mean_return * 100))}
      ${detailMetric(labels.medianTrade, fmtPct(trade.median_return == null ? null : trade.median_return * 100))}
      </div></section>`;
  }

  return `
    ${data.scorecard_png_base64 ? `
      <section class="detail-panel">
        <h3>${escapeHtml(copy.scorecard)}</h3>
        <img class="detail-scorecard" src="data:image/png;base64,${data.scorecard_png_base64}" alt="QSX scorecard">
      </section>
    ` : ''}

    <section class="detail-panel">
      <h3>${escapeHtml(copy.metrics)}</h3>
      <div class="detail-metric-grid">
        ${detailMetric('CAGR', fmtPct(core.cagr_pct))}
        ${detailMetric('Sharpe', fmtNum(core.sharpe, 2))}
        ${detailMetric('Sortino', fmtNum(core.sortino, 2))}
        ${detailMetric('Calmar', fmtNum(core.calmar, 2))}
        ${detailMetric('MaxDD', fmtPct(core.max_drawdown_pct))}
        ${detailMetric('CVaR 5%', fmtPct(core.cvar5_pct))}
      </div>
    </section>

    <section class="detail-panel">
      <h3>${escapeHtml(charts.equity?.title || copy.equity)}</h3>
      ${renderLineChart(charts.equity, copy)}
    </section>

    <section class="detail-panel">
      <h3>${escapeHtml(charts.drawdown?.title || copy.drawdown)}</h3>
      ${renderLineChart(charts.drawdown, copy, { percentAxis: true })}
    </section>

    <section class="detail-panel">
      <h3>${escapeHtml(copy.monteCarlo)}</h3>
      ${mc ? `
        <div class="detail-note">
          <strong>${escapeHtml(String(mc.n_sims))} ${escapeHtml(copy.sims)}</strong>
          <span>${escapeHtml(copy.profit)} ${fmtPct(mc.prob_profit_pct)} · ${escapeHtml(copy.cagrBand)} ${fmtPct(mc.cagr_p5_pct)} / ${fmtPct(mc.cagr_p95_pct)} · ${escapeHtml(copy.worst5)} ${fmtPct(mc.maxdd_worst5_pct)}</span>
        </div>
        ${renderBandChart(charts.monte_carlo, copy)}
      ` : `<p class="detail-muted">${escapeHtml(copy.noData)}</p>`}
    </section>

    <section class="detail-panel">
      <h3>${escapeHtml(copy.benchmark)}</h3>
      ${benchmark ? renderBenchmark(benchmark, copy) : `<p class="detail-muted">${escapeHtml(copy.noData)}</p>`}
    </section>

    <section class="detail-panel">
      <h3>${escapeHtml(copy.riskEvidence)}</h3>
      ${renderRiskEvidence(diagnostics.risk_tags || [], triage, copy)}
    </section>

    <section class="detail-panel">
      <h3>${escapeHtml(copy.issues)}</h3>
      ${renderIssues(diagnostics.issues || data.flags || [], copy)}
    </section>
  `;
}

function renderBenchmark(benchmark, copy) {
  return `
    <div class="detail-metric-grid two">
      ${detailMetric('Calmar Alpha', fmtNum(benchmark.cal_alpha, 2), copy.calmarAlpha)}
      ${detailMetric('DD Reduction', fmtPct(benchmark.dd_reduction_pct), copy.ddReduction)}
      ${detailMetric('Return Capture', fmtNum(benchmark.ret_capture, 2), copy.retCapture)}
      ${detailMetric('Strategy CAGR', fmtPct(benchmark.strategy?.cagr_pct), `MDD ${fmtPct(benchmark.strategy?.mdd_pct)}`)}
      ${detailMetric('Buy&Hold CAGR', fmtPct(benchmark.buy_hold?.cagr_pct), `MDD ${fmtPct(benchmark.buy_hold?.mdd_pct)}`)}
      ${detailMetric(copy.overlap, `${fmtNum(benchmark.overlap_days, 0)}d`, [benchmark.window_start, benchmark.window_end].filter(Boolean).join(' -> '))}
    </div>
  `;
}

function renderRiskEvidence(riskTags, triage, copy) {
  const dep = triage.dependency_lite || {};
  const evidence = triage.evidence_confidence || {};
  const persistence = triage.edge_persistence || {};
  return `
    <div class="detail-risk-list">
      ${riskTags.map((tag) => `
        <div class="detail-risk ${escapeHtml(tag.level || 'medium')}">
          <span>${escapeHtml(tag.label || '')}</span>
          <strong>${escapeHtml(riskLevel(tag.level, copy))}</strong>
        </div>
      `).join('')}
    </div>
    <div class="detail-metric-grid">
      ${detailMetric(copy.edgePersistence, persistence.label_local || persistence.label || '-')}
      ${detailMetric(copy.evidence, evidence.level_local || evidence.level || '-', evidence.observations ? `${evidence.observations} ${dep.type === 'trade_dependency_scan' ? QSXApi.copy(langInput.value).trades : uiCopy().bars}` : '')}
      ${detailMetric(dep.type === 'trade_dependency_scan' ? QSXApi.copy(langInput.value).concentration : copy.dependency, dep.label_local || dep.label || '-', dep.reason || '')}
    </div>
  `;
}

function renderIssues(issues, copy) {
  if (!issues.length) {
    return `<p class="detail-muted">${escapeHtml(copy.noIssues)}</p>`;
  }
  return `
    <div class="detail-issue-list">
      ${issues.slice(0, 5).map((issue, index) => {
        const text = issue.problem_local || (langInput.value === 'zh' ? issue.problem_zh : issue.problem) || issue.msg || issue.code || JSON.stringify(issue);
        const direction = issue.direction_local || (langInput.value === 'zh' ? issue.direction_zh : issue.direction) || '';
        return `
          <div class="detail-issue">
            <span>${index + 1}</span>
            <div>
              <strong>${escapeHtml(text)}</strong>
              ${direction ? `<p>${escapeHtml(direction)}</p>` : ''}
            </div>
          </div>
        `;
      }).join('')}
    </div>
  `;
}

function renderLineChart(chart, copy, options = {}) {
  const strategy = chart?.strategy || [];
  const buyHold = chart?.buy_hold || [];
  if (!strategy.length) {
    return `<div class="detail-chart-empty">${escapeHtml(copy.noData)}</div>`;
  }
  const series = [{ label: copy.strategy, points: strategy, color: '#1c7c54' }];
  if (buyHold.length) {
    series.push({ label: copy.buyHold, points: buyHold, color: '#b7791f' });
  }
  return renderSvgChart(series, copy, options);
}

function renderBandChart(chart, copy) {
  const band = chart?.band || [];
  if (!band.length) {
    return `<div class="detail-chart-empty">${escapeHtml(copy.noData)}</div>`;
  }
  return renderSvgChart([
    { label: '5%', points: band.map((p) => ({ x: p.x, y: p.lo })), color: '#94a3b8', muted: true },
    { label: 'Median', points: band.map((p) => ({ x: p.x, y: p.mid })), color: '#3157d5' },
    { label: '95%', points: band.map((p) => ({ x: p.x, y: p.hi })), color: '#94a3b8', muted: true },
  ], copy);
}

function renderSvgChart(series, copy, options = {}) {
  const width = 320;
  const height = 148;
  const pad = { top: 10, right: 12, bottom: 24, left: 38 };
  const allValues = series.flatMap((item) => item.points.map((point) => Number(point.y)).filter(Number.isFinite));
  if (!allValues.length) {
    return `<div class="detail-chart-empty">${escapeHtml(copy.noData)}</div>`;
  }
  let minY = Math.min(...allValues);
  let maxY = Math.max(...allValues);
  if (minY === maxY) {
    minY -= 1;
    maxY += 1;
  }
  const xMax = Math.max(...series.map((item) => Math.max(1, item.points.length - 1)));
  const x = (index) => pad.left + (index / xMax) * (width - pad.left - pad.right);
  const y = (value) => pad.top + ((maxY - value) / (maxY - minY)) * (height - pad.top - pad.bottom);
  const paths = series.map((item) => {
    const d = item.points.map((point, index) => `${index === 0 ? 'M' : 'L'} ${x(index).toFixed(1)} ${y(Number(point.y)).toFixed(1)}`).join(' ');
    return `<path d="${d}" fill="none" stroke="${item.color}" stroke-width="${item.muted ? 1.4 : 2.2}" stroke-linecap="round" stroke-linejoin="round" opacity="${item.muted ? 0.8 : 1}"/>`;
  }).join('');
  const zeroLine = minY < 0 && maxY > 0
    ? `<line x1="${pad.left}" y1="${y(0).toFixed(1)}" x2="${width - pad.right}" y2="${y(0).toFixed(1)}" stroke="#d7deeb" stroke-dasharray="4 4"/>`
    : '';
  return `
    <div class="detail-chart">
      <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="diagnostic chart">
        <line x1="${pad.left}" y1="${pad.top}" x2="${pad.left}" y2="${height - pad.bottom}" stroke="#d7deeb"/>
        <line x1="${pad.left}" y1="${height - pad.bottom}" x2="${width - pad.right}" y2="${height - pad.bottom}" stroke="#d7deeb"/>
        ${zeroLine}
        ${paths}
        <text x="${pad.left}" y="${pad.top + 8}" class="detail-axis">${escapeHtml(axisLabel(maxY, options))}</text>
        <text x="${pad.left}" y="${height - pad.bottom - 4}" class="detail-axis">${escapeHtml(axisLabel(minY, options))}</text>
      </svg>
      <div class="detail-legend">
        ${series.map((item) => `<span><i style="background:${item.color}"></i>${escapeHtml(item.label)}</span>`).join('')}
      </div>
    </div>
  `;
}

function detailMetric(label, value, note = '') {
  return `
    <div class="detail-card">
      <span>${escapeHtml(label)}</span>
      <strong>${escapeHtml(value == null || value === '' ? '-' : value)}</strong>
      ${note ? `<em>${escapeHtml(note)}</em>` : ''}
    </div>
  `;
}

function detailCopy(lang) {
  return DIAGNOSTIC_COPY[lang] || DIAGNOSTIC_COPY.en;
}

function riskLevel(level, copy) {
  if (level === 'low') return copy.low;
  if (level === 'high') return copy.high;
  return copy.medium;
}

function fmtNum(value, digits = 1) {
  const n = value == null ? NaN : Number(value);
  return Number.isFinite(n) ? n.toFixed(digits) : 'N/A';
}

function fmtPct(value, digits = 1) {
  const n = value == null ? NaN : Number(value);
  return Number.isFinite(n) ? `${n.toFixed(digits)}%` : 'N/A';
}

function axisLabel(value, options = {}) {
  if (options.percentAxis) return fmtPct(value, 0);
  const abs = Math.abs(Number(value));
  if (abs >= 1000) return Number(value).toFixed(0);
  if (abs >= 10) return Number(value).toFixed(1);
  return Number(value).toFixed(2);
}

function escapeHtml(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

fileInput.addEventListener('change', (event) => {
  selectFile(event.target.files[0]);
});

dropZone.addEventListener('dragover', (event) => {
  event.preventDefault();
  dropZone.classList.add('dragover');
});

dropZone.addEventListener('dragleave', () => {
  dropZone.classList.remove('dragover');
});

dropZone.addEventListener('drop', (event) => {
  event.preventDefault();
  dropZone.classList.remove('dragover');
  selectFile(event.dataTransfer.files[0]);
});

benchmarkInput.addEventListener('change', (event) => {
  selectBenchmarkFile(event.target.files[0]);
});

benchmarkZone.addEventListener('dragover', (event) => {
  event.preventDefault();
  benchmarkZone.classList.add('dragover');
});

benchmarkZone.addEventListener('dragleave', () => {
  benchmarkZone.classList.remove('dragover');
});

benchmarkZone.addEventListener('drop', (event) => {
  event.preventDefault();
  benchmarkZone.classList.remove('dragover');
  selectBenchmarkFile(event.dataTransfer.files[0]);
});

scoreBtn.addEventListener('click', scoreFile);
shareCardBtn.addEventListener('click', shareScorecard);
downloadCardBtn.addEventListener('click', () => downloadArtifact('card'));
downloadPdfBtn.addEventListener('click', () => downloadArtifact('pdf'));
emailArtifactsBtn.addEventListener('click', emailArtifacts);
document.querySelectorAll('[data-share-platform]').forEach((button) => {
  button.addEventListener('click', () => sharePlatform(button.dataset.sharePlatform));
});

document.getElementById('retry-btn').addEventListener('click', () => showView('upload'));
langInput.addEventListener('change', () => {
  applyLanguage();
  saveSettings();
});
document.getElementById('another-btn').addEventListener('click', () => {
  fileInput.value = '';
  benchmarkInput.value = '';
  selectFile(null);
  selectBenchmarkFile(null);
  state.result = null;
  setArtifactStatus('');
  showView('upload');
});

async function initPopup() {
  await loadSettings();
  applyManifestVersion();
  applyLanguage();
  await loadAssets();
}

initPopup();
