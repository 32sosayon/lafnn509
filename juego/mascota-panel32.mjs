import {crearMascotaFN32} from './mascota32.mjs';
export function instalarMascotaFN32({storage,puede}){const m=crearMascotaFN32({storage,puede});const $=x=>document.getElementById(x),d=$('mascota32-dialogo'),abrir=$('mascota32-abrir');if(!d||!abrir)return m;
 const estado=$('mascota32-datos'),adoptar=$('mascota32-adoptar'),cuidar=$('mascota32-cuidados'),msg=$('mascota32-msg');
 function pintar(){const x=m.estado();adoptar.hidden=x.adoptada;cuidar.hidden=!x.adoptada;estado.textContent=x.adoptada?x.nombre+' · '+x.raza+' · '+x.etapa+'\nConfianza '+x.confianza+'/100 · Energía '+x.energia+'/100\nComida '+x.comida+'/100 · Agua '+x.agua+'/100\nPersonalidad: '+x.personalidad+' · Aprendizaje '+x.orden+'/100':'Adopta un cachorro y críalo a tu ritmo.';}
 abrir.onclick=()=>{pintar();d.showModal()};$('mascota32-cerrar').onclick=()=>{d.close();abrir.focus()};adoptar.onsubmit=e=>{e.preventDefault();msg.textContent=m.adoptar($('mascota32-nombre').value).m;pintar()};for(const b of cuidar.querySelectorAll('[data-cuidado]'))b.onclick=()=>{msg.textContent=m.actuar(b.dataset.cuidado).m;pintar()};return m;
}
