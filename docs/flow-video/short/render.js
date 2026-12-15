// Renders stage.built.html frame by frame into out/seg<N>.mp4 (one per worker); make_video.sh joins them.
// node render.js [fps] [workers]
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');const fs=require('fs');
const FPS=+(process.argv[2]||24), W=+(process.argv[3]||4), here=__dirname, out=path.join(here,'out');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const b=await chromium.launch();
 const probe=await b.newPage();await probe.goto('file://'+path.join(here,'stage.built.html'));
 const total=await probe.evaluate(()=>TOTAL);await probe.close();
 const N=Math.ceil(total*FPS), per=Math.ceil(N/W);
 console.log(`${N} frames, ${W} workers`);
 await Promise.all([...Array(W)].map(async(_,w)=>{
  const p=await b.newPage({viewport:{width:1280,height:720}});
  await p.goto('file://'+path.join(here,'stage.built.html'));await p.evaluate(()=>document.fonts.ready);
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','26','-pix_fmt','yuv420p','-tune','animation',path.join(out,`seg${w}.mp4`)],{stdio:['pipe','inherit','inherit']});
  const a=w*per, z=Math.min(N,a+per);
  for(let i=a;i<z;i++){
   await p.evaluate(t=>seek(t),i/FPS);
   const buf=await p.screenshot({type:'jpeg',quality:90});
   if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
   if(w===0&&i%240===0)console.log(`${Math.round(100*(i-a)/(z-a))}%`);
  }
  ff.stdin.end();await new Promise(r=>ff.on('close',r));
 }));
 await b.close();console.log('done');
})();
