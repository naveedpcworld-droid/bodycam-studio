// DI Pro — Dr Insanity level scenes (Remotion). Saara data dipro.py se props mein aata hai; yahan sirf look hai.
import React from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile,
  useCurrentFrame, useVideoConfig, Easing,
} from 'remotion';
import {useAudioData, visualizeAudio} from '@remotion/media-utils';

const FPS = 30;
const RED = '#E8202A';
const CYAN = '#3FE6FF';
const ease = Easing.bezier(0.22, 1, 0.36, 1);

type W = [number, number, string];
export type Cap = {
  font: string; size: number; color: string; active: string | null; dim: number; bg: string; stroke: number;
  y: number; upper: boolean; words: number; pop: boolean; shadow: boolean; weight?: number;
};
export type Beat = {type: string; dur: number; [k: string]: any};
export type Props = {items: Beat[]; words: Record<string, W[]>; cap: Cap; width?: number; height?: number; channel?: string};

export const DEMO: Props = {
  items: [{type: 'sting', dur: 2.5, text: 'CASE FILES'}], words: {},
  cap: {font: 'Inter', size: 46, color: '#fff', active: null, dim: 0.35, bg: 'rgba(6,8,12,0.72)', stroke: 0, y: 0.86, upper: false, words: 6, pop: false, shadow: false},
};

const Ctx = React.createContext<Props>(DEMO);
const useU = () => {
  const {width, height} = useVideoConfig();
  return Math.min(width, height) / 1080;
};

const fontFaces = `
@font-face{font-family:Anton;src:url(${staticFile('Anton-Regular.ttf')})}
@font-face{font-family:Inter;src:url(${staticFile('Inter-Bold.ttf')})}
@font-face{font-family:Courier;src:url(${staticFile('CourierPrime-Bold.ttf')})}
@font-face{font-family:Playfair;src:url(${staticFile('PlayfairDisplay-Bold.ttf')})}`;

// ------------------------------------------------------------------ captions (student style: edit.json "captions")
export const Captions: React.FC<{k?: string; offset?: number; color?: (t: number) => string | null}> = ({k, offset = 0, color}) => {
  const f = useCurrentFrame();
  const {words, cap} = React.useContext(Ctx);
  const u = useU();
  if (!k || !words[k]) return null;
  const t = f / FPS + offset;
  const ws = words[k];
  const chunks: W[][] = [];
  let cur: W[] = [];
  for (const w of ws) {
    if (cur.length && (cur.length >= cap.words || w[0] - cur[cur.length - 1][1] > 0.6 || /[.?!]$/.test(cur[cur.length - 1][2]))) {
      chunks.push(cur); cur = [];
    }
    cur.push(w);
  }
  if (cur.length) chunks.push(cur);
  const ch = chunks.find((c, i) => t >= c[0][0] - 0.05 && t < (chunks[i + 1] ? Math.min(chunks[i + 1][0][0], c[c.length - 1][1] + 0.6) : c[c.length - 1][1] + 0.6));
  if (!ch) return null;
  const stroke = cap.stroke ? Array.from({length: 8}).map((_, i) => {
    const a = (i / 8) * Math.PI * 2; const r = cap.stroke * u;
    return `${(Math.cos(a) * r).toFixed(1)}px ${(Math.sin(a) * r).toFixed(1)}px 0 #000`;
  }).join(',') : '';
  const shadow = [stroke, cap.shadow ? `0 ${4 * u}px ${18 * u}px rgba(0,0,0,0.9)` : ''].filter(Boolean).join(',');
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: `${cap.y * 100}%`, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center', zIndex: 50}}>
      <div style={{background: cap.bg || 'transparent', padding: cap.bg ? `${10 * u}px ${26 * u}px` : 0, borderRadius: 8 * u, fontFamily: cap.font,
        fontSize: cap.size * u, maxWidth: '82%', textAlign: 'center', lineHeight: 1.22, textTransform: cap.upper ? 'uppercase' : 'none', letterSpacing: cap.upper ? 1 : 0}}>
        {ch.map(([s, e, w], i) => {
          const on = t >= s - 0.02;
          const now = t >= s - 0.02 && t < e + 0.05;
          const base = (color && color(s)) || cap.color;
          const c = now && cap.active ? cap.active : base;
          const p = cap.pop && now ? spring({frame: Math.round((t - s) * FPS), fps: FPS, config: {damping: 10, stiffness: 220}}) : 1;
          return (
            <span key={i} style={{display: 'inline-block', margin: `0 ${0.14 * cap.size * u}px`, color: c, opacity: on ? 1 : cap.dim,
              transform: cap.pop && now ? `scale(${1 + 0.18 * (1 - Math.abs(1 - p))})` : undefined, textShadow: shadow}}>{w}</span>
          );
        })}
      </div>
    </div>
  );
};

