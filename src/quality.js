// 画質: 軽量(スマホ) / 高画質(PC)。?q=hi|lo > 前回の選択 > 端末から自動判定
const q = new URLSearchParams(location.search).get('q'); let saved = null; try { saved = localStorage.getItem('hakone-quality'); } catch { }
const phone = matchMedia('(pointer:coarse)').matches || /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);
export const HQ = (['hi', 'lo'].includes(q) ? q : ['hi', 'lo'].includes(saved) ? saved : phone ? 'lo' : 'hi') === 'hi';
export function switchQuality() { try { localStorage.setItem('hakone-quality', HQ ? 'lo' : 'hi'); } catch { } const u = new URL(location.href); if (u.searchParams.has('q')) u.searchParams.set('q', HQ ? 'lo' : 'hi'); u.searchParams.set('v', Date.now().toString(36)); location.replace(u); }
