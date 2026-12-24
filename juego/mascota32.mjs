// Mascota virtual de La FN: progresión local por tiempo de juego y refuerzo positivo.
// Los valores son mecánicas de juego, no pautas veterinarias ni reproducción de un animal real.
const K='motor32.mascota.fn509.v1',MAX=100,EDAD=360;
const n=(v,d=0,max=MAX)=>Number.isFinite(v)?Math.max(0,Math.min(max,Math.floor(v))):d;
const nueva=nombre=>({nombre,adoptada:true,dias:0,confianza:25,energia:85,comida:85,agua:85,curiosidad:40,calma:40,juego:40,orden:0,turno:0,hechas:[]});
const nombreValido=x=>typeof x==='string'&&x.trim().length>0&&x.trim().length<=24&&!/[<>\u0000-\u001f]/.test(x);
export function crearMascotaFN32({storage,puede=()=>true}={}){
 let d=null,acum=0;try{const x=JSON.parse(storage?.getItem(K)||'null');if(x?.adoptada===true&&nombreValido(x.nombre)){d=nueva(x.nombre.trim());for(const p of ['confianza','energia','comida','agua','curiosidad','calma','juego','orden'])d[p]=n(x[p],d[p]);d.dias=n(x.dias,0,EDAD);d.turno=n(x.turno,0,100000);d.hechas=Array.isArray(x.hechas)?[...new Set(x.hechas.filter(y=>['alimentar','agua','jugar','calma','entrenar','descansar','pasear'].includes(y)))]:[]}}catch{}
 const guardar=()=>{try{storage?.setItem(K,JSON.stringify(d))}catch{}};
 const ok=m=>({ok:true,m}),no=m=>({ok:false,m});
 function adoptar(nombre){if(d)return no('Ya tienes una mascota.');if(!puede()||!nombreValido(nombre))return no('Escribe un nombre de hasta 24 caracteres.');d=nueva(nombre.trim());guardar();return ok('Cachorro adoptado en tu partida.')}
 function actuar(a){
  if(!d||!puede())return no('La mascota no está disponible.');
  if(d.hechas.includes(a))return no('Ya realizaron esa actividad en este turno.');
  const sumar=(k,v)=>d[k]=n(d[k]+v);
  switch(a){
   case 'alimentar':if(d.comida>=100)return no('Está satisfecho.');sumar('comida',25);sumar('confianza',2);break;
   case 'agua':if(d.agua>=100)return no('Está hidratado.');sumar('agua',25);sumar('confianza',2);break;
   case 'jugar':if(d.energia<15)return no('Necesita descanso.');sumar('energia',-10);sumar('juego',3);sumar('confianza',4);break;
   case 'calma':sumar('calma',3);sumar('confianza',3);break;
   case 'entrenar':if(d.energia<15||d.comida<20||d.agua<20)return no('Primero atiende sus necesidades virtuales.');sumar('energia',-5);sumar('orden',4);sumar('confianza',4);break;
   case 'descansar':sumar('energia',30);break;
   case 'pasear':if(d.energia<15)return no('Necesita descanso.');sumar('energia',-6);sumar('curiosidad',3);sumar('confianza',3);break;
   default:return no('Actividad desconocida');
  }
  d.hechas.push(a);guardar();return ok('Actividad registrada con refuerzo positivo.');
 }
 function avanzar(dt,activo){if(!d||!activo||!Number.isFinite(dt)||dt<=0)return;acum+=Math.min(.25,dt);if(acum<60)return;acum-=60;d.turno=Math.min(100000,d.turno+1);d.dias=Math.min(EDAD,d.dias+1);for(const k of ['energia','comida','agua'])d[k]=n(d[k]-2);d.hechas=[];guardar();}
 function estado(){if(!d)return {adoptada:false,raza:'pastor alemán'};const etapa=d.dias<90?'cachorro':d.dias<210?'joven':'adulto';const escala=.38+.62*d.dias/EDAD;return {...d,hechas:[...d.hechas],raza:'pastor alemán',etapa,escala,personalidad:d.calma>=d.juego&&d.calma>=d.curiosidad?'tranquilo':d.juego>=d.curiosidad?'juguetón':'explorador'};}
 return {adoptar,actuar,avanzar,estado};
}