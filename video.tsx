import React from 'react';
import {AbsoluteFill, Audio, Composition, Sequence, interpolate, registerRoot,
  spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

type Cue = {start: number; end: number; text: string};
type Scene = {title: string; label: string; text: string; from: number; frames: number;
  audio: string; cues: Cue[]; bullets?: string[]; rows?: {label: string; value: string}[]};
type Props = {scenes: Scene[]; durationInFrames: number; sourceLabel: string};
const colors = ['#5fe5c5', '#8bbaff', '#ffc87c', '#b6a1ff', '#5fe5c5', '#8bbaff'];
const font = 'BeVietnam, sans-serif';

const Card: React.FC<{scene: Scene; index: number}> = ({scene, index}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame, fps, config: {damping: 20, stiffness: 85}});
  const accent = colors[index % colors.length];
  const cue = scene.cues.find(c => frame/fps >= c.start && frame/fps < c.end);
  const hasRows = (scene.rows?.length ?? 0) > 0;
  return <AbsoluteFill style={{padding: '245px 76px 220px', color: '#f5f7fd', fontFamily: font}}>
    <div style={{color: accent, letterSpacing: 4, fontWeight: 700, fontSize: 28}}>{scene.label}</div>
    <div style={{marginTop: 40, fontSize: scene.title.length > 40 ? 66 : 76,
      lineHeight: 1.22, fontWeight: 900, opacity: enter,
      transform: `translateY(${(1-enter)*35}px)`}}>{scene.title}</div>
    <div style={{position: 'absolute', left: 76, right: 76, top: 630, height: 600,
      borderRadius: 38, border: `2px solid ${accent}55`, background: '#ffffff06',
      padding: '40px 44px', display:'flex', flexDirection:'column', justifyContent:'center'}}>
      {hasRows ? scene.rows!.map((row, n) => <div key={n} style={{display:'flex', alignItems:'center',
        justifyContent:'space-between', padding:'25px 0', borderBottom: n < scene.rows!.length-1 ? '1px solid #ffffff18' : 'none'}}>
        <div style={{fontSize: 35, color:'#c2cee0'}}>{row.label}</div>
        <div style={{fontSize: row.value.length > 20 ? 36 : 45, fontWeight:900, color:accent}}>{row.value}</div>
      </div>) : <>
        <div style={{color:accent,fontWeight:900,fontSize:65,marginBottom:30}}>0{index+1}</div>
        {(scene.bullets?.length ? scene.bullets : [scene.title]).map((bullet,n)=><div key={n}
          style={{fontSize:37,lineHeight:1.5,padding:'18px 0',color:'#d1dced'}}>{bullet}</div>)}
      </>}
    </div>
    <div style={{position:'absolute',left:76,right:76,bottom:320,textAlign:'center',
      fontSize:43,lineHeight:1.45,minHeight:145,fontWeight:700}}>{cue?.text ?? ''}</div>
    <Audio src={staticFile(scene.audio)}/>
  </AbsoluteFill>;
};

const Video: React.FC<Props> = ({scenes, durationInFrames, sourceLabel}) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, durationInFrames-1], [0, 100], {extrapolateRight:'clamp'});
  return <AbsoluteFill style={{background:'radial-gradient(ellipse at 100% 5%, #193e4b, #0a1425 65%)',fontFamily:font}}>
    <style>{`@font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Regular.ttf')}');font-weight:400}
      @font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Bold.ttf')}');font-weight:700}
      @font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Black.ttf')}');font-weight:900}`}</style>
    <div style={{position:'absolute',left:76,top:100,color:'#a7b9d2',fontSize:25,letterSpacing:3}}>GIA MINH / ĐỌC TIN CÙNG BẠN</div>
    {scenes.map((scene,index)=><Sequence key={index} from={scene.from} durationInFrames={scene.frames}>
      <Card scene={scene} index={index}/></Sequence>)}
    <div style={{position:'absolute',left:76,right:76,bottom:190,color:'#b5c6dc',fontSize:22,lineHeight:1.6}}>{sourceLabel}</div>
    <div style={{position:'absolute',left:76,right:76,bottom:140,height:5,background:'#ffffff18'}}>
      <div style={{width:`${progress}%`,height:'100%',background:'#5fe5c5'}}/></div>
    <div style={{position:'absolute',left:76,bottom:80,color:'#8495ad',fontSize:21}}>TÓM TẮT NỘI DUNG · GIỌNG ĐỌC AI</div>
  </AbsoluteFill>;
};

registerRoot(()=><Composition id="Phase1" component={Video} fps={30} width={1080} height={1920}
  durationInFrames={30} defaultProps={{scenes:[],durationInFrames:30,sourceLabel:''}}
  calculateMetadata={({props})=>({durationInFrames:props.durationInFrames})}/>);
