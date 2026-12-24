function toStudy(){
 const id=location.hash.slice(1)
 document.querySelector('.trialLink').href='lettering.html#'+(/^[wl](?!000)\d{3}$/.test(id)?id:'w003')
}
window.addEventListener('hashchange',toStudy)
window.addEventListener('load',toStudy)
