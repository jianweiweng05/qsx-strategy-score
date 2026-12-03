(function () {
  'use strict';

  const COPY = {
    zh: {
      kicker: '建议下一步', evidence: '本次依据',
      review: '请先补充输入与对照证据',
      body: '查看本次报告的输入说明与对照原因，再决定下一步。',
      score: '评分', trades: '交易描述统计',
    },
    en: {
      kicker: 'Next step', evidence: 'Evidence from this run',
      review: 'Complete the input and comparison evidence',
      body: 'Review the input notes and comparison reasons before choosing a next step.',
      score: 'Score', trades: 'Descriptive trade statistics',
    },
    ja: {
      kicker: '次のステップ', evidence: '今回の根拠',
      review: '入力と比較の根拠を補ってください',
      body: '入力の説明と比較結果を確認し、次の手順を選んでください。',
      score: 'スコア', trades: '取引の記述統計',
    },
    ko: {
      kicker: '다음 단계', evidence: '이번 결과의 근거',
      review: '입력 및 비교 근거를 보완해 주세요',
      body: '입력 설명과 비교 결과를 확인한 후 다음 단계를 선택해 주세요.',
      score: '점수', trades: '거래 기술 통계',
    },
    es: {
      kicker: 'Siguiente paso', evidence: 'Evidencia de este análisis',
      review: 'Completa los datos y la evidencia de comparación',
      body: 'Revisa las notas de entrada y los motivos de comparación antes de continuar.',
      score: 'Puntuación', trades: 'Estadísticas descriptivas de operaciones',
    },
    'pt-BR': {
      kicker: 'Próximo passo', evidence: 'Evidências desta análise',
      review: 'Complete os dados e as evidências de comparação',
      body: 'Revise as notas dos dados e os motivos da comparação antes de continuar.',
      score: 'Pontuação', trades: 'Estatísticas descritivas das operações',
    },
  };

  function getSmartCTA(data, lang = 'en') {
    const copy = COPY[lang] || COPY.en;
    const next = data.triage?.next_step;
    const action = next?.primary_action;
    const needsEvidence = ['add_account_path', 'review_comparison_limits'].includes(action?.id);
    const route = data.meta?.descriptive_only || needsEvidence ? 'collect_evidence' : next?.route;
    const paidOrOverlay = route === 'pro' || route === 'overlay';
    let primaryUrl = null;
    if (paidOrOverlay) {
      const path = route === 'overlay' ? '/tools' : '/report';
      const url = new URL(`https://www.quantscopex.com${lang === 'zh' ? '/zh' : ''}${path}`);
      url.search = new URLSearchParams({
        utm_source: 'chrome_ext', utm_medium: 'next_step', utm_campaign: 'qsx_strategy_score',
        utm_content: action?.id || route,
      }).toString();
      if (route === 'overlay') url.hash = 'free-risk-check';
      primaryUrl = url.toString();
    }
    const numericScore = data.display == null ? NaN : Number(data.display);
    const evidence = [Number.isFinite(numericScore) ? `${copy.score} ${numericScore.toFixed(1)}/100` : copy.trades];
    const comparison = data.meta?.comparison_labels?.[lang];
    if (comparison) evidence.push(comparison);
    const dependency = data.triage?.dependency_lite;
    if (dependency?.type === 'trade_dependency_scan' && dependency.label_local) evidence.push(dependency.label_local);
    return {
      kind: paidOrOverlay ? route : 'evidence', kicker: copy.kicker,
      title: next?.title || copy.review, body: next?.body || copy.body,
      button: action?.label || copy.review, primaryUrl,
      secondaryUrl: null, secondaryLabel: '', evidenceLabel: copy.evidence, evidence,
    };
  }

  globalThis.QSXSmartCTA = { getSmartCTA };
})();