const Tag: React.FC<{text?: string}> = ({text}) => {
  const u = useU();
  if (!text) return null;
  return <div style={{position: 'absolute', left: 40 * u, bottom: 34 * u, fontFamily: 'Courier', fontSize: 24 * u, color: '#e6e6e6', letterSpacing: 1, textShadow: '0 0 6px #000', zIndex: 40}}>[{text}]</div>;
};

const Vignette: React.FC = () => <AbsoluteFill style={{pointerEvents: 'none', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />;

const VO: React.FC<{b: Beat}> = ({b}) => (b.vo ? (
  <Sequence from={Math.round((b.voAt || 0.3) * FPS)}>
    <Audio src={staticFile(b.vo)} />
    <Captions k={b.vo} />
  </Sequence>
) : null);

// ------------------------------------------------------------------ highlights (shuru ke 10-15 s)
const Highlight: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const u = useU();
  const sc = interpolate(f, [0, b.dur * FPS], [1.12, 1.0], {extrapolateRight: 'clamp', easing: ease});
  const flash = interpolate(f, [0, 5], [0.9, 0], {extrapolateRight: 'clamp'});
  const hot: string[] = (b.hot || []).map((x: string) => x.toUpperCase());
  const qw: string[] = (b.text || '').split(' ').filter(Boolean);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${sc})`}}>
        <OffthreadVideo src={staticFile(b.clip)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'contrast(1.12) saturate(1.1)'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0) 45%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: '11%', textAlign: 'center', fontFamily: 'Anton', fontSize: 112 * u, lineHeight: 1.02, letterSpacing: 1,
        textTransform: 'uppercase', padding: `0 ${80 * u}px`}}>
        {qw.map((w, i) => {
          const s = spring({frame: f - i * 2.2, fps: FPS, config: {damping: 12, stiffness: 180}});
          const isHot = hot.includes(w.replace(/[^A-Za-z*']/g, '').toUpperCase());
          return (
            <span key={i} style={{display: 'inline-block', margin: `0 ${14 * u}px`, transform: `translateY(${(1 - s) * 60}px) scale(${0.6 + 0.4 * s})`, opacity: s,
              color: isHot ? RED : 'white', textShadow: '0 6px 28px rgba(0,0,0,0.9), 0 0 2px #000'}}>{w}</span>
          );
        })}
      </div>
      <Tag text={b.tag} />
      <AbsoluteFill style={{background: 'white', opacity: flash}} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ channel sting
const Sting: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const u = useU();
  const n = b.dur * FPS;
  const o = interpolate(f, [0, 6, n - 12, n], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  const g = f % 9 < 2 ? 14 : f % 13 < 1 ? -10 : 0;
  const sc = interpolate(f, [0, n], [1.08, 1], {extrapolateRight: 'clamp'});
  const size = Math.min(190, 2400 / Math.max(6, (b.text || '').length)) * u;
  const base = {position: 'absolute' as const, inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: size, letterSpacing: 6, textAlign: 'center' as const};
  return (
    <AbsoluteFill style={{background: '#030304', opacity: o, transform: `scale(${sc})`}}>
      <div style={{...base, color: '#00e5ff', transform: `translateX(${-g}px)`, opacity: 0.55, mixBlendMode: 'screen'}}>{b.text}</div>
      <div style={{...base, color: '#ff1a1a', transform: `translateX(${g}px)`, opacity: 0.8, mixBlendMode: 'screen'}}>{b.text}</div>
      <div style={{...base, color: '#d10f16', textShadow: '0 0 40px rgba(255,0,0,0.6)'}}>{b.text}</div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 3D aerial
const Ping: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: '50%', top: '50%', width: 0, height: 0}}>
      {[0, 20, 40].map((d) => {
        const p = ((f + d) % 60) / 60;
        return <div key={d} style={{position: 'absolute', left: -60 - p * 140, top: -60 - p * 140, width: 120 + p * 280, height: 120 + p * 280, borderRadius: '50%',
          border: `8px solid ${RED}`, opacity: 1 - p}} />;
      })}
      <div style={{position: 'absolute', left: -26, top: -26, width: 52, height: 52, borderRadius: '50%', background: RED, boxShadow: `0 0 40px ${RED}`}} />
    </div>
  );
};

const AerialBg: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const n = b.dur * FPS;
  const z = interpolate(f, [0, n], b.zoom || [0.9, 1.2], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
  const r = interpolate(f, [0, n], b.rot || [-8, 6], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
  const intro = interpolate(f, [0, 18], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#0b1016', perspective: 1500, overflow: 'hidden', opacity: intro}}>
      <div style={{position: 'absolute', left: '50%', top: '58%', width: 3840, height: 2160, transformStyle: 'preserve-3d',
        transform: `translate(-50%, -50%) rotateX(${b.tilt ?? 50}deg) rotateZ(${r}deg) scale(${z})`}}>
        <Img src={staticFile(b.img)} style={{width: '100%', height: '100%', filter: 'saturate(1.15) contrast(1.08)'}} />
        <Ping />
      </div>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,12,18,1) 0%, rgba(8,12,18,0.85) 14%, rgba(8,12,18,0) 42%)'}} />
      <Vignette />
    </AbsoluteFill>
  );
};

const TypeLabel: React.FC<{big?: string; small?: string; at?: number}> = ({big = '', small = '', at = 8}) => {
  const f = useCurrentFrame() - at;
  const nb = Math.max(0, Math.min(big.length, Math.floor(f / 2)));
  const ns = Math.max(0, Math.min(small.length, Math.floor((f - big.length * 2) / 1.2)));
  if (!big && !small) return null;
  return (
    <div style={{position: 'absolute', left: 90, bottom: 190}}>
      <div style={{fontFamily: 'Courier', fontSize: 92, color: 'white', textShadow: '0 4px 20px #000'}}>{big.slice(0, nb)}<span style={{opacity: f % 20 < 10 ? 1 : 0}}>_</span></div>
      <div style={{fontFamily: 'Inter', fontSize: 34, color: '#d8d8d8', letterSpacing: 3, textShadow: '0 2px 10px #000', textTransform: 'uppercase'}}>{small.slice(0, ns)}</div>
    </div>
  );
};

const PopCard: React.FC<{img?: string; title: string; sub?: string; at: number; right?: boolean; w?: number}> = ({img, title, sub, at, right = true, w = 520}) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const s = spring({frame: f, fps: FPS, config: {damping: 13, stiffness: 160}});
  return (
    <div style={{position: 'absolute', [right ? 'right' : 'left']: 130, top: 140, width: img ? w : 380, transform: `scale(${0.5 + 0.5 * s}) rotate(${right ? 3 : -3}deg)`, opacity: s,
      background: '#f3f0e8', padding: 12, boxShadow: '0 24px 60px rgba(0,0,0,0.7)'}}>
      {img && <Img src={staticFile(img)} style={{width: '100%', display: 'block'}} />}
      <div style={{fontFamily: 'Anton', fontSize: 40, color: '#141414', textAlign: 'center', marginTop: 8, textTransform: 'uppercase'}}>{title}</div>
      {sub && <div style={{fontFamily: 'Inter', fontSize: 22, color: '#444', textAlign: 'center', letterSpacing: 1, textTransform: 'uppercase'}}>{sub}</div>}
    </div>
  );
};

const Bolo: React.FC<{title: string; lines: string[]; at: number}> = ({title, lines, at}) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const s = spring({frame: f, fps: FPS, config: {damping: 15, stiffness: 140}});
  return (
    <div style={{position: 'absolute', right: 110, top: 150, width: 580, transform: `translateX(${(1 - s) * 700}px) rotate(2deg)`, background: '#101317', border: `3px solid ${RED}`,
      boxShadow: '0 30px 70px rgba(0,0,0,0.8)'}}>
      <div style={{background: RED, color: 'white', fontFamily: 'Anton', fontSize: 52, padding: '6px 22px', letterSpacing: 2, textTransform: 'uppercase'}}>{title}</div>
      <div style={{padding: '18px 24px', fontFamily: 'Inter', fontSize: 28, color: 'white', lineHeight: 1.45}}>
        {lines.map((l, i) => <div key={i} style={{color: i === 0 ? 'white' : '#bbb', fontSize: i === 0 ? 30 : 24}}>{l}</div>)}
      </div>
    </div>
  );
};

const Aerial: React.FC<{b: Beat}> = ({b}) => (
  <AbsoluteFill>
    <AerialBg b={b} />
    <TypeLabel big={b.big} small={b.small} />
    {b.bolo && <Bolo title={b.bolo.title || 'BE ON THE LOOKOUT'} lines={b.bolo.lines || []} at={Math.round((b.bolo.at ?? 3) * FPS)} />}
    {b.card && <PopCard img={b.card.img} title={b.card.title} sub={b.card.sub} at={Math.round((b.card.at ?? 3.5) * FPS)} />}
    <VO b={b} />
  </AbsoluteFill>
);

// ------------------------------------------------------------------ asli 911 call map par (waveform + speaker colours)
const Waveform: React.FC<{src: string; speaker: (t: number) => string}> = ({src, speaker}) => {
  const f = useCurrentFrame();
  const audio = useAudioData(staticFile(src));
  if (!audio) return null;
  const vis = visualizeAudio({fps: FPS, frame: f, audioData: audio, numberOfSamples: 64, smoothing: true});
  const col = speaker(f / FPS);
  return (
    <div style={{position: 'absolute', left: '50%', top: '30%', transform: 'translate(-50%, -50%)', display: 'flex', alignItems: 'center', gap: 6, height: 300}}>
      {[...vis.slice(0, 40).reverse(), ...vis.slice(0, 40)].map((v, i) => {
        const h = Math.min(280, 8 + v * 1800);
        return <div key={i} style={{width: 12, height: h, borderRadius: 6, background: col, boxShadow: `0 0 18px ${col}`}} />;
      })}
    </div>
  );
};

const Call: React.FC<{b: Beat}> = ({b}) => {
  const ranges: [number, number][] = b.dispatcher || [];
  const isD = (t: number) => ranges.some(([s, e]) => t >= s - 0.05 && t < e + 0.05);
  const speaker = (t: number) => (isD(t) ? CYAN : 'white');
  return (
    <AbsoluteFill>
      <AerialBg b={b} />
      <Waveform src={b.audio} speaker={speaker} />
      <div style={{position: 'absolute', left: 0, right: 0, top: '47%', textAlign: 'center', fontFamily: 'Courier', fontSize: 30, color: '#eee', letterSpacing: 4, textShadow: '0 2px 8px #000'}}>{b.title}</div>
      {b.caller && <PopCard title="911 caller" sub={b.caller} at={6} w={380} />}
      <TypeLabel big={b.big} small={b.small} at={2} />
      <Audio src={staticFile(b.audio)} />
      <Captions k={b.audio} color={(t) => (isD(t) ? CYAN : null)} />
      <Tag text="ACTUAL RECORDING" />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ footage
const Footage: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const sc = interpolate(f, [0, b.dur * FPS], [1.0, b.push ?? 1.05]);
  const o = interpolate(f, [0, 6], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000', opacity: o}}>
      <AbsoluteFill style={{transform: `scale(${sc})`}}>
        <OffthreadVideo src={staticFile(b.clip)} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
      </AbsoluteFill>
      {b.name && <NameTag name={b.name} at={Math.round((b.nameAt ?? 0.6) * FPS)} />}
      <Captions k={b.clip} />
      <Tag text={b.tag ?? 'ACTUAL FOOTAGE'} />
    </AbsoluteFill>
  );
};

const NameTag: React.FC<{name: string; at: number}> = ({name, at}) => {
  const f = useCurrentFrame() - at;
  if (f < 0 || f > 5 * FPS) return null;
  const s = spring({frame: f, fps: FPS, config: {damping: 14}});
  const out = interpolate(f, [4.4 * FPS, 5 * FPS], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 70, top: 70, display: 'flex', alignItems: 'stretch', opacity: out, transform: `translateX(${(1 - s) * -500}px)`}}>
      <div style={{width: 12, background: RED}} />
      <div style={{background: 'rgba(8,8,10,0.85)', color: 'white', fontFamily: 'Anton', fontSize: 50, padding: '6px 22px', letterSpacing: 2, textTransform: 'uppercase'}}>{name}</div>
    </div>
  );
};

// ------------------------------------------------------------------ freeze frame + laal circle
const Freeze: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const cx = b.x ?? 0.5, cy = b.y ?? 0.5;
  const sc = interpolate(f, [0, b.dur * FPS], [1.0, 1.18], {easing: Easing.inOut(Easing.sin)});
  const sat = interpolate(f, [0, 12], [1, 0.25], {extrapolateRight: 'clamp'});
  const draw = interpolate(f, [20, 40], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
  const R = (b.r ?? 0.08) * 1920;
  const C = 2 * Math.PI * R;
  const left = cx < 0.62;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${sc})`, transformOrigin: `${cx * 100}% ${cy * 100}%`}}>
        <Img src={staticFile(b.img)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: `saturate(${sat}) brightness(0.8) contrast(1.15)`}} />
        {b.label && <>
          <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
            <circle cx={cx * 1920} cy={cy * 1080} r={R} fill="none" stroke={RED} strokeWidth={10} strokeDasharray={C} strokeDashoffset={C * (1 - draw)}
              transform={`rotate(-90 ${cx * 1920} ${cy * 1080})`} style={{filter: `drop-shadow(0 0 12px ${RED})`}} />
          </svg>
          <div style={{position: 'absolute', [left ? 'left' : 'right']: left ? cx * 1920 + R + 20 : (1 - cx) * 1920 + R + 20, top: cy * 1080 - 40, opacity: draw,
            fontFamily: 'Anton', fontSize: 56, color: 'white', background: RED, padding: '2px 18px', textTransform: 'uppercase'}}>{b.label}</div>
        </>}
      </AbsoluteFill>
      <VO b={b} />
      <div style={{position: 'absolute', right: 50, top: 40, fontFamily: 'Courier', fontSize: 26, color: '#ddd'}}>[{b.tag || 'FREEZE FRAME'}]</div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ evidence table (polaroids + phone par footage)
