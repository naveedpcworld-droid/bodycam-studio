import React from 'react';
import {Composition} from 'remotion';
import {DIPro, Props, DEMO} from './DI';

// dipro.py --props se poora timeline deta hai (beats + words + caption style)
export const Root: React.FC = () => (
  <Composition
    id="DIPro"
    component={DIPro}
    fps={30}
    width={1920}
    height={1080}
    durationInFrames={300}
    defaultProps={DEMO}
    calculateMetadata={({props}) => {
      const p = props as Props;
      const total = p.items.reduce((a, b) => a + Math.round(b.dur * 30), 0);
      return {durationInFrames: Math.max(1, total), width: p.width || 1920, height: p.height || 1080};
    }}
  />
);
