// =========================
// LOADER
// =========================

window.addEventListener("load", () => {
const loader = document.getElementById("loader");
if(loader){
loader.style.opacity = "0";
setTimeout(() => {
loader.style.display = "none";
}, 300);
}
});


// =========================
// TYPING EFFECT
// =========================

const typingElement = document.getElementById("typing");

const text = "Bem-vindo à Sala 1C 🚀";
let i = 0;

function typing(){
if(!typingElement) return;

if(i < text.length){
typingElement.innerHTML += text.charAt(i);
i++;
setTimeout(typing, 50);
}
}

window.addEventListener("load", typing);


// =========================
// FRASES ROTATIVAS
// =========================

const fraseElement = document.getElementById("frase");

const frases = [
"Mais que uma sala, uma família 💙",
"União, respeito e evolução 🚀",
"O futuro começa aqui 📚"
];

let f = 0;

function trocarFrase(){
if(!fraseElement) return;

fraseElement.style.opacity = "0";

setTimeout(() => {
fraseElement.innerText = frases[f];
fraseElement.style.opacity = "1";
}, 200);

f = (f + 1) % frases.length;
}

setInterval(trocarFrase, 3000);
window.addEventListener("load", trocarFrase);


// =========================
// SCROLL ANIMATION (CARDS)
// =========================

const cards = document.querySelectorAll(".card");

function animarCards(){
cards.forEach(card=>{
const top = card.getBoundingClientRect().top;

if(top < window.innerHeight - 80){
card.classList.add("show");
}
});
}

// roda ao carregar
window.addEventListener("load", animarCards);

// roda no scroll
window.addEventListener("scroll", animarCards);