const SPOTS: [number, number, number][] = [[260, 200, -9], [1320, 170, 7], [300, 760, 6], [1300, 780, -5], [1720, 470, 12], [60, 480, 4]];
const Evidence: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const N = b.dur * FPS;
  const rz = interpolate(f, [0, N], [-6, 3], {easing: Easing.inOut(Easing.sin)});
  const z = interpolate(f, [0, N], [1.0, 1.22], {easing: Easing.inOut(Easing.sin)});
  const tx = interpolate(f, [0, N], [80, -60]);
  const photos: {img: string; caption?: string}[] = b.photos || [];
  return (
    <AbsoluteFill style={{background: '#000', perspective: 1600, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: '50%', top: '50%', width: 2400, height: 1500, transformStyle: 'preserve-3d',
        transform: `translate(-50%, -50%) translateX(${tx}px) rotateX(28deg) rotateZ(${rz}deg) scale(${z})`,
        background: 'radial-gradient(ellipse at 50% 45%, #3a2a1d 0%, #24170e 55%, #120a05 100%)'}}>
        {photos.slice(0, 6).map((p, i) => {
          const [x, y, r] = SPOTS[i];
          const s = spring({frame: f - 4 - i * 5, fps: FPS, config: {damping: 14}});
          return (
            <div key={i} style={{position: 'absolute', left: x, top: y, width: 470, padding: '16px 16px 10px', background: '#efece3', transform: `rotate(${r}deg) translateY(${(1 - s) * -120}px)`,
              opacity: s, boxShadow: '0 30px 50px rgba(0,0,0,0.65)'}}>
              <Img src={staticFile(p.img)} style={{width: '100%', display: 'block', filter: 'contrast(1.05) saturate(0.9)'}} />
              <div style={{fontFamily: 'Anton', fontSize: 34, textAlign: 'center', color: '#1a1a1a', textTransform: 'uppercase', marginTop: 6}}>{p.caption || ''}</div>
            </div>
          );
        })}
        {b.phone && (
          <div style={{position: 'absolute', left: 900, top: 330, width: 440, height: 880, borderRadius: 58, background: '#0b0b0c', padding: 18, transform: 'rotate(-4deg)',
            boxShadow: '0 50px 80px rgba(0,0,0,0.8), inset 0 0 0 3px #333'}}>
            <div style={{width: '100%', height: '100%', borderRadius: 42, overflow: 'hidden', background: '#000', position: 'relative'}}>
              <OffthreadVideo src={staticFile(b.phone)} muted style={{position: 'absolute', height: '100%', left: '50%', transform: 'translateX(-50%)'}} />
            </div>
          </div>
        )}
      </div>
      <Vignette />
      <VO b={b} />
      <Tag text="ACTUAL PHOTOS" />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ desktop (case notes)
const Desktop: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f, fps: FPS, config: {damping: 16}});
  const lines: string[] = b.lines || [];
  return (
    <AbsoluteFill style={{background: 'linear-gradient(135deg, #10151c, #06080b)'}}>
      <div style={{position: 'absolute', left: 120, top: 120, width: 900, background: '#1b1f26', borderRadius: 14, overflow: 'hidden', boxShadow: '0 40px 80px rgba(0,0,0,0.7)',
        transform: `translateY(${(1 - s) * 60}px)`, opacity: s}}>
        <div style={{height: 46, background: '#2a2f38', display: 'flex', alignItems: 'center', gap: 10, paddingLeft: 18}}>
          {['#ff5f57', '#febc2e', '#28c840'].map((c) => <div key={c} style={{width: 16, height: 16, borderRadius: 8, background: c}} />)}
          <div style={{fontFamily: 'Inter', fontSize: 20, color: '#aaa', marginLeft: 20}}>{b.file_name || 'evidence.jpg'}</div>
        </div>
        {b.img && <Img src={staticFile(b.img)} style={{width: '100%', display: 'block'}} />}
      </div>
      <div style={{position: 'absolute', right: 110, top: 200, width: 760, background: '#f4f1e6', padding: '30px 40px', boxShadow: '0 40px 80px rgba(0,0,0,0.7)', transform: 'rotate(1.5deg)'}}>
        <div style={{fontFamily: 'Anton', fontSize: 54, color: RED, textTransform: 'uppercase'}}>{b.title || 'CASE NOTES'}</div>
        {lines.map((l, i) => {
          const n = Math.max(0, Math.min(l.length, Math.floor((f - 15 - i * 30) * 1.6)));
          return <div key={i} style={{fontFamily: 'Courier', fontSize: 30, color: '#1a1a1a', marginTop: 16}}>{n > 0 ? '• ' + l.slice(0, n) : ''}</div>;
        })}
      </div>
      <VO b={b} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ time jump + akhbar / sazaa
const TimeJump: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f, fps: FPS, config: {damping: 10, stiffness: 120}});
  const g = f % 7 < 1 ? 10 : 0;
  return (
    <AbsoluteFill style={{background: '#050506', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: 'Anton', fontSize: 210, color: RED, transform: `scale(${1.4 - 0.4 * s}) translateX(${g}px)`, opacity: s, textShadow: `0 0 60px rgba(255,0,0,0.55)`, textTransform: 'uppercase'}}>{b.text}</div>
      <div style={{fontFamily: 'Courier', fontSize: 52, color: 'white', marginTop: 10, textTransform: 'uppercase', opacity: interpolate(f, [18, 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>{b.sub}</div>
    </AbsoluteFill>
  );
};

const News: React.FC<{b: Beat}> = ({b}) => {
  const f = useCurrentFrame();
  const N = b.dur * FPS;
  const s = spring({frame: f, fps: FPS, config: {damping: 16, stiffness: 90}});
  const z = interpolate(f, [0, N], [0.92, 1.05]);
  const stampAt = (b.stampAt ?? Math.min(7.2, b.dur * 0.6)) * FPS;
  const st = spring({frame: f - stampAt, fps: FPS, config: {damping: 9, stiffness: 260}});
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, #1b1d22 0%, #070708 100%)', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: '50%', top: '50%', width: 1180, transform: `translate(-50%, -50%) translateY(${(1 - s) * 900}px) rotate(-2.5deg) scale(${z})`,
        background: '#ece7da', padding: '46px 60px 60px', boxShadow: '0 40px 90px rgba(0,0,0,0.85)'}}>
        <div style={{fontFamily: 'Playfair', fontSize: 76, textAlign: 'center', color: '#141414', borderBottom: '4px solid #222', paddingBottom: 10}}>{b.paper}</div>
        <div style={{fontFamily: 'Inter', fontSize: 22, color: '#555', margin: '10px 0 18px', textTransform: 'uppercase'}}>{b.date}</div>
        <div style={{fontFamily: 'Playfair', fontSize: b.headline && b.headline.length > 90 ? 58 : 72, lineHeight: 1.08, color: '#111'}}>{b.headline}</div>
        <div style={{display: 'flex', gap: 30, marginTop: 30}}>
          {b.img && <Img src={staticFile(b.img)} style={{width: 520, filter: 'grayscale(1) contrast(1.1)'}} />}
          <div style={{flex: 1}}>{Array.from({length: 9}).map((_, i) => <div key={i} style={{height: 12, background: '#a7a397', margin: '14px 0', width: `${70 + ((i * 37) % 30)}%`}} />)}</div>
        </div>
      </div>
      {b.stamp && f >= stampAt && (
        <div style={{position: 'absolute', left: '50%', top: '74%', transform: `translate(-50%, -50%) rotate(-8deg) scale(${2.2 - 1.2 * st})`, opacity: Math.min(1, st * 1.4),
          border: `12px solid ${RED}`, color: RED, fontFamily: 'Anton', fontSize: 120, padding: '6px 40px', whiteSpace: 'nowrap', background: 'rgba(255,255,255,0.06)', textTransform: 'uppercase'}}>
          {b.stamp}
        </div>
      )}
      <VO b={b} />
    </AbsoluteFill>
  );
};

const VIEWS: Record<string, React.FC<{b: Beat}>> = {
  highlight: Highlight, sting: Sting, aerial: Aerial, call: Call, footage: Footage, freeze: Freeze,
  evidence: Evidence, desktop: Desktop, timejump: TimeJump, news: News,
};

export const DIPro: React.FC<Props> = (props) => {
  let at = 0;
  return (
    <Ctx.Provider value={props}>
      <AbsoluteFill style={{background: '#000'}}>
        <style>{fontFaces}</style>
        {props.items.map((b, i) => {
          const V = VIEWS[b.type];
          const d = Math.max(1, Math.round(b.dur * FPS));
          const from = at; at += d;
          return V ? (
            <Ctx.Provider key={i} value={b.cap ? {...props, cap: b.cap} : props}>
              <Sequence from={from} durationInFrames={d}><V b={b} /></Sequence>
            </Ctx.Provider>
          ) : null;
        })}
      </AbsoluteFill>
    </Ctx.Provider>
  );
};
