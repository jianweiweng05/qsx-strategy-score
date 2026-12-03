// File transport only. All parsing, financial metrics and next steps come from QSX.
(function () {
  'use strict';
  const API_BASE = 'https://www.quantscopex.com';
  const MAX_BYTES = 8 * 1024 * 1024;
  const COPY = {
    zh: {
      tooLarge: '文件超过 8 MB，请缩小策略或基准文件。',
      unavailable: '评分服务暂时无法连接，请稍后重试。',
      invalidResponse: '评分服务返回异常，请稍后重试。',
      blocked: '请先修正文件格式。',
      mixedUnits: '收益单位混用。请给每个非零百分数加上 %，或统一使用小数收益率。',
      proxyNote: '日级代理比较，择时能力需进一步验证。',
      trades: '交易数', winRate: '胜率', meanTrade: '平均单笔收益', medianTrade: '单笔收益中位数', concentration: '盈利集中度',
    },
    en: {
      tooLarge: 'The file exceeds 8 MB. Use a smaller strategy or benchmark file.',
      unavailable: 'The scoring service is unavailable. Please try again.',
      invalidResponse: 'The scoring service returned an unexpected response. Please try again.',
      blocked: 'Correct the input file first.',
      mixedUnits: 'Return units are mixed. Mark every nonzero percentage with %, or use decimal returns throughout.',
      proxyNote: 'Daily proxy comparison. Timing skill needs further evidence.',
      trades: 'Trades', winRate: 'Win rate', meanTrade: 'Mean trade return', medianTrade: 'Median trade return', concentration: 'Profit concentration',
    },
    ja: {
      tooLarge: 'ファイルが8 MBを超えています。戦略または基準ファイルを小さくしてください。',
      unavailable: 'スコアサービスに接続できません。もう一度お試しください。',
      invalidResponse: 'サービスの応答を確認できません。もう一度お試しください。',
      blocked: '入力ファイルを修正してください。',
      mixedUnits: 'リターンの単位が混在しています。ゼロ以外の百分率に%を付けるか、小数に統一してください。',
      proxyNote: '日次の代理比較です。タイミング能力には追加の根拠が必要です。',
      trades: '取引数', winRate: '勝率', meanTrade: '平均取引リターン', medianTrade: '取引リターン中央値', concentration: '利益集中度',
    },
    ko: {
      tooLarge: '파일이 8 MB를 초과합니다. 전략 또는 기준 파일 크기를 줄여 주세요.',
      unavailable: '점수 서비스에 연결할 수 없습니다. 다시 시도해 주세요.',
      invalidResponse: '서비스 응답을 확인할 수 없습니다. 다시 시도해 주세요.',
      blocked: '입력 파일을 먼저 수정해 주세요.',
      mixedUnits: '수익률 단위가 혼합되어 있습니다. 0이 아닌 백분율에 %를 붙이거나 모두 소수로 입력해 주세요.',
      proxyNote: '일별 대리 비교입니다. 타이밍 능력에는 추가 근거가 필요합니다.',
      trades: '거래 수', winRate: '승률', meanTrade: '평균 거래 수익률', medianTrade: '거래 수익률 중앙값', concentration: '이익 집중도',
    },
    es: {
      tooLarge: 'El archivo supera 8 MB. Reduce el archivo de estrategia o de referencia.',
      unavailable: 'El servicio no está disponible. Vuelve a intentarlo.',
      invalidResponse: 'El servicio devolvió una respuesta inesperada. Vuelve a intentarlo.',
      blocked: 'Corrige primero el archivo de entrada.',
      mixedUnits: 'Las unidades están mezcladas. Añade % a cada porcentaje distinto de cero o usa retornos decimales.',
      proxyNote: 'Comparación diaria aproximada. La habilidad de timing requiere más evidencia.',
      trades: 'Operaciones', winRate: 'Tasa de acierto', meanTrade: 'Retorno medio por operación', medianTrade: 'Mediana por operación', concentration: 'Concentración de beneficios',
    },
    'pt-BR': {
      tooLarge: 'O arquivo excede 8 MB. Reduza o arquivo da estratégia ou da referência.',
      unavailable: 'O serviço está indisponível. Tente novamente.',
      invalidResponse: 'O serviço retornou uma resposta inesperada. Tente novamente.',
      blocked: 'Corrija primeiro o arquivo de entrada.',
      mixedUnits: 'As unidades estão misturadas. Adicione % a cada percentual diferente de zero ou use retornos decimais.',
      proxyNote: 'Comparação diária aproximada. A habilidade de timing exige mais evidências.',
      trades: 'Operações', winRate: 'Taxa de acerto', meanTrade: 'Retorno médio por operação', medianTrade: 'Mediana por operação', concentration: 'Concentração de lucros',
    },
  };

  function copy(lang) {
    return COPY[lang] || COPY.en;
  }

  async function serializeFile(file, lang) {
    if (!file) return null;
    if (file.size > MAX_BYTES) throw new Error(copy(lang).tooLarge);
    const bytes = new Uint8Array(await file.arrayBuffer());
    const chunks = [];
    for (let offset = 0; offset < bytes.length; offset += 32768) {
      chunks.push(String.fromCharCode(...bytes.subarray(offset, offset + 32768)));
    }
    return { name: file.name, type: file.type, data: btoa(chunks.join('')) };
  }

  async function send(action, fields, lang) {
    let response;
    try {
      response = await chrome.runtime.sendMessage({ type: 'qsx-api', action, ...fields });
    } catch (error) {
      throw new Error(copy(lang).unavailable);
    }
    if (!response?.ok) throw new Error(response?.error || copy(lang).unavailable);
    return response.payload;
  }

  async function scoreFile(file, benchmark, asset, lang) {
    const fields = {
      file: await serializeFile(file, lang),
      benchmark: await serializeFile(benchmark, lang),
      asset: asset || '', lang,
    };
    return send('score', fields, lang);
  }

  globalThis.QSXApi = { API_BASE, MAX_BYTES, copy, scoreFile, assets: lang => send('assets', { lang }, lang) };
})();
