// Browser-side script for evaluate_script: sign & fetch all PGY API endpoints in one call.
// Arguments: (userId, noteTypeParam)
//   userId: 24-char hex user ID
//   noteTypeParam: "1" (image), "2" (video), "3" (all)
// Returns: { notes_rate_coop, notes_rate_daily, fans_profile, fans_summary, blogger_info, price_data, __timing }

async (userId, noteTypeParam) => {
  const results = {};
  const timings = {};
  const t0 = Date.now();

  if (typeof window._webmsxyw !== 'function') {
    return { __error: 'sign_not_available' };
  }

  const sleep = (ms) => new Promise(r => setTimeout(r, ms));

  const fetchSigned = async (path, label) => {
    const st = Date.now();
    try {
      const headers = window._webmsxyw(path, undefined);
      if (!headers || !headers['X-s']) return { __error: 'sign_empty' };
      const h = {};
      for (const [k, v] of Object.entries(headers)) h[k] = String(v);
      const resp = await fetch(path, { credentials: 'include', headers: h });
      timings[label] = Date.now() - st;
      if (!resp.ok) return { __error: 'http_' + resp.status };
      return await resp.json();
    } catch (e) {
      timings[label] = Date.now() - st;
      return { __error: e.message };
    }
  };

  const ntp = noteTypeParam || '3';

  // 1. notes_rate - coop (business=1, dateType=2=90d, advertiseSwitch=0=natural)
  const coopPath = `/api/solar/kol/data_v3/notes_rate?userId=${userId}&business=1&noteType=${ntp}&dateType=2&advertiseSwitch=0`;
  const coopResp = await fetchSigned(coopPath, 'notes_rate_coop');
  if (coopResp && coopResp.success && coopResp.data) {
    results.notes_rate_coop = coopResp.data;
  } else {
    results.notes_rate_coop = coopResp;
  }

  await sleep(300);

  // 2. notes_rate - daily (business=0)
  const dailyPath = `/api/solar/kol/data_v3/notes_rate?userId=${userId}&business=0&noteType=${ntp}&dateType=2&advertiseSwitch=0`;
  const dailyResp = await fetchSigned(dailyPath, 'notes_rate_daily');
  if (dailyResp && dailyResp.success && dailyResp.data) {
    results.notes_rate_daily = dailyResp.data;
  } else {
    results.notes_rate_daily = dailyResp;
  }

  await sleep(300);

  // 3. fans_profile
  const fansProfilePath = `/api/solar/kol/data_v3/fans_profile?userId=${userId}`;
  const fpResp = await fetchSigned(fansProfilePath, 'fans_profile');
  if (fpResp && fpResp.success && fpResp.data) {
    results.fans_profile = fpResp.data;
  } else {
    results.fans_profile = fpResp;
  }

  await sleep(300);

  // 4. fans_summary
  const fansSummaryPath = `/api/solar/kol/data_v3/fans_summary?userId=${userId}`;
  const fsResp = await fetchSigned(fansSummaryPath, 'fans_summary');
  if (fsResp && fsResp.success && fsResp.data) {
    results.fans_summary = fsResp.data;
  } else {
    results.fans_summary = fsResp;
  }

  await sleep(300);

  // 5. blogger_info
  const bloggerPath = `/api/solar/cooperator/user/blogger/${userId}`;
  const biResp = await fetchSigned(bloggerPath, 'blogger_info');
  if (biResp && biResp.success && biResp.data) {
    results.blogger_info = biResp.data;
  } else {
    results.blogger_info = biResp;
  }

  // 6. Price data from DOM (no API needed)
  try {
    const allText = document.body.innerText;
    const priceData = {};
    const imgMatch = allText.match(/图文笔记一口价[\s\S]*?¥([\d,]+)/);
    if (imgMatch) priceData.imagePrice = parseInt(imgMatch[1].replace(/,/g, ''));
    const vidMatch = allText.match(/视频笔记一口价[\s\S]*?¥([\d,]+)/);
    if (vidMatch) priceData.videoPrice = parseInt(vidMatch[1].replace(/,/g, ''));
    if (priceData.imagePrice || priceData.videoPrice) {
      results.price_data = priceData;
    }
  } catch (e) {
    // DOM price extraction failed, not critical
  }

  results.__timing = { ...timings, total: Date.now() - t0 };
  return results;
}
