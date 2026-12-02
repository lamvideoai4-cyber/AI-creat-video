import React from 'react';
import {flushSync} from 'react-dom';
import {AbsoluteFill, Audio, Img, Composition, Sequence, interpolate, registerRoot,
  spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {SfxTrack, SfxCue} from '../sfx/SfxTrack';

type Cue={start:number;end:number;text:string};
type SourceImage={path:string;url:string;sourceId:string;sourceUrl:string;caption:string};
type Scene={image?:SourceImage;title:string;label:string;text:string;kind?:string;from:number;frames:number;audio:string;cues:Cue[];bullets?:string[];rows?:{label:string;value:string}[]};
type Repo={full_name:string;description:string;stars:number;language:string;license:string;archived:boolean;url:string};
type Props={scenes:Scene[];durationInFrames:number;sourceLabel:string;sourceTitle?:string;videoTemplate?:string;repo?:Repo|null};
const font='BeVietnam, sans-serif';
const palette=['#54f0ca','#8cbcff','#c1a0ff','#ffcf87','#54f0ca','#8cbcff','#ffcf87'];
const roleNames:Record<string,string>={hook:'CÂU CHUYỆN HÔM NAY',pain:'VẤN ĐỀ THỰC TẾ',intro:'KHÁM PHÁ REPO',usage:'BẮT ĐẦU SỬ DỤNG',features:'ĐIỂM NỔI BẬT',applications:'ÁP DỤNG VÀO CÔNG VIỆC',facts:'DỮ KIỆN CHÍNH',context:'BỐI CẢNH',meaning:'ĐIỀU NÀY CÓ Ý NGHĨA GÌ?',conditions:'ĐIỀU CẦN LƯU Ý',outro:'CÙNG BẠN KHÁM PHÁ'};
const Icon:React.FC<{kind:string;color:string}>=({kind,color})=><svg width="100" height="100" viewBox="0 0 100 100" fill="none" stroke={color} strokeWidth="4" strokeLinecap="round" strokeLinejoin="round">
 {kind==='repo'?<><path d="M25 15h47v70H25zM25 30h47M38 15v15M38 45l-8 8 8 8M59 45l8 8-8 8M49 43l-5 20"/></>:kind==='outro'?<><path d="M20 25h60v40H53L35 80V65H20z"/><path d="M37 44h26M50 35v18"/></>:<><path d="M24 16h40l13 14v55H24zM64 16v16h13M36 47h29M36 59h29M36 71h19"/></>}
</svg>;

const SceneCard:React.FC<{scene:Scene;index:number;repo:Repo|null;isRepo:boolean}>=({scene,index,repo,isRepo})=>{
 const frame=useCurrentFrame(),{fps}=useVideoConfig();
 const [imageFailed,setImageFailed]=React.useState(false);
 const illustration=scene.image&&!imageFailed&&!scene.rows?.length?scene.image:null;
 const enter=spring({frame,fps,config:{damping:21,stiffness:90}}),accent=palette[index%palette.length];
 const kind=scene.kind||'facts',outro=kind==='outro',hook=kind==='hook';
 const points=scene.bullets?.length?scene.bullets:[scene.title];
 const reveal=(i:number)=>interpolate(frame,[8+i*9,20+i*9],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
 const cue=scene.cues.find(c=>frame/fps>=c.start&&frame/fps<c.end);
 const shell:React.CSSProperties={border:'1px solid #ffffff24',borderRadius:30,background:'#101f31',padding:'30px 34px'};
 return <AbsoluteFill style={{padding:'220px 76px 220px',color:'#f3f7ff',fontFamily:font}}>
  <div style={{fontSize:24,fontWeight:700,letterSpacing:3,color:accent}}>{roleNames[kind]||scene.label}</div>
  <h1 style={{margin:'30px 0 0',fontSize:hook?78:64,lineHeight:1.24,fontWeight:900,opacity:enter,transform:`translateY(${(1-enter)*30}px)`}}>{scene.title}</h1>
  <div style={{position:'absolute',left:76,right:76,top:585,bottom:570,display:'flex',flexDirection:'column',justifyContent:'center',gap:22}}>
   {illustration?<>
    <div style={{borderRadius:30,border:'1px solid #ffffff24',background:'#101f31',overflow:'hidden',flexShrink:0}}>
     <div style={{height:370,position:'relative',overflow:'hidden',background:'#091323'}}>
      <Img src={staticFile(illustration.path)} maxRetries={0} onError={()=>flushSync(()=>setImageFailed(true))} style={{position:'absolute',inset:0,width:'100%',height:'100%',objectFit:'cover',filter:'blur(24px)',opacity:.24}}/>
      <Img src={staticFile(illustration.path)} maxRetries={0} onError={()=>flushSync(()=>setImageFailed(true))} style={{position:'relative',width:'100%',height:'100%',objectFit:'contain',transform:`scale(${interpolate(frame,[0,Math.max(1,scene.frames-1)],[1,1.035],{extrapolateRight:'clamp'})})`}}/>
     </div>
     <div style={{padding:'12px 22px',fontSize:19,color:'#a9bdd1'}}>Ảnh từ nguồn · {isRepo&&repo?repo.full_name:'Bài viết gốc'}</div>
    </div>
    {points.slice(0,outro?1:2).map((p,i)=><div key={i} style={{...shell,padding:'18px 24px',fontSize:28,lineHeight:1.4,color:i===0?accent:'#d0dced',opacity:reveal(i)}}>{p}</div>)}
    {outro&&<div style={{textAlign:'center',fontSize:25,color:'#a4b9cf'}}>Theo dõi shipper Đa Cấp để khám phá mỗi ngày</div>}
   </>:isRepo&&repo&&(hook||kind==='intro')?<div style={{...shell,padding:'34px 38px',borderColor:`${accent}70`,opacity:enter,transform:`scale(${.94+.06*enter})`}}>
    <div style={{display:'flex',gap:20,alignItems:'center',marginBottom:22}}><Icon kind="repo" color={accent}/><div style={{fontSize:23,color:'#a8bdd4'}}>github.com<br/><strong style={{fontSize:35,color:'#f3f7ff',wordBreak:'break-word'}}>{repo.full_name}</strong></div></div>
    <div style={{fontSize:29,lineHeight:1.55,color:'#cbd8e7'}}>{points[0]}</div>
    <div style={{display:'flex',gap:14,flexWrap:'wrap',marginTop:28}}>{[`★ ${repo.stars.toLocaleString('en-US')}`,repo.language,repo.license].filter(Boolean).map(t=><span key={t} style={{fontSize:23,borderRadius:12,padding:'10px 15px',background:'#ffffff0d',color:accent}}>{t}</span>)}</div>
    {repo.archived&&<div style={{fontSize:24,color:'#ffcf87',marginTop:18}}>Repo đã được lưu trữ</div>}
   </div>:hook||outro?<>
    <div style={{alignSelf:'center',padding:30,borderRadius:36,background:`${accent}10`,opacity:enter}}><Icon kind={outro?'outro':'article'} color={accent}/></div>
    {points.map((p,i)=><div key={i} style={{...shell,textAlign:'center',fontSize:35,lineHeight:1.45,color:i===0?accent:'#d0dced',opacity:reveal(i)}}>{p}</div>)}
    {outro&&<div style={{textAlign:'center',fontSize:25,color:'#a4b9cf',marginTop:8}}>Theo dõi shipper Đa Cấp để khám phá mỗi ngày</div>}
   </>:scene.rows?.length?<div style={{...shell,borderColor:`${accent}55`}}>
    {scene.rows.map((r,i)=><div key={i} style={{padding:'23px 0',borderBottom:i<scene.rows!.length-1?'1px solid #ffffff1a':'none',opacity:reveal(i)}}><div style={{fontSize:26,color:'#a9bdd1',marginBottom:9}}>{r.label}</div><div style={{fontSize:r.value.length>24?36:44,fontWeight:900,color:accent,lineHeight:1.3}}>{r.value}</div></div>)}
   </div>:points.map((p,i)=><div key={i} style={{...shell,display:'flex',alignItems:'center',gap:22,opacity:reveal(i),transform:`translateX(${(1-reveal(i))*25}px)`}}>
    <span style={{flexShrink:0,width:46,height:46,borderRadius:kind==='usage'?14:23,background:`${accent}20`,color:accent,display:'flex',alignItems:'center',justifyContent:'center',fontSize:26,fontWeight:900}}>{kind==='usage'?i+1:'✓'}</span>
    <div style={{fontSize:34,lineHeight:1.5}}>{p}</div>
   </div>)}
  </div>
  <div style={{position:'absolute',left:60,right:60,bottom:290,minHeight:135,display:'flex',justifyContent:'center',alignItems:'center'}}><div style={{padding:'17px 26px',borderRadius:18,background:cue?'#070e19e8':'transparent',fontSize:39,lineHeight:1.45,fontWeight:700,textAlign:'center'}}>{cue?.text||''}</div></div>
  <Audio src={staticFile(scene.audio)}/>
 </AbsoluteFill>;
};
const Video:React.FC<Props>=({scenes,durationInFrames,sourceLabel,videoTemplate='article',repo=null})=>{
 const frame=useCurrentFrame(),isRepo=videoTemplate==='repo';
 const cues:SfxCue[]=scenes.flatMap((s,i)=>[{frame:s.from,sound:i===scenes.length-1?'chime':'mallet'},{frame:s.from+16,sound:s.rows?.length?'ding':'pop'}] as SfxCue[]);
 return <AbsoluteFill style={{background:'radial-gradient(ellipse at 0% 30%,#123f46 0%,transparent 55%),radial-gradient(ellipse at 100% 75%,#1d284b 0%,transparent 55%),#070e19',fontFamily:font}}>
  <style>{`@font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Regular.ttf')}');font-weight:400}@font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Bold.ttf')}');font-weight:700}@font-face{font-family:BeVietnam;src:url('${staticFile('fonts/BeVietnamPro-Black.ttf')}');font-weight:900}`}</style>
  <AbsoluteFill style={{backgroundImage:'linear-gradient(#83b6ca09 1px,transparent 1px),linear-gradient(90deg,#83b6ca09 1px,transparent 1px)',backgroundSize:'80px 80px'}}/>
  <div style={{position:'absolute',left:76,right:76,top:92,display:'flex',alignItems:'center',justifyContent:'space-between',color:'#bdcee1'}}><span style={{fontSize:27,fontWeight:900,letterSpacing:3}}>shipper Đa Cấp</span><span style={{fontSize:21,border:'1px solid #ffffff22',padding:'12px 18px',borderRadius:25}}>{isRepo?'KHÁM PHÁ REPO':'TÓM TẮT TIN TỨC'}</span></div>
  {scenes.map((s,i)=><Sequence key={i} from={s.from} durationInFrames={s.frames}><SceneCard scene={s} index={i} repo={repo} isRepo={isRepo}/></Sequence>)}
  <SfxTrack cues={cues}/>
  <div style={{position:'absolute',left:76,right:76,bottom:185,fontSize:21,color:'#9bb1c9',lineHeight:1.5}}>{sourceLabel}</div>
  <div style={{position:'absolute',left:76,right:76,bottom:144,height:5,background:'#ffffff16'}}><div style={{height:'100%',width:`${Math.min(100,frame/Math.max(1,durationInFrames-1)*100)}%`,background:'#54f0ca'}}/></div>
  <div style={{position:'absolute',left:76,bottom:82,fontSize:20,color:'#8098b4'}}>GIỌNG ĐỌC AI · HẢI ĐĂNG</div>
 </AbsoluteFill>;
};
registerRoot(()=><Composition id="Phase1" component={Video} fps={30} width={1080} height={1920} durationInFrames={30} defaultProps={{scenes:[],durationInFrames:30,sourceLabel:''}} calculateMetadata={({props})=>({durationInFrames:props.durationInFrames})}/>);
