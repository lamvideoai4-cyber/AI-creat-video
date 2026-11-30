import React from 'react';
import {AbsoluteFill, Audio, Composition, Sequence, interpolate, registerRoot,
  spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

type Cue = {start: number; end: number; text: string};
type Scene = {title: string; label: string; text: string; from: number;
  frames: number; audio: string; cues: Cue[]};
type Props = {scenes: Scene[]; durationInFrames: number};
const colors = ['#54e8c4', '#82b9ff', '#ffcf80', '#b6a0ff', '#54e8c4', '#82b9ff'];
const font = 'BeVietnam, sans-serif';

const Card: React.FC<{scene: Scene; index: number}> = ({scene, index}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame, fps, config: {damping: 19, stiffness: 85}});
  const accent = colors[index % colors.length];
  const cue = scene.cues.find(c => frame/fps >= c.start && frame/fps < c.end);
  return <AbsoluteFill style={{padding: '280px 80px 220px', color: '#f5f7fd', fontFamily: font}}>
    <div style={{color: accent, letterSpacing: 5, fontWeight: 700, fontSize: 28}}>{scene.label}</div>
    <div style={{marginTop: 55, fontSize: 78, lineHeight: 1.22, fontWeight: 900,
      opacity: enter, transform: `translateY(${(1-enter)*40}px)`}}>{scene.title}</div>
    <div style={{marginTop: 95, height: 400, borderRadius: 42, border: `2px solid ${accent}55`,
      background: '#ffffff06', display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: 48}}>
      <div style={{fontSize: 100, fontWeight: 900, color: accent}}>0{index+1}</div>
      <div style={{fontSize: 31, lineHeight: 1.6, color: '#b9c7dd', marginTop: 18}}>
        {['Ý tưởng → video', 'Văn bản · bài báo · repo', 'CIT Voice Studio · Hải Đăng',
          'Remotion · 1080 × 1920', 'MP4 · phụ đề · ảnh bìa', 'Giọng đọc được tạo bằng AI'][index]}</div>
    </div>
    <div style={{position: 'absolute', left: 80, right: 80, bottom: 330,
      textAlign: 'center', fontSize: 43, lineHeight: 1.45, minHeight: 150, fontWeight: 700}}>
      {cue?.text ?? ''}</div>
    <Audio src={staticFile(scene.audio)} />
  </AbsoluteFill>;
};

const Video: React.FC<Props> = ({scenes, durationInFrames}) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, durationInFrames-1], [0, 100], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: 'radial-gradient(ellipse at 100% 5%, #183b4b, #0a1425 60%)', fontFamily: font}}>
    <style>{`@font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Regular.ttf')}');font-weight:400}
      @font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Bold.ttf')}');font-weight:700}
      @font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Black.ttf')}');font-weight:900}`}</style>
    <div style={{position:'absolute',left:80,top:110,color:'#a7b9d2',fontSize:25,letterSpacing:3}}>GIA MINH / AI VIDEO STUDIO</div>
    {scenes.map((scene, index) => <Sequence key={index} from={scene.from} durationInFrames={scene.frames}>
      <Card scene={scene} index={index}/></Sequence>)}
    <div style={{position:'absolute',left:80,right:80,bottom:170,height:5,background:'#ffffff18'}}>
      <div style={{width:`${progress}%`,height:'100%',background:'#54e8c4'}}/></div>
    <div style={{position:'absolute',left:80,bottom:100,color:'#8495ad',fontSize:22}}>BẢN THỬ NGHIỆM 01 · GIỌNG ĐỌC AI</div>
  </AbsoluteFill>;
};

registerRoot(() => <Composition id="Phase1" component={Video} fps={30} width={1080} height={1920}
  durationInFrames={30} defaultProps={{scenes: [], durationInFrames: 30}}
  calculateMetadata={({props}) => ({durationInFrames: props.durationInFrames})}/>);